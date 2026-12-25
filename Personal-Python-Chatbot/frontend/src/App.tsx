import { lazy, Suspense, useEffect, useState } from 'react'
import { NavLink, Route, Routes } from 'react-router-dom'
import {
  Activity, BarChart3, BookOpen, Brain, Database, GraduationCap,
  History, Menu, MessageSquare, Moon, Settings, Sun, Wifi, X,
} from 'lucide-react'
import { api } from './api'
import ErrorBoundary from './components/ErrorBoundary'

const Chat = lazy(() => import('./pages/Chat'))
const Learning = lazy(() => import('./pages/Learning'))
const Practice = lazy(() => import('./pages/Practice'))
const Knowledge = lazy(() => import('./pages/Knowledge'))
const Analytics = lazy(() => import('./pages/Analytics'))
const HistoryPage = lazy(() => import('./pages/History'))
const About = lazy(() => import('./pages/About'))

function useTheme() {
  const [theme, setTheme] = useState<'light' | 'dark'>(
    () => localStorage.getItem('python-theme') === 'dark' ? 'dark' : 'light'
  )
  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark')
    localStorage.setItem('python-theme', theme)
  }, [theme])
  return { theme, setTheme }
}

export default function App() {
  const { theme, setTheme } = useTheme()
  const [menuOpen, setMenuOpen] = useState(false)
  const [health, setHealth] = useState<{ ok: boolean; entries?: number; fresh?: boolean }>({ ok: false })

  useEffect(() => {
    api.get('/health')
      .then(({ data }) => setHealth({ ok: true, entries: data.entry_count, fresh: data.artifact_fresh }))
      .catch(() => setHealth({ ok: false }))
  }, [])

  const nav = [
    ['/', 'Tutor Chat', MessageSquare],
    ['/learning', 'Learning Path', BookOpen],
    ['/practice', 'Practice & Glossary', GraduationCap],
    ['/knowledge', 'Knowledge Explorer', Database],
    ['/analytics', 'Analytics', BarChart3],
    ['/history', 'History', History],
    ['/about', 'About & Settings', Settings],
  ] as const

  return (
    <div className="app-shell">
      <aside className={`sidebar ${menuOpen ? 'open' : ''}`}>
        <div className="sidebar-brand">
          <div className="brand-mark"><Brain size={20} /></div>
          <div>
            <b>Python Tutor</b>
            <span>Local Learning Platform</span>
          </div>
          <button type="button" className="mobile-close" onClick={() => setMenuOpen(false)} aria-label="Close menu">
            <X size={18} />
          </button>
        </div>
        <nav aria-label="Primary navigation">
          {nav.map(([to, label, Icon]) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              onClick={() => setMenuOpen(false)}
              className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
            >
              <Icon size={17} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-status">
          <div className={health.ok ? 'status-dot online' : 'status-dot'} />
          <div>
            <b>{health.ok ? 'Backend connected' : 'Backend offline'}</b>
            <span>
              {health.ok ? `${health.entries ?? 0} entries · ${health.fresh ? 'Fresh index' : 'Rebuild needed'}` : 'Port 8001'}
            </span>
          </div>
        </div>
      </aside>
      {menuOpen && <button type="button" className="sidebar-backdrop" onClick={() => setMenuOpen(false)} aria-label="Close navigation" />}

      <main className="main-shell">
        <header className="topbar">
          <button type="button" className="mobile-menu" onClick={() => setMenuOpen(true)} aria-label="Open navigation">
            <Menu size={20} />
          </button>
          <div className="topbar-title">
            <Activity size={14} />
            <span>Personal Python Learning &amp; QA Platform</span>
          </div>
          <div className="topbar-actions">
            <span className={health.ok ? 'live' : ''}>
              <Wifi size={14} />
              {health.ok ? 'Live' : 'Offline'}
            </span>
            <button
              type="button"
              className="icon-button"
              onClick={() => setTheme(theme === 'light' ? 'dark' : 'light')}
              aria-label="Toggle color theme"
            >
              {theme === 'light' ? <Moon size={17} /> : <Sun size={17} />}
            </button>
          </div>
        </header>

        <div className="content">
          <ErrorBoundary>
            <Suspense fallback={<div className="empty-state"><div className="loader" /></div>}>
              <Routes>
                <Route path="/" element={<Chat />} />
                <Route path="/learning" element={<Learning />} />
                <Route path="/practice" element={<Practice />} />
                <Route path="/knowledge" element={<Knowledge />} />
                <Route path="/analytics" element={<Analytics />} />
                <Route path="/history" element={<HistoryPage />} />
                <Route path="/about" element={<About />} />
              </Routes>
            </Suspense>
          </ErrorBoundary>
        </div>
      </main>
    </div>
  )
}
