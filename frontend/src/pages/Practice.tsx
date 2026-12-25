import { useEffect, useState } from 'react'
import { CheckCircle2, HelpCircle, Layers, RotateCw, Terminal, XCircle } from 'lucide-react'
import { api } from '../api'
import CodeBlock from '../components/CodeBlock'
import type { PracticeItem, QuizOption } from '../types'

type Mode = 'flashcards' | 'quiz' | 'output' | 'glossary'

export default function Practice() {
  const [mode, setMode] = useState<Mode>('flashcards')
  const [items, setItems] = useState<PracticeItem[]>([])
  const [search, setSearch] = useState('')
  const [idx, setIdx] = useState(0)
  const [flipped, setFlipped] = useState(false)
  const [selectedOpt, setSelectedOpt] = useState<string | null>(null)
  const [showOutput, setShowOutput] = useState(false)
  const [score, setScore] = useState({ right: 0, total: 0 })

  function resetCardState() {
    setIdx(0)
    setFlipped(false)
    setSelectedOpt(null)
    setShowOutput(false)
  }

  function changeMode(nextMode: Mode) {
    setMode(nextMode)
    resetCardState()
  }

  function changeSearch(value: string) {
    setSearch(value)
    resetCardState()
  }

  useEffect(() => {
    let cancelled = false
    if (mode === 'glossary') {
      api.get<{ items?: PracticeItem[] }>('/glossary', { params: { search: search || undefined } })
        .then(({ data }) => { if (!cancelled) setItems(data.items || []) })
        .catch(() => { if (!cancelled) setItems([]) })
    } else {
      api.get<{ items?: PracticeItem[] }>('/practice', { params: { mode, limit: 15 } })
        .then(({ data }) => { if (!cancelled) setItems(data.items || []) })
        .catch(() => { if (!cancelled) setItems([]) })
    }
    return () => { cancelled = true }
  }, [mode, search])

  const current = items[idx]

  function next() {
    setIdx(i => (i + 1) % Math.max(items.length, 1))
    setFlipped(false)
    setSelectedOpt(null)
    setShowOutput(false)
  }

  function answerQuiz(optId: string) {
    if (selectedOpt) return
    setSelectedOpt(optId)
    setScore(s => ({
      right: s.right + (optId === current.correct_id ? 1 : 0),
      total: s.total + 1,
    }))
  }

  return (
    <>
      <div className="page-header page-header-row">
        <div>
          <div className="eyebrow">Active Recall</div>
          <h1>Practice &amp; Glossary</h1>
          <p>Flashcards, quizzes, output-prediction drills, and glossary built strictly from verified KB entries.</p>
        </div>
        <div className="level-toggle" role="tablist">
          {([
            ['flashcards', 'Flashcards', Layers],
            ['quiz', 'Quiz', HelpCircle],
            ['output', 'Output Drill', Terminal],
            ['glossary', 'Glossary', RotateCw],
          ] as const).map(([key, label, Icon]) => (
            <button key={key} type="button" className={mode === key ? 'active' : ''} onClick={() => changeMode(key)}>
              <Icon size={13} /> {label}
            </button>
          ))}
        </div>
      </div>

      {mode === 'glossary' ? (
        <section className="card">
          <div className="knowledge-toolbar">
            <input value={search} onChange={e => changeSearch(e.target.value)} placeholder="Search Python terms..." aria-label="Search glossary" />
            <span className="pill">{items.length} terms</span>
          </div>
          <div className="glossary-grid">
            {items.map(item => (
              <div key={item.id} className="glossary-card">
                <div className="glossary-top"><b>{item.term}</b><span className="entry-id">{item.id}</span></div>
                <p>{item.definition}</p>
                <span className="muted-xs">{item.category} · {item.difficulty}</span>
              </div>
            ))}
          </div>
        </section>
      ) : !current ? (
        <div className="card empty-state">No practice items available.</div>
      ) : mode === 'flashcards' ? (
        <section className="card practice-stage">
          <div className="section-heading">
            <span className="pill">{current.category} · {current.difficulty}</span>
            <span className="muted-sm">Card {idx + 1} of {items.length}</span>
          </div>
          <div className={`flashcard ${flipped ? 'flipped' : ''}`} onClick={() => setFlipped(f => !f)} role="button" tabIndex={0} onKeyDown={e => e.key === 'Enter' && setFlipped(f => !f)}>
            <div className="metric-label">{flipped ? 'Answer' : 'Question (click to flip)'}</div>
            <h2>{flipped ? current.back : current.front}</h2>
            {flipped && current.code_example && <CodeBlock code={current.code_example} />}
          </div>
          <div className="practice-actions">
            <button type="button" className="btn-secondary" onClick={() => setFlipped(f => !f)}>Flip card</button>
            <button type="button" className="btn-primary" onClick={next}>Next card</button>
          </div>
        </section>
      ) : mode === 'quiz' ? (
        <section className="card practice-stage">
          <div className="section-heading">
            <span className="pill">{current.category} · {current.difficulty}</span>
            <span className="muted-sm">Score: {score.right}/{score.total} · Q {idx + 1}/{items.length}</span>
          </div>
          <h2 className="quiz-question">{current.question}</h2>
          <div className="quiz-options">
            {(current.options || []).map((opt: QuizOption) => {
              const isChosen = selectedOpt === opt.id
              const isCorrect = opt.id === current.correct_id
              const cls = selectedOpt ? (isCorrect ? 'correct' : isChosen ? 'wrong' : '') : ''
              return (
                <button key={opt.id} type="button" className={`quiz-option ${cls}`} onClick={() => answerQuiz(opt.id)} disabled={!!selectedOpt}>
                  {selectedOpt && isCorrect && <CheckCircle2 size={15} />}
                  {selectedOpt && isChosen && !isCorrect && <XCircle size={15} />}
                  <span>{opt.text}</span>
                </button>
              )
            })}
          </div>
          {selectedOpt && (
            <div className="practice-feedback">
              <p><b>Explanation:</b> {current.explanation}</p>
              <button type="button" className="btn-primary" onClick={next}>Next question</button>
            </div>
          )}
        </section>
      ) : (
        <section className="card practice-stage">
          <div className="section-heading">
            <span className="pill">{current.category} · {current.difficulty}</span>
            <span className="muted-sm">Drill {idx + 1} of {items.length}</span>
          </div>
          <h2>What is the output of this Python snippet?</h2>
          <CodeBlock code={current.code || ''} validationStatus="executed_verified" />
          {showOutput ? (
            <div className="practice-feedback">
              <div className="expected-output-box">
                <b>Verified Output</b>
                <pre>{current.expected_output}</pre>
              </div>
              <p>{current.explanation}</p>
              <button type="button" className="btn-primary" onClick={next}>Next snippet</button>
            </div>
          ) : (
            <div className="practice-actions">
              <button type="button" className="btn-primary" onClick={() => setShowOutput(true)}>Reveal verified output</button>
            </div>
          )}
        </section>
      )}
    </>
  )
}
