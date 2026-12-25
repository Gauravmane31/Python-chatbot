export type LearningLevel = 'beginner' | 'intermediate' | 'advanced'

export interface MatchInfo {
  id: string
  question: string
  topic?: string
  category: string
  difficulty: string
  score: number
  raw_tfidf: number
  bm25_score: number
  bm25_norm: number
  phrase_overlap: number
  intent_bonus: number
  record: {
    id: string
    question: string
    topic?: string
    category: string
    difficulty: string
  }
}

export interface ComparisonTable {
  headers: string[]
  rows: string[][]
}

export interface RelatedRef {
  id: string
  topic: string
  question: string
}

export interface CodeFinding {
  severity: 'error' | 'warning' | 'info'
  rule: string
  line?: number
  message: string
  related_id?: string
  related_question?: string
}

export interface CodeAnalysis {
  valid_syntax: boolean
  error: string | null
  findings: CodeFinding[]
  summary: {
    functions: string[]
    classes: string[]
    imports: string[]
    line_count?: number
  }
  note: string
}

export interface SourceInfo {
  name: string
  url?: string
  version?: string
}

export interface ChatResponse {
  conversation_id: string
  accepted: boolean
  response_mode?: 'retrieval' | 'code_analysis' | 'fallback'
  rejection_reason?: string | null
  answer: string
  short_answer?: string | null
  beginner_explanation?: string | null
  explanation?: string | null
  score: number
  raw_tfidf?: number
  bm25_score?: number
  phrase_overlap?: number
  threshold: number
  score_semantics: string
  level: LearningLevel
  intent: string
  errors_mentioned: string[]
  typo_corrections?: [string, string][]
  exact_topic_match?: boolean
  context_used: boolean
  resolved_from: string[]
  effective_query?: string | null
  code_analysis?: CodeAnalysis | null
  matched_question?: string | null
  topic?: string | null
  category?: string
  subcategory?: string
  difficulty?: string
  python_version?: string
  code_example?: string
  expected_output?: string
  code_explanation?: string
  code_validation?: string
  quality_status?: string
  comparison_table?: ComparisonTable | null
  time_complexity?: string | null
  common_mistakes: string[]
  prerequisites: RelatedRef[]
  related_entries: RelatedRef[]
  source?: SourceInfo | null
  record_id?: string | null
  source_id?: string | null
  matches: MatchInfo[]
  related_topics: string[]
  follow_up_suggestions: string[]
  latency_ms: number
}

export interface KnowledgeEntry {
  id: string
  category: string
  subcategory?: string
  topic?: string
  question: string
  short_answer?: string
  answer: string
  detailed_answer?: string
  beginner_explanation?: string
  explanation?: string
  code_example?: string
  expected_output?: string
  code_explanation?: string
  code_validation?: string
  quality_status?: string
  common_mistakes?: string[]
  comparison_table?: ComparisonTable | null
  time_complexity?: string | null
  prerequisites?: string[]
  related_ids?: string[]
  related_topics?: string[]
  difficulty: 'Beginner' | 'Intermediate' | 'Advanced'
  python_version?: string
  source?: SourceInfo
  content_origin?: string
}

export interface ConversationItem {
  id: string
  title: string
  created_at: string
  updated_at?: string
  messages: {
    role: 'user' | 'assistant'
    content: string
    timestamp?: string
    response?: ChatResponse
  }[]
}

export interface CategoryInfo {
  name: string
  count: number
  subcategories?: string[]
}

export interface CurriculumCategory {
  id: string
  name: string
  order: number
  level: string
  description: string
  count: number
  topics: {
    id: string
    topic: string
    question: string
    subcategory?: string
    difficulty: string
    short_answer: string
    prerequisites: string[]
    related_ids: string[]
    quality_status: string
    has_code: boolean
  }[]
}

export interface ModelInfo {
  version: string
  entry_count: number
  category_count: number
  threshold: number
  retrieval_mode: string
  retrieval: string
  similarity: string
  score_range: [number, number]
  score_semantics: string
  model_ready: boolean
  artifact_fresh: boolean
  freshness: {
    fresh: boolean
    reason: string
    kb_sha256?: string
  }
  started_at: string
}

export interface QueryStyleStats {
  count: number
  top1_accuracy: number
  top3_accuracy: number
  accepted_rate: number
}

export interface EvaluationSummary {
  threshold: number
  dataset_size: number
  retrieval_sample_count: number
  out_of_domain_sample_count: number
  top1_accuracy: number
  top3_accuracy: number
  top5_accuracy?: number
  mean_reciprocal_rank: number
  ndcg_at_3?: number
  fallback_precision?: number
  fallback_recall?: number
  false_acceptance_rate?: number
  false_rejection_rate?: number
  coverage?: number
  accepted_precision?: number
  median_latency_ms?: number
  p95_latency_ms?: number
  by_query_style?: Record<string, QueryStyleStats>
}

export interface MethodComparisonEntry {
  test: {
    threshold: number
    top1_accuracy: number
    top3_accuracy: number
    mean_reciprocal_rank: number
    fallback_recall: number
    false_acceptance_rate: number
    coverage: number
  }
}

export interface EvaluationResponse {
  available: boolean
  current: EvaluationSummary | null
  historical_synthetic_baseline: EvaluationSummary | null
  method_comparison: {
    chosen_mode?: string
    modes?: Record<string, MethodComparisonEntry>
  } | null
  note?: string
}

export interface AnalyticsResponse {
  entry_count: number
  category_counts: Record<string, number>
  difficulty_counts: Record<string, number>
  origin_counts: Record<string, number>
  quality_counts: Record<string, number>
  code_validation_counts: Record<string, number>
  threshold: number
  retrieval_mode: string
  feedback_stats: {
    total: number
    helpful: number
    not_helpful: number
    helpful_rate: number | null
  }
  conversation_count: number
  deprecated_scaffolding_removed: number
  artifact_fresh: boolean
}

export interface QuizOption {
  id: string
  text: string
}

export interface PracticeItem {
  id: string
  category: string
  difficulty: string
  // Flashcard fields
  front?: string
  back?: string
  code_example?: string
  // Quiz fields
  question?: string
  options?: QuizOption[]
  correct_id?: string
  explanation?: string
  // Output drill fields
  topic?: string
  code?: string
  expected_output?: string
  // Glossary fields
  term?: string
  definition?: string
}
