import { useEffect, useState } from 'react'

const CATEGORY_LABELS = {
  general: 'General-purpose',
  specialized: 'Specialized (medical)',
}

export default function ModelSelector({ value, onChange, disabled }) {
  const [models, setModels] = useState([])

  useEffect(() => {
    fetch('/api/models')
      .then((r) => r.json())
      .then((data) => {
        setModels(data.models || [])
        if (!value && data.default) onChange(data.default)
      })
      .catch(() => setModels([]))
  }, [])

  if (models.length === 0) return null

  const groups = models.reduce((acc, m) => {
    ;(acc[m.category] ||= []).push(m)
    return acc
  }, {})

  const current = models.find((m) => m.id === value)

  return (
    <select
      className="model-select"
      disabled={disabled}
      onChange={(e) => onChange(e.target.value)}
      title={current?.description || 'Choose which model writes the answer'}
      value={value}
    >
      {Object.entries(groups).map(([category, items]) => (
        <optgroup key={category} label={CATEGORY_LABELS[category] || category}>
          {items.map((m) => (
            <option key={m.id} title={m.description} value={m.id}>
              {m.label}
            </option>
          ))}
        </optgroup>
      ))}
    </select>
  )
}
