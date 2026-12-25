import React from 'react'

interface State {
  hasError: boolean
  message: string
}

export default class ErrorBoundary extends React.Component<{ children: React.ReactNode }, State> {
  state: State = { hasError: false, message: '' }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, message: error.message || 'An unexpected UI error occurred.' }
  }

  componentDidCatch(error: Error) {
    console.error('UI ErrorBoundary caught:', error)
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="card error-boundary">
          <h2>Something went wrong</h2>
          <p>{this.state.message}</p>
          <button type="button" className="btn-primary" onClick={() => this.setState({ hasError: false, message: '' })}>
            Retry view
          </button>
        </div>
      )
    }
    return this.props.children
  }
}
