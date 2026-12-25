import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, it, expect } from 'vitest'
import App from './App'

describe('Python Tutor platform shell', () => {
  it('renders navigation and chat workspace', () => {
    render(<MemoryRouter><App /></MemoryRouter>)
    expect(screen.getByText('Python Tutor')).toBeTruthy()
    expect(screen.getByText('Tutor Chat')).toBeTruthy()
    expect(screen.getByText('Learning Path')).toBeTruthy()
    expect(screen.getByText('Practice & Glossary')).toBeTruthy()
  })
})
