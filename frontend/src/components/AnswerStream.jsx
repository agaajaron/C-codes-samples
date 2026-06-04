import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

function CitationText({ children }) {
  if (typeof children !== 'string') return children

  const parts = children.split(/(\[\d+\])/g)
  if (parts.length === 1) return children

  return parts.map((part, i) => {
    const match = part.match(/^\[(\d+)\]$/)
    if (match) {
      return (
        <sup className="citation" key={i}>
          {match[1]}
        </sup>
      )
    }
    return part
  })
}

function SkeletonLines() {
  return (
    <div>
      {[100, 92, 85, 100, 70].map((w, i) => (
        <div
          className="skeleton-line"
          key={i}
          style={{ width: `${w}%`, animationDelay: `${i * 0.1}s` }}
        />
      ))}
    </div>
  )
}

export default function AnswerStream({ text, streaming, loading, error }) {
  if (error) {
    return <div className="error-banner">{error}</div>
  }

  if (loading && !text) {
    return <SkeletonLines />
  }

  return (
    <div className="answer-body">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          p({ children }) {
            return (
              <p>
                <CitationText>{children}</CitationText>
              </p>
            )
          },
          li({ children }) {
            return (
              <li>
                <CitationText>{children}</CitationText>
              </li>
            )
          },
        }}
      >
        {text}
      </ReactMarkdown>
      {streaming && <span className="cursor" />}
    </div>
  )
}
