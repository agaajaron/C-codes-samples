import { useState, useCallback } from 'react'
import SearchBar from './components/SearchBar'
import ModelSelector from './components/ModelSelector'
import AnswerStream from './components/AnswerStream'
import Sources from './components/Sources'
import RelatedQuestions from './components/RelatedQuestions'

const STATUS = { IDLE: 'idle', LOADING: 'loading', STREAMING: 'streaming', DONE: 'done' }

function parseSSEChunk(buffer) {
  const events = []
  const blocks = buffer.split(/\n\n/)
  const remaining = blocks.pop()

  for (const block of blocks) {
    const lines = block.split('\n')
    let eventType = 'message'
    let data = ''

    for (const line of lines) {
      if (line.startsWith('event: ')) eventType = line.slice(7).trim()
      else if (line.startsWith('data: ')) data = line.slice(6).trim()
    }

    if (data) {
      try {
        events.push({ type: eventType, payload: JSON.parse(data) })
      } catch {
        // skip malformed event
      }
    }
  }

  return { events, remaining }
}

export default function App() {
  const [status, setStatus] = useState(STATUS.IDLE)
  const [currentQuery, setCurrentQuery] = useState('')
  const [model, setModel] = useState('')
  const [sources, setSources] = useState([])
  const [answer, setAnswer] = useState('')
  const [related, setRelated] = useState([])
  const [error, setError] = useState(null)

  const handleSearch = useCallback(async (query, searchDepth = 'basic') => {
    setCurrentQuery(query)
    setStatus(STATUS.LOADING)
    setSources([])
    setAnswer('')
    setRelated([])
    setError(null)

    try {
      const response = await fetch('/api/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query, search_depth: searchDepth, model }),
      })

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`)
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const { events, remaining } = parseSSEChunk(buffer)
        buffer = remaining

        for (const { type, payload } of events) {
          if (type === 'sources') {
            setSources(payload)
            setStatus(STATUS.STREAMING)
          } else if (type === 'token') {
            setAnswer((prev) => prev + payload.text)
          } else if (type === 'done') {
            setRelated(payload.related_questions || [])
            setStatus(STATUS.DONE)
          } else if (type === 'error') {
            throw new Error(payload.message)
          }
        }
      }
    } catch (err) {
      setError(err.message || 'Something went wrong. Please try again.')
      setStatus(STATUS.DONE)
    }
  }, [model])

  const isIdle = status === STATUS.IDLE
  const isLoading = status === STATUS.LOADING
  const isStreaming = status === STATUS.STREAMING
  const isActive = !isIdle

  return (
    <div className="app">
      {isActive ? (
        <header className="header">
          <div className="header-logo" onClick={() => setStatus(STATUS.IDLE)} role="button" tabIndex={0}>
            Lumen<span>IQ</span>
          </div>
          <SearchBar
            compact
            initialQuery={currentQuery}
            loading={isLoading || isStreaming}
            onSearch={handleSearch}
          />
          <ModelSelector disabled={isLoading || isStreaming} onChange={setModel} value={model} />
        </header>
      ) : (
        <div className="hero">
          <div className="hero-logo">
            Lumen<span>IQ</span>
          </div>
          <p className="hero-subtitle">
            AI-powered answers with cited web sources — choose a general or specialized model below
          </p>
          <div className="search-controls">
            <SearchBar loading={false} onSearch={handleSearch} />
            <ModelSelector disabled={false} onChange={setModel} value={model} />
          </div>
        </div>
      )}

      {isActive && (
        <div className="results">
          <main className="answer-section">
            {currentQuery && (
              <h1 className="answer-query">{currentQuery}</h1>
            )}

            <AnswerStream
              error={error}
              loading={isLoading || isStreaming}
              streaming={isStreaming}
              text={answer}
            />

            <RelatedQuestions onSearch={handleSearch} questions={related} />
          </main>

          <Sources loading={isLoading} sources={sources} />
        </div>
      )}
    </div>
  )
}
