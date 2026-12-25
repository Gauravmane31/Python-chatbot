import { useState } from 'react'
import { Check, Copy, Terminal } from 'lucide-react'

const PY_KEYWORDS = new Set([
  'False', 'None', 'True', 'and', 'as', 'assert', 'async', 'await', 'break',
  'class', 'continue', 'def', 'del', 'elif', 'else', 'except', 'finally',
  'for', 'from', 'global', 'if', 'import', 'in', 'is', 'lambda', 'nonlocal',
  'not', 'or', 'pass', 'raise', 'return', 'try', 'while', 'with', 'yield',
  'match', 'case',
])

const PY_BUILTINS = new Set([
  'print', 'len', 'range', 'list', 'tuple', 'set', 'dict', 'int', 'float',
  'str', 'bool', 'sum', 'min', 'max', 'sorted', 'reversed', 'enumerate',
  'zip', 'iter', 'next', 'super', 'isinstance', 'type', 'id', 'hash',
  'open', 'map', 'filter', 'compile', 'getattr', 'setattr', 'all', 'any',
])

function highlightPython(code: string): React.ReactNode[] {
  const tokens: React.ReactNode[] = []
  // Tokenize comments, strings, decorators, numbers, identifiers, and other chars
  const re = /(#.*$|"""[\s\S]*?"""|'''[\s\S]*?'''|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|@[A-Za-z_]\w*|\b\d+(?:\.\d+)?\b|\b[A-Za-z_]\w*\b)/gm
  let lastIndex = 0
  let match: RegExpExecArray | null
  let key = 0

  while ((match = re.exec(code)) !== null) {
    if (match.index > lastIndex) {
      tokens.push(<span key={key++}>{code.slice(lastIndex, match.index)}</span>)
    }
    const tok = match[0]
    let cls = ''
    if (tok.startsWith('#')) cls = 'tok-comment'
    else if (tok.startsWith('"') || tok.startsWith("'")) cls = 'tok-string'
    else if (tok.startsWith('@')) cls = 'tok-decorator'
    else if (/^\d/.test(tok)) cls = 'tok-number'
    else if (PY_KEYWORDS.has(tok)) cls = 'tok-keyword'
    else if (PY_BUILTINS.has(tok)) cls = 'tok-builtin'
    tokens.push(cls ? <span key={key++} className={cls}>{tok}</span> : <span key={key++}>{tok}</span>)
    lastIndex = re.lastIndex
  }
  if (lastIndex < code.length) {
    tokens.push(<span key={key}>{code.slice(lastIndex)}</span>)
  }
  return tokens
}

interface CodeBlockProps {
  code: string
  expectedOutput?: string
  validationStatus?: string
  explanation?: string
}

export default function CodeBlock({ code, expectedOutput, validationStatus, explanation }: CodeBlockProps) {
  const [copied, setCopied] = useState(false)

  function handleCopy() {
    navigator.clipboard?.writeText(code).catch(() => {})
    setCopied(true)
    setTimeout(() => setCopied(false), 1600)
  }

  const badgeLabel =
    validationStatus === 'executed_verified' ? 'Output verified'
      : validationStatus === 'syntax_verified' ? 'Syntax verified'
        : validationStatus === 'shell_command' ? 'Shell command'
          : validationStatus === 'non_runnable_example' ? 'Conceptual'
            : ''

  return (
    <div className="code-wrap">
      <div className="code-toolbar">
        <div className="code-toolbar-left">
          <Terminal size={13} />
          <span>Python</span>
          {badgeLabel && <span className={`val-badge val-${validationStatus}`}>{badgeLabel}</span>}
        </div>
        <button type="button" onClick={handleCopy} aria-label="Copy Python code">
          {copied ? <><Check size={13} /> Copied</> : <><Copy size={13} /> Copy</>}
        </button>
      </div>
      <pre><code>{highlightPython(code)}</code></pre>
      {expectedOutput && (
        <div className="expected-output">
          <b>Expected output</b>
          <pre>{expectedOutput}</pre>
        </div>
      )}
      {explanation && (
        <div className="code-explanation">
          <b>Why it works:</b> {explanation}
        </div>
      )}
    </div>
  )
}
