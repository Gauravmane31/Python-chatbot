import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { BookMarked, CheckCircle2, ChevronRight, Circle, MessageSquare, RotateCcw } from 'lucide-react'
import { api } from '../api'
import type { CurriculumCategory } from '../types'

const STORAGE_COMPLETED = 'python-completed-topics'
const STORAGE_SAVED = 'python-saved-topics'

export default function Learning() {
  const navigate = useNavigate()
  const [categories, setCategories] = useState<CurriculumCategory[]>([])
  const [selectedId, setSelectedId] = useState<string>('')
  const [loading, setLoading] = useState(true)
  const [completed, setCompleted] = useState<string[]>(() => {
    try { return JSON.parse(localStorage.getItem(STORAGE_COMPLETED) || '[]') } catch { return [] }
  })
  const [saved, setSaved] = useState<string[]>(() => {
    try { return JSON.parse(localStorage.getItem(STORAGE_SAVED) || '[]') } catch { return [] }
  })

  useEffect(() => {
    api.get<{ categories: CurriculumCategory[] }>('/curriculum')
      .then(({ data }) => {
        setCategories(data.categories)
        if (data.categories.length) setSelectedId(data.categories[0].id)
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    localStorage.setItem(STORAGE_COMPLETED, JSON.stringify(completed))
  }, [completed])

  useEffect(() => {
    localStorage.setItem(STORAGE_SAVED, JSON.stringify(saved))
  }, [saved])

  function toggleComplete(id: string) {
    setCompleted(curr => curr.includes(id) ? curr.filter(x => x !== id) : [...curr, id])
  }

  function toggleSave(id: string) {
    setSaved(curr => curr.includes(id) ? curr.filter(x => x !== id) : [...curr, id])
  }

  function resetProgress() {
    setCompleted([])
    setSaved([])
  }

  const totalTopics = categories.reduce((acc, c) => acc + c.count, 0)
  const selected = categories.find(c => c.id === selectedId)
  const pct = totalTopics ? Math.round((completed.length / totalTopics) * 100) : 0

  return (
    <>
      <div className="page-header page-header-row">
        <div>
          <div className="eyebrow">Structured Curriculum</div>
          <h1>Python Learning Roadmap</h1>
          <p>Progress from Beginner to Advanced across 16 canonical categories. Progress is stored locally in your browser.</p>
        </div>
        <div className="progress-summary">
          <div>
            <span>{completed.length} / {totalTopics} completed ({pct}%)</span>
            <div className="bar"><i style={{ width: `${pct}%` }} /></div>
          </div>
          {(completed.length > 0 || saved.length > 0) && (
            <button type="button" className="btn-secondary" onClick={resetProgress}>
              <RotateCcw size={13} /> Reset
            </button>
          )}
        </div>
      </div>

      {loading ? (
        <div className="empty-state"><div className="loader" /></div>
      ) : (
        <div className="learning-grid">
          <section className="card">
            <div className="metric-label">16 Canonical Categories</div>
            <div className="learning-categories">
              {categories.map(cat => {
                const doneCount = cat.topics.filter(t => completed.includes(t.id)).length
                return (
                  <button
                    key={cat.id}
                    type="button"
                    className={selectedId === cat.id ? 'selected' : ''}
                    onClick={() => setSelectedId(cat.id)}
                  >
                    <div>
                      <strong>{cat.order}. {cat.name}</strong>
                      <small>{cat.level} · {doneCount}/{cat.count} done</small>
                    </div>
                    <ChevronRight size={15} />
                  </button>
                )
              })}
            </div>
          </section>

          <section className="card">
            {selected ? (
              <>
                <div className="section-heading">
                  <div>
                    <div className="metric-label">{selected.level} Path</div>
                    <h2>{selected.name}</h2>
                    <p className="muted-sm">{selected.description}</p>
                  </div>
                  <span className="pill">{selected.count} topics</span>
                </div>
                <div className="learning-topics">
                  {selected.topics.map(t => {
                    const isDone = completed.includes(t.id)
                    const isSaved = saved.includes(t.id)
                    return (
                      <article key={t.id} className={`topic-card ${isDone ? 'done' : ''}`}>
                        <div className="topic-card-top">
                          <span className={`pill diff-${t.difficulty.toLowerCase()}`}>{t.difficulty}</span>
                          <div className="topic-actions">
                            <button
                              type="button"
                              className={`icon-mini ${isSaved ? 'active' : ''}`}
                              onClick={() => toggleSave(t.id)}
                              title="Bookmark topic"
                              aria-label={`Bookmark ${t.topic}`}
                            >
                              <BookMarked size={14} />
                            </button>
                            <button
                              type="button"
                              className={`icon-mini ${isDone ? 'done' : ''}`}
                              onClick={() => toggleComplete(t.id)}
                              title={isDone ? 'Mark incomplete' : 'Mark complete'}
                              aria-label={`Toggle completion for ${t.topic}`}
                            >
                              {isDone ? <CheckCircle2 size={15} /> : <Circle size={15} />}
                            </button>
                          </div>
                        </div>
                        <h3>{t.topic}</h3>
                        <p>{t.short_answer}</p>
                        <div className="topic-card-footer">
                          <span className="entry-id">{t.id}</span>
                          {t.prerequisites.length > 0 && (
                            <span className="muted-xs">Prereqs: {t.prerequisites.join(', ')}</span>
                          )}
                          <button
                            type="button"
                            className="btn-link"
                            onClick={() => navigate(`/?q=${encodeURIComponent(t.question)}`)}
                          >
                            <MessageSquare size={12} /> Ask in Chat
                          </button>
                        </div>
                      </article>
                    )
                  })}
                </div>
              </>
            ) : (
              <div className="empty-state">Select a category to browse its lessons.</div>
            )}
          </section>
        </div>
      )}
    </>
  )
}
