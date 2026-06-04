function getDomain(url) {
  try {
    return new URL(url).hostname.replace(/^www\./, '')
  } catch {
    return url
  }
}

function getFaviconUrl(url) {
  try {
    const { origin } = new URL(url)
    return `https://www.google.com/s2/favicons?domain=${origin}&sz=32`
  } catch {
    return null
  }
}

function SourceSkeleton() {
  return (
    <div className="source-skeleton">
      <div className="skeleton-line" style={{ width: '60%', height: 12, marginBottom: 8 }} />
      <div className="skeleton-line" style={{ width: '90%', height: 12, marginBottom: 4 }} />
      <div className="skeleton-line" style={{ width: '75%', height: 12 }} />
    </div>
  )
}

export default function Sources({ sources, loading }) {
  return (
    <div className="sidebar">
      <div className="sidebar-title">Sources</div>

      {loading && sources.length === 0 && (
        <>
          <SourceSkeleton />
          <SourceSkeleton />
          <SourceSkeleton />
        </>
      )}

      {sources.map((s) => {
        const domain = getDomain(s.url)
        const favicon = getFaviconUrl(s.url)

        return (
          <a
            className="source-card"
            href={s.url}
            key={s.id}
            rel="noopener noreferrer"
            style={{ display: 'block', textDecoration: 'none' }}
            target="_blank"
          >
            <div className="source-card-header">
              <span className="source-num">{s.id}</span>
              {favicon && (
                <img
                  alt=""
                  className="source-favicon"
                  onError={(e) => { e.target.style.display = 'none' }}
                  src={favicon}
                />
              )}
              <span className="source-domain">{domain}</span>
            </div>
            <div className="source-title">{s.title}</div>
            {s.content && <div className="source-snippet">{s.content}</div>}
          </a>
        )
      })}
    </div>
  )
}
