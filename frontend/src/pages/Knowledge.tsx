import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ExternalLink, MessageSquare, Search, X } from 'lucide-react'
import { api } from '../api'
import CodeBlock from '../components/CodeBlock'
import type { CategoryInfo, KnowledgeEntry } from '../types'

export default function Knowledge() {
  const navigate = useNavigate()
  const [categories, setCategories] = useState<CategoryInfo[]>([])
  const [entries, setEntries] = useState<KnowledgeEntry[]>([])
  const [total, setTotal] = useState(0)
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [difficulty, setDifficulty] = useState('')
  const [quality, setQuality] = useState('')
  const [selected, setSelected] = useState<KnowledgeEntry | null>(null)

  useEffect(() => {
    api.get<{ categories: CategoryInfo[] }>('/knowledge/categories')
      .then(({ data }) => setCategories(data.categories))
      .catch(() => {})
  }, [])

  useEffect(() => {
    api.get<{ count: number; entries: KnowledgeEntry[] }>('/knowledge', {
      params: {
        search: search || undefined,
        category: category || undefined,
        difficulty: difficulty || undefined,
        quality_status: quality || undefined,
        limit: 100,
      },
    })
      .then(({ data }) => {
        setEntries(data.entries)
        setTotal(data.count)
      })
      .catch(() => {
        setEntries([])
        setTotal(0)
      })
  }, [search, category, difficulty, quality])

  return (
    <>
      <div className="page-header">
        <div className="eyebrow">Curated Library</div>
        <h1>Knowledge Explorer</h1>
        <p>Search and filter all 245 canonical Python entries by category, difficulty, or verification status.</p>
      </div>

      <div className="knowledge-toolbar">
        <div className="search-input-wrap">
          <Search size={15} />
          <input
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search concepts, errors, modules, keywords..."
            aria-label="Search knowledge base"
          />
        </div>
        <select value={category} onChange={e => setCategory(e.target.value)} aria-label="Filter by category">
          <option value="">All categories ({categories.length})</option>
          {categories.map(item => (
            <option key={item.name} value={item.name}>{item.name} ({item.count})</option>
          ))}
        </select>
        <select value={difficulty} onChange={e => setDifficulty(e.target.value)} aria-label="Filter by difficulty">
          <option value="">All levels</option>
          <option value="Beginner">Beginner</option>
          <option value="Intermediate">Intermediate</option>
          <option value="Advanced">Advanced</option>
        </select>
        <select value={quality} onChange={e => setQuality(e.target.value)} aria-label="Filter by quality status">
          <option value="">All statuses</option>
          <option value="verified">Verified</option>
          <option value="needs_review">Needs review</option>
        </select>
      </div>

      <div className="muted-sm mb-12">Showing {entries.length} of {total} matching entries</div>

      <div className={`knowledge-split ${selected ? 'has-detail' : ''}`}>
        <div className="knowledge-list">
          {entries.length === 0 && <div className="card empty-state">No entries match your filters.</div>}
          {entries.map(entry => (
            <article
              className={`card knowledge-row ${selected?.id === entry.id ? 'active' : ''}`}
              key={entry.id}
              onClick={() => setSelected(entry)}
              role="button"
              tabIndex={0}
              onKeyDown={e => e.key === 'Enter' && setSelected(entry)}
            >
              <div>
                <div className="entry-meta-line">
                  <span className="entry-id">{entry.id}</span>
                  <span className="pill">{entry.category}</span>
                  {entry.quality_status === 'needs_review' && <span className="pill warn">Needs review</span>}
                </div>
                <h2>{entry.topic || entry.question}</h2>
                <p>{entry.short_answer || entry.answer}</p>
              </div>
              <span className={`pill diff-${entry.difficulty.toLowerCase()}`}>{entry.difficulty}</span>
            </article>
          ))}
        </div>

        {selected && (
          <aside className="card detail-panel">
            <div className="section-heading">
              <span className="entry-id">{selected.id} · {selected.category}</span>
              <button type="button" className="icon-mini" onClick={() => setSelected(null)} aria-label="Close detail">
                <X size={16} />
              </button>
            </div>
            <h2>{selected.question}</h2>
            <p className="answer-body">{selected.detailed_answer || selected.answer}</p>

            {selected.code_example && (
              <CodeBlock
                code={selected.code_example}
                expectedOutput={selected.expected_output}
                validationStatus={selected.code_validation}
                explanation={selected.code_explanation}
              />
            )}

            {(selected.common_mistakes?.length ?? 0) > 0 && (
              <div className="mistakes-box">
                <b>Common mistakes</b>
                <ul>{selected.common_mistakes!.map((m, i) => <li key={i}>{m}</li>)}</ul>
              </div>
            )}

            <div className="answer-meta">
              <span className={`pill diff-${selected.difficulty.toLowerCase()}`}>{selected.difficulty}</span>
              <span className="pill">{selected.quality_status}</span>
              {selected.python_version && <span className="pill">{selected.python_version}</span>}
              {selected.content_origin && <span className="pill">{selected.content_origin.replace('_', ' ')}</span>}
            </div>

            {selected.source?.url && (
              <a className="source-link" href={selected.source.url} target="_blank" rel="noreferrer">
                <ExternalLink size={12} /> {selected.source.name}
              </a>
            )}

            <button
              type="button"
              className="btn-primary mt-12"
              onClick={() => navigate(`/?q=${encodeURIComponent(selected.question)}`)}
            >
              <MessageSquare size={14} /> Discuss in Chat
            </button>
          </aside>
        )}
      </div>
    </>
  )
}
