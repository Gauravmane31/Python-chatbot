import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { MessageSquare, Search, Trash2 } from 'lucide-react'
import { api } from '../api'
import type { ConversationItem } from '../types'

function groupLabel(iso?: string): string {
  if (!iso) return 'Earlier'
  const date = new Date(iso)
  const today = new Date()
  const diffDays = Math.floor((today.getTime() - date.getTime()) / (1000 * 60 * 60 * 24))
  if (diffDays <= 0 && date.getDate() === today.getDate()) return 'Today'
  if (diffDays <= 1) return 'Yesterday'
  return 'Earlier'
}

export default function HistoryPage() {
  const navigate = useNavigate()
  const [items, setItems] = useState<ConversationItem[]>([])
  const [selected, setSelected] = useState<ConversationItem | null>(null)
  const [search, setSearch] = useState('')
  const [confirmDelete, setConfirmDelete] = useState<string | null>(null)

  async function load(q = search) {
    try {
      const { data } = await api.get<{ conversations: ConversationItem[] }>('/conversations', {
        params: { search: q || undefined },
      })
      setItems(data.conversations)
    } catch {
      setItems([])
    }
  }

  useEffect(() => {
    let cancelled = false
    api.get<{ conversations: ConversationItem[] }>('/conversations', {
      params: { search: search || undefined },
    })
      .then(({ data }) => {
        if (!cancelled) setItems(data.conversations)
      })
      .catch(() => {
        if (!cancelled) setItems([])
      })
    return () => { cancelled = true }
  }, [search])

  async function remove(id: string) {
    await api.delete(`/conversations/${encodeURIComponent(id)}`)
    if (selected?.id === id) setSelected(null)
    setConfirmDelete(null)
    await load()
  }

  const grouped = items.reduce<Record<string, ConversationItem[]>>((acc, item) => {
    const label = groupLabel(item.updated_at || item.created_at)
    acc[label] = acc[label] || []
    acc[label].push(item)
    return acc
  }, {})

  return (
    <>
      <div className="page-header">
        <div className="eyebrow">Atomic Local Persistence</div>
        <h1>Conversation History</h1>
        <p>Search, inspect, resume, or delete conversations saved atomically in the backend JSON store.</p>
      </div>

      <div className="history-grid">
        <section className="card">
          <div className="section-heading">
            <h2>Conversations</h2>
            <span className="pill">{items.length}</span>
          </div>
          <div className="search-input-wrap mb-12">
            <Search size={14} />
            <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search history..." aria-label="Search conversation history" />
          </div>
          {items.length === 0 ? (
            <div className="empty-state">No saved conversations yet.</div>
          ) : (
            <div className="history-groups">
              {Object.entries(grouped).map(([label, list]) => (
                <div key={label} className="history-group">
                  <div className="metric-label">{label}</div>
                  <div className="history-list">
                    {list.map(item => (
                      <div key={item.id} className={`history-item ${selected?.id === item.id ? 'active' : ''}`}>
                        <button type="button" className="history-select" onClick={() => setSelected(item)}>
                          <b>{item.title}</b>
                          <span>{item.messages?.length || 0} messages</span>
                        </button>
                        {confirmDelete === item.id ? (
                          <div className="confirm-del">
                            <button type="button" className="btn-danger-xs" onClick={() => remove(item.id)}>Confirm</button>
                            <button type="button" className="btn-ghost-xs" onClick={() => setConfirmDelete(null)}>Cancel</button>
                          </div>
                        ) : (
                          <button type="button" className="icon-mini danger" onClick={() => setConfirmDelete(item.id)} aria-label={`Delete ${item.title}`}>
                            <Trash2 size={14} />
                          </button>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="card">
          {selected ? (
            <>
              <div className="section-heading">
                <h2>{selected.title}</h2>
                <button type="button" className="btn-primary" onClick={() => navigate(`/?conversation=${encodeURIComponent(selected.id)}`)}>
                  <MessageSquare size={14} /> Resume in Chat
                </button>
              </div>
              <div className="history-messages">
                {selected.messages.map((message, i) => (
                  <div key={i} className={`history-msg ${message.role}`}>
                    <b>{message.role === 'user' ? 'You' : 'Python Tutor'}</b>
                    <p>{message.content}</p>
                  </div>
                ))}
              </div>
            </>
          ) : (
            <div className="empty-state">Select a conversation to view its transcript or resume it in Chat.</div>
          )}
        </section>
      </div>
    </>
  )
}
