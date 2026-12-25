import { useEffect, useState } from 'react'
import { api } from '../api'
import type { ModelInfo } from '../types'

export default function About() {
  const [model, setModel] = useState<ModelInfo | null>(null)

  useEffect(() => {
    api.get<ModelInfo>('/model-info').then(({ data }) => setModel(data)).catch(() => {})
  }, [])

  function clearLocalLearning() {
    localStorage.removeItem('python-completed-topics')
    localStorage.removeItem('python-saved-topics')
    localStorage.removeItem('python-level')
    alert('Local learning progress has been reset.')
  }

  return (
    <>
      <div className="page-header">
        <div className="eyebrow">System Architecture</div>
        <h1>About &amp; Settings</h1>
        <p>Local-first Python tutoring architecture, scoring semantics, freshness verification, and honest limitations.</p>
      </div>

      <div className="about-grid">
        <section className="card">
          <h2>Pipeline Architecture</h2>
          <p className="muted-sm">No paid APIs or external LLMs. Everything runs locally on CPU in milliseconds.</p>
          <div className="pipeline">
            <div><span>1</span>React + TypeScript SPA with Vite proxy</div>
            <div><span>2</span>FastAPI service with strict Pydantic validation &amp; atomic JSON storage</div>
            <div><span>3</span>Intent detector + conversation context resolver + AST static code analyzer</div>
            <div><span>4</span>Hybrid weighted TF-IDF (word 1–2, char 3–5) + Okapi BM25 + phrase overlap</div>
            <div><span>5</span>Level-adaptive structured tutor response (Beginner / Intermediate / Advanced)</div>
          </div>
        </section>

        <section className="card">
          <h2>Live Model Status</h2>
          <div className="info-list">
            <div><span>Version</span><b>{model?.version ?? '—'}</b></div>
            <div><span>Curated Entries</span><b>{model?.entry_count ?? '—'}</b></div>
            <div><span>Canonical Categories</span><b>{model?.category_count ?? '—'}</b></div>
            <div><span>Retrieval Mode</span><b>{model?.retrieval_mode ?? '—'}</b></div>
            <div><span>Threshold</span><b>{model?.threshold ?? '—'}</b></div>
            <div><span>Score Range</span><b>[0.0, 1.0] (ranking score)</b></div>
            <div><span>Artifact Freshness</span><b className={model?.artifact_fresh ? 'text-ok' : 'text-err'}>{model?.artifact_fresh ? 'Fresh (SHA-256 verified)' : 'Stale — run train.py'}</b></div>
          </div>
          <button type="button" className="btn-secondary mt-12" onClick={clearLocalLearning}>
            Reset local learning progress
          </button>
        </section>

        <section className="card">
          <h2>Honest Limitations</h2>
          <ul className="limits-list">
            <li>Lexical/hybrid retrieval excels on terms, errors, typos, and comparisons, but misses very distant paraphrases without shared terminology.</li>
            <li>Answers are constrained to the curated knowledge base; no generative reasoning or web search.</li>
            <li>Ranking scores are bounded in [0, 1] for ordering and thresholding — <b>not</b> calibrated probabilities.</li>
            <li>User-submitted code is inspected statically via <code>ast.parse()</code> only and never executed in the API process.</li>
            <li>Third-party library entries (NumPy, Pandas, PyTorch, TensorFlow, FastAPI, Flask) are flagged <code>needs_review</code> for ongoing human verification.</li>
            <li>User feedback is stored locally for inspection and never auto-modifies the knowledge base or model.</li>
          </ul>
        </section>
      </div>
    </>
  )
}
