import { useState } from 'react'

export default function SearchBar({ onSearch, loading, initialQuery = '', compact = false }) {
  const [query, setQuery] = useState(initialQuery)
  const [advanced, setAdvanced] = useState(false)

  const handleSubmit = (e) => {
    e.preventDefault()
    const q = query.trim()
    if (!q || loading) return
    onSearch(q, advanced ? 'advanced' : 'basic')
  }

  return (
    <div style={{ width: '100%', maxWidth: compact ? '100%' : 720 }}>
      <form className="search-form" onSubmit={handleSubmit}>
        <input
          autoFocus={!compact}
          className="search-input"
          disabled={loading}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ask anything…"
          type="text"
          value={query}
        />
        <button className="search-btn" disabled={loading || !query.trim()} type="submit">
          {loading ? 'Searching…' : 'Search'}
        </button>
      </form>

      {!compact && (
        <div className="depth-toggle">
          <label>
            <input
              checked={advanced}
              onChange={(e) => setAdvanced(e.target.checked)}
              type="checkbox"
            />
            Deep search (slower, more thorough)
          </label>
        </div>
      )}
    </div>
  )
}
