export default function RelatedQuestions({ questions, onSearch }) {
  if (!questions || questions.length === 0) return null

  return (
    <div className="related-section">
      <div className="related-title">Related</div>
      {questions.map((q, i) => (
        <button className="related-btn" key={i} onClick={() => onSearch(q, 'basic')}>
          <span className="related-btn-icon">+</span>
          {q}
        </button>
      ))}
    </div>
  )
}
