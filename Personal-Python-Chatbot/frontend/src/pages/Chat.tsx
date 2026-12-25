import { useEffect, useRef, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import {
  AlertTriangle, BookOpen, Brain, ChevronRight, Code2, ExternalLink,
  Link2, RotateCcw, Send, Sparkles, ThumbsDown, ThumbsUp,
} from 'lucide-react'
import { api } from '../api'
import CodeBlock from '../components/CodeBlock'
import type { ChatResponse, ConversationItem, LearningLevel } from '../types'

interface Message {
  role: 'user' | 'assistant'
  content: string
  response?: ChatResponse
}

const QUICK_TOPICS = [
  'List vs tuple vs set vs dict',
  'How do Python decorators work?',
  'Why are mutable default arguments dangerous?',
  'Threading vs multiprocessing vs asyncio',
  'What causes AttributeError on NoneType?',
  'Big-O time complexity of Python list dict set',
  'Two pointers and sliding window',
  'How does shallow copy differ from deep copy?',
]

export default function Chat() {
  const [searchParams, setSearchParams] = useSearchParams()
  const [question, setQuestion] = useState('')
  const [level, setLevel] = useState<LearningLevel>(
    () => (localStorage.getItem('python-level') as LearningLevel) || 'intermediate'
  )
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [conversationId, setConversationId] = useState<string | undefined>()
  const [messages, setMessages] = useState<Message[]>([])
  const [feedbackSent, setFeedbackSent] = useState<Record<number, boolean | 'reason'>>({})
  const [feedbackReason, setFeedbackReason] = useState<Record<number, string>>({})
  const inputRef = useRef<HTMLInputElement>(null)
  const endRef = useRef<HTMLDivElement>(null)
  const handledParamRef = useRef<string>('')
  const mountedRef = useRef(true)

  useEffect(() => {
    mountedRef.current = true
    return () => { mountedRef.current = false }
  }, [])

  useEffect(() => {
    localStorage.setItem('python-level', level)
  }, [level])

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        inputRef.current?.focus()
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  async function ask(text = question, overrideConvId?: string) {
    const trimmed = text.trim()
    if (!trimmed || loading) return
    setError('')
    setLoading(true)
    setMessages(curr => [...curr, { role: 'user', content: trimmed }])
    setQuestion('')
    try {
      const { data } = await api.post<ChatResponse>('/chat', {
        question: trimmed,
        conversation_id: overrideConvId ?? conversationId,
        level,
      })
      setConversationId(data.conversation_id)
      setMessages(curr => [...curr, { role: 'assistant', content: data.answer, response: data }])
    } catch (err: unknown) {
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(detail || 'The backend could not answer this request. Check that FastAPI is running on port 8001.')
    } finally {
      setLoading(false)
    }
  }

  // Handle ?topic=..., ?q=..., or ?conversation=... cleanly!
  useEffect(() => {
    const topicParam = searchParams.get('topic')
    const qParam = searchParams.get('q')
    const convParam = searchParams.get('conversation')
    const key = `${topicParam || ''}|${qParam || ''}|${convParam || ''}`
    if (!key || key === '||' || handledParamRef.current === key) return
    handledParamRef.current = key

    let cancelled = false

    if (convParam) {
      api.get<ConversationItem>(`/conversations/${encodeURIComponent(convParam)}`)
        .then(({ data }) => {
          if (cancelled) return
          setConversationId(data.id)
          setMessages(data.messages.map(m => ({ role: m.role, content: m.content, response: m.response })))
        })
        .catch(() => {
          if (!cancelled) setError('Could not load the requested conversation.')
        })
      return () => { cancelled = true }
    }

    const prompt = (qParam || (topicParam ? `Explain ${topicParam} in Python` : '')).trim()
    if (prompt) {
      setSearchParams({}, { replace: true })
      api.post<ChatResponse>('/chat', { question: prompt, level })
        .then(({ data }) => {
          if (!mountedRef.current) return
          setConversationId(data.conversation_id)
          setMessages(curr => [
            ...curr,
            { role: 'user', content: prompt },
            { role: 'assistant', content: data.answer, response: data },
          ])
        })
        .catch((err: unknown) => {
          if (!mountedRef.current) return
          const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
          setError(detail || 'The backend could not answer this request. Check that FastAPI is running on port 8001.')
        })
    }
  }, [searchParams, setSearchParams, level])

  function startNewChat() {
    setConversationId(undefined)
    setMessages([])
    setFeedbackSent({})
    setFeedbackReason({})
    setError('')
    inputRef.current?.focus()
  }

  async function submitFeedback(index: number, helpful: boolean, reason?: string) {
    const msg = messages[index]
    const prevQ = messages[index - 1]?.content || ''
    try {
      await api.post('/feedback', {
        conversation_id: conversationId,
        source_id: msg.response?.source_id || undefined,
        question: prevQ,
        helpful,
        reason: reason?.trim() || undefined,
      })
      setFeedbackSent(curr => ({ ...curr, [index]: helpful }))
    } catch {
      setError('Could not save feedback.')
    }
  }

  return (
    <>
      <div className="page-header page-header-row">
        <div>
          <div className="eyebrow">Tutor Workspace</div>
          <h1>Python learning chat</h1>
          <p>Ask concepts, comparisons, debugging errors, code snippets, or follow-ups at your learning level.</p>
        </div>
        <div className="chat-header-controls">
          <div className="level-toggle" role="group" aria-label="Learning level">
            {(['beginner', 'intermediate', 'advanced'] as LearningLevel[]).map(lvl => (
              <button
                key={lvl}
                type="button"
                className={level === lvl ? 'active' : ''}
                onClick={() => setLevel(lvl)}
              >
                {lvl[0].toUpperCase() + lvl.slice(1)}
              </button>
            ))}
          </div>
          {messages.length > 0 && (
            <button type="button" className="btn-secondary" onClick={startNewChat} title="Start a new conversation">
              <RotateCcw size={14} /> New chat
            </button>
          )}
        </div>
      </div>

      <div className="chat-layout">
        <section className="card chat-card">
          <div className="chat-messages">
            {messages.length === 0 && (
              <div className="empty-state">
                <div className="empty-icon"><Brain size={32} /></div>
                <strong>Ask a Python question to get started</strong>
                <span>
                  245 verified &amp; curated entries across 16 categories. Supports follow-ups like &ldquo;What about tuples?&rdquo; or &ldquo;Common mistakes?&rdquo;.
                </span>
                <div className="starter-chips">
                  {QUICK_TOPICS.slice(0, 4).map(t => (
                    <button key={t} type="button" onClick={() => ask(t)}>{t}</button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((message, index) => (
              <div key={index} className={`message-row ${message.role}`}>
                <div className={`message-bubble ${message.role}`}>
                  {message.role === 'assistant' ? (
                    <>
                      {message.response?.context_used && (
                        <div className="context-banner">
                          <Link2 size={12} />
                          <span>
                            Context used from: <b>{message.response.resolved_from.join(' & ')}</b>
                          </span>
                        </div>
                      )}

                      {message.response?.typo_corrections && message.response.typo_corrections.length > 0 && (
                        <div className="context-banner">
                          <Sparkles size={12} />
                          <span>
                            Corrected typos:{' '}
                            <b>{message.response.typo_corrections.map(([from, to]) => `${from} → ${to}`).join(', ')}</b>
                          </span>
                        </div>
                      )}

                      {message.response?.response_mode === 'code_analysis' && (
                        <div className="context-banner">
                          <Code2 size={12} />
                          <span>
                            Explained via <b>static AST analysis</b> (linked KB entry; text retrieval score was below threshold)
                          </span>
                        </div>
                      )}

                      <p className="answer-body">{message.content}</p>

                      {message.response?.comparison_table && (
                        <div className="table-wrap">
                          <table className="comparison-table">
                            <thead>
                              <tr>
                                {message.response.comparison_table.headers.map(h => <th key={h}>{h}</th>)}
                              </tr>
                            </thead>
                            <tbody>
                              {message.response.comparison_table.rows.map((row, ri) => (
                                <tr key={ri}>
                                  {row.map((cell, ci) => <td key={ci}>{cell}</td>)}
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      )}

                      {message.response?.code_example && (
                        <CodeBlock
                          code={message.response.code_example}
                          expectedOutput={message.response.expected_output}
                          validationStatus={message.response.code_validation}
                          explanation={message.response.code_explanation}
                        />
                      )}

                      {message.response?.code_analysis && (
                        <div className="analysis-box">
                          <div className="analysis-title">
                            <Code2 size={14} /> Static AST Code Analysis
                            <span className={message.response.code_analysis.valid_syntax ? 'pill ok' : 'pill err'}>
                              {message.response.code_analysis.valid_syntax ? 'Valid syntax' : 'Syntax error'}
                            </span>
                          </div>
                          {message.response.code_analysis.findings.length === 0 ? (
                            <p className="muted-sm">No common AST pitfalls detected.</p>
                          ) : (
                            <ul className="findings-list">
                              {message.response.code_analysis.findings.map((f, fi) => (
                                <li key={fi} className={`finding-${f.severity}`}>
                                  <AlertTriangle size={13} />
                                  <span>{f.line ? `Line ${f.line}: ` : ''}{f.message}</span>
                                </li>
                              ))}
                            </ul>
                          )}
                          <span className="muted-xs">{message.response.code_analysis.note}</span>
                        </div>
                      )}

                      {message.response?.accepted && (message.response.common_mistakes?.length ?? 0) > 0 && (
                        <div className="mistakes-box">
                          <b>Common mistakes to avoid</b>
                          <ul>
                            {message.response.common_mistakes.map((m, mi) => <li key={mi}>{m}</li>)}
                          </ul>
                        </div>
                      )}

                      {message.response?.accepted && (
                        <div className="answer-meta">
                          <span className="pill accent">{message.response.category}</span>
                          <span className="pill">{message.response.difficulty}</span>
                          {message.response.time_complexity && (
                            <span className="pill mono">{message.response.time_complexity}</span>
                          )}
                          <span className="pill">Intent: {message.response.intent.replace('_', ' ')}</span>
                          <span className="source-id">
                            ID: {message.response.source_id} · {message.response.latency_ms} ms
                          </span>
                        </div>
                      )}

                      {message.response?.accepted && ((message.response.prerequisites?.length ?? 0) > 0 || (message.response.related_entries?.length ?? 0) > 0) && (
                        <div className="links-row">
                          {(message.response.prerequisites?.length ?? 0) > 0 && (
                            <div className="link-group">
                              <span>Prerequisites:</span>
                              {message.response.prerequisites.map(p => (
                                <button key={p.id} type="button" onClick={() => ask(p.question)}>{p.topic}</button>
                              ))}
                            </div>
                          )}
                          {(message.response.related_entries?.length ?? 0) > 0 && (
                            <div className="link-group">
                              <BookOpen size={12} />
                              <span>Related:</span>
                              {message.response.related_entries.map(r => (
                                <button key={r.id} type="button" onClick={() => ask(r.question)}>{r.topic}</button>
                              ))}
                            </div>
                          )}
                        </div>
                      )}

                      {message.response?.source?.url && (
                        <a className="source-link" href={message.response.source.url} target="_blank" rel="noreferrer">
                          <ExternalLink size={11} />
                          Source: {message.response.source.name}
                          {message.response.source.version ? ` (${message.response.source.version})` : ''}
                        </a>
                      )}

                      {(message.response?.matches ?? []).length > 0 && (
                        <details className="transparency">
                          <summary>
                            Retrieval details · {message.response?.accepted ? 'Accepted' : 'Fallback'} (ranking score {message.response?.score.toFixed(3)} vs threshold {message.response?.threshold.toFixed(2)})
                          </summary>
                          <p className="muted-xs">
                            Scores are bounded hybrid ranking scores in [0, 1] combining TF-IDF cosine, BM25, and phrase overlap — <b>not</b> calibrated probabilities.
                          </p>
                          {(message.response?.matches ?? []).map((match, i) => (
                            <div className="match-row" key={i}>
                              <div>
                                <span>{match.question}</span>
                                <small>{match.id} · TF-IDF {match.raw_tfidf.toFixed(3)} · BM25 {match.bm25_score.toFixed(2)} · Phrase {match.phrase_overlap.toFixed(2)}</small>
                              </div>
                              <b>{match.score.toFixed(3)}</b>
                            </div>
                          ))}
                        </details>
                      )}

                      {message.response?.accepted && (
                        <div className="feedback-row">
                          {feedbackSent[index] === true || feedbackSent[index] === false ? (
                            <span className="muted-xs">Thanks! Feedback saved locally (does not alter KB).</span>
                          ) : (
                            <>
                              <button type="button" onClick={() => submitFeedback(index, true)}>
                                <ThumbsUp size={12} /> Helpful
                              </button>
                              <button type="button" onClick={() => setFeedbackSent(curr => ({ ...curr, [index]: 'reason' }))}>
                                <ThumbsDown size={12} /> Not helpful
                              </button>
                              {feedbackSent[index] === 'reason' && (
                                <div className="feedback-reason">
                                  <input
                                    placeholder="Optional: what was missing or wrong?"
                                    value={feedbackReason[index] || ''}
                                    onChange={e => setFeedbackReason(curr => ({ ...curr, [index]: e.target.value }))}
                                  />
                                  <button type="button" onClick={() => submitFeedback(index, false, feedbackReason[index])}>Send</button>
                                </div>
                              )}
                            </>
                          )}
                        </div>
                      )}

                      {(message.response?.follow_up_suggestions?.length ?? 0) > 0 && (
                        <div className="suggestions">
                          {message.response!.follow_up_suggestions.map(s => (
                            <button key={s} type="button" onClick={() => ask(s)}>
                              <Sparkles size={11} /> {s} <ChevronRight size={12} />
                            </button>
                          ))}
                        </div>
                      )}
                    </>
                  ) : (
                    <p>{message.content}</p>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="message-row assistant">
                <div className="typing" aria-label="Searching knowledge base"><span /><span /><span /></div>
              </div>
            )}
            <div ref={endRef} />
          </div>

          {error && <div className="error-banner" role="alert">{error}</div>}

          <form className="chat-input" onSubmit={e => { e.preventDefault(); ask() }}>
            <input
              ref={inputRef}
              value={question}
              onChange={e => setQuestion(e.target.value)}
              placeholder="Ask a Python question, paste code, or follow up... (Ctrl+K)"
              aria-label="Python question"
            />
            <button type="submit" disabled={!question.trim() || loading}>
              <Send size={14} /> Ask
            </button>
          </form>
        </section>

        <aside className="chat-sidebar">
          <section className="card">
            <div className="metric-label">Quick topics</div>
            <div className="topic-list">
              {QUICK_TOPICS.map(topic => (
                <button key={topic} type="button" onClick={() => ask(topic)}>
                  <span>{topic}</span>
                  <ChevronRight size={14} />
                </button>
              ))}
            </div>
          </section>
          <section className="card tip-card">
            <div className="metric-label">Try follow-ups</div>
            <p className="muted-sm">
              After asking about a topic, try: <b>&ldquo;What about tuples?&rdquo;</b>, <b>&ldquo;Compare both&rdquo;</b>, <b>&ldquo;Common mistakes?&rdquo;</b>, or <b>&ldquo;Explain it simpler&rdquo;</b>.
            </p>
          </section>
        </aside>
      </div>
    </>
  )
}
