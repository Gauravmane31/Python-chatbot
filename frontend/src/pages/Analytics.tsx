import { useEffect, useState } from 'react'
import { api } from '../api'
import type { AnalyticsResponse, EvaluationResponse } from '../types'

export default function Analytics() {
  const [analytics, setAnalytics] = useState<AnalyticsResponse | null>(null)
  const [evaluation, setEvaluation] = useState<EvaluationResponse | null>(null)

  useEffect(() => {
    api.get<AnalyticsResponse>('/analytics').then(({ data }) => setAnalytics(data)).catch(() => {})
    api.get<EvaluationResponse>('/evaluation').then(({ data }) => setEvaluation(data)).catch(() => {})
  }, [])

  const curr = evaluation?.current
  const base = evaluation?.historical_synthetic_baseline
  const modes = evaluation?.method_comparison?.modes

  const fmtPct = (v: number | undefined | null) => v == null ? '—' : `${(v * 100).toFixed(1)}%`

  return (
    <>
      <div className="page-header">
        <div className="eyebrow">Honest Measurement</div>
        <h1>Evaluation &amp; Analytics</h1>
        <p>Separates the legacy synthetic baseline from the realistic held-out benchmark and real KB quality checks.</p>
      </div>

      <div className="analytics-section">
        <h2>Current Realistic Held-Out Evaluation (Threshold {curr?.threshold ?? '—'})</h2>
        <p className="muted-sm">
          Measured on {curr?.dataset_size ?? '—'} hand-authored held-out prompts ({curr?.retrieval_sample_count ?? '—'} retrieval + {curr?.out_of_domain_sample_count ?? '—'} out-of-domain / unsupported tech). Not templated.
        </p>
        <div className="metric-grid">
          <div className="card metric-card"><span>Top-1 Accuracy</span><b>{fmtPct(curr?.top1_accuracy)}</b></div>
          <div className="card metric-card"><span>Top-3 Accuracy</span><b>{fmtPct(curr?.top3_accuracy)}</b></div>
          <div className="card metric-card"><span>MRR</span><b>{curr?.mean_reciprocal_rank?.toFixed(3) ?? '—'}</b></div>
          <div className="card metric-card"><span>nDCG@3</span><b>{curr?.ndcg_at_3?.toFixed(3) ?? '—'}</b></div>
          <div className="card metric-card"><span>Fallback Recall</span><b>{fmtPct(curr?.fallback_recall)}</b></div>
          <div className="card metric-card"><span>False Acceptance Rate</span><b>{fmtPct(curr?.false_acceptance_rate)}</b></div>
          <div className="card metric-card"><span>Accepted Precision</span><b>{fmtPct(curr?.accepted_precision)}</b></div>
          <div className="card metric-card"><span>Median Query Latency</span><b>{curr?.median_latency_ms != null ? `${curr.median_latency_ms} ms` : '—'}</b></div>
        </div>
      </div>

      {curr?.by_query_style && (
        <div className="analytics-section">
          <h2>Performance by Query Style (Held-Out Test)</h2>
          <div className="card table-wrap">
            <table className="comparison-table">
              <thead>
                <tr><th>Style</th><th>Count</th><th>Top-1</th><th>Top-3</th><th>Accepted Rate</th></tr>
              </thead>
              <tbody>
                {Object.entries(curr.by_query_style).map(([style, st]) => (
                  <tr key={style}>
                    <td><b>{style}</b></td>
                    <td>{st.count}</td>
                    <td>{fmtPct(st.top1_accuracy)}</td>
                    <td>{fmtPct(st.top3_accuracy)}</td>
                    <td>{fmtPct(st.accepted_rate)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {modes && (
        <div className="analytics-section">
          <h2>Retrieval Method Comparison (Test Split)</h2>
          <div className="card table-wrap">
            <table className="comparison-table">
              <thead>
                <tr><th>Mode</th><th>Threshold</th><th>Top-1</th><th>Top-3</th><th>MRR</th><th>Fallback Recall</th><th>FAR</th><th>Coverage</th></tr>
              </thead>
              <tbody>
                {Object.entries(modes).map(([mode, info]) => (
                  <tr key={mode} className={mode === evaluation?.method_comparison?.chosen_mode ? 'highlight-row' : ''}>
                    <td><b>{mode}</b>{mode === evaluation?.method_comparison?.chosen_mode ? ' (active)' : ''}</td>
                    <td>{info.test.threshold}</td>
                    <td>{fmtPct(info.test.top1_accuracy)}</td>
                    <td>{fmtPct(info.test.top3_accuracy)}</td>
                    <td>{info.test.mean_reciprocal_rank.toFixed(3)}</td>
                    <td>{fmtPct(info.test.fallback_recall)}</td>
                    <td>{fmtPct(info.test.false_acceptance_rate)}</td>
                    <td>{fmtPct(info.test.coverage)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <div className="analytics-section">
        <h2>Historical Synthetic Baseline (Preserved for Comparison Only)</h2>
        <p className="muted-sm">
          Old 507-entry KB (contained 325 template placeholders) evaluated on templated prompts. Do not treat as real-world accuracy.
        </p>
        <div className="metric-grid">
          <div className="card metric-card muted-card"><span>Synthetic Top-1</span><b>{fmtPct(base?.top1_accuracy)}</b></div>
          <div className="card metric-card muted-card"><span>Synthetic Top-3</span><b>{fmtPct(base?.top3_accuracy)}</b></div>
          <div className="card metric-card muted-card"><span>Synthetic MRR</span><b>{base?.mean_reciprocal_rank?.toFixed(3) ?? '—'}</b></div>
          <div className="card metric-card muted-card"><span>Synthetic Threshold</span><b>{base?.threshold ?? '—'}</b></div>
        </div>
      </div>

      {analytics && (
        <>
          <div className="analytics-section">
            <h2>Knowledge Base Health &amp; Feedback</h2>
            <div className="metric-grid">
              <div className="card metric-card"><span>Curated Entries</span><b>{analytics.entry_count}</b></div>
              <div className="card metric-card"><span>Templates Removed</span><b>{analytics.deprecated_scaffolding_removed}</b></div>
              <div className="card metric-card"><span>Verified / Review</span><b>{analytics.quality_counts?.verified ?? 0} / {analytics.quality_counts?.needs_review ?? 0}</b></div>
              <div className="card metric-card"><span>Code Executed OK</span><b>{analytics.code_validation_counts?.executed_verified ?? 0}</b></div>
              <div className="card metric-card"><span>Saved Conversations</span><b>{analytics.conversation_count}</b></div>
              <div className="card metric-card"><span>Feedback Submitted</span><b>{analytics.feedback_stats?.total ?? 0}</b></div>
              <div className="card metric-card"><span>Helpful Feedback</span><b>{analytics.feedback_stats?.helpful_rate != null ? fmtPct(analytics.feedback_stats.helpful_rate) : '—'}</b></div>
              <div className="card metric-card"><span>Artifact Freshness</span><b>{analytics.artifact_fresh ? 'Fresh' : 'Stale'}</b></div>
            </div>
          </div>

          <div className="analytics-section">
            <h2>Canonical Category Coverage (16 Categories)</h2>
            <div className="card category-chart">
              {Object.entries(analytics.category_counts).map(([name, count]) => (
                <div key={name}>
                  <div><span>{name}</span><b>{count as number}</b></div>
                  <div className="bar"><i style={{ width: `${Math.min(100, ((count as number) / analytics.entry_count) * 100 * 6)}%` }} /></div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </>
  )
}
