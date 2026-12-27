import '@testing-library/jest-dom/vitest'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { AuthProvider } from '../hooks/useAuth'
import { AuthPage } from './AuthPages'

beforeEach(() => { localStorage.clear() })
afterEach(() => { vi.unstubAllGlobals() })

it('registers a farmer and opens the dashboard', async () => {
  const fetchMock = vi.fn().mockResolvedValue({ ok: true, status: 201, json: async () => ({ access_token: 'test-token', token_type: 'bearer', user: { id: 1, full_name: 'Asha Farmer', email: 'asha@example.com', location: 'Pune', created_at: new Date().toISOString() } }) })
  vi.stubGlobal('fetch', fetchMock)
  render(<MemoryRouter initialEntries={['/register']}><AuthProvider><Routes><Route path="/register" element={<AuthPage mode="register"/>}/><Route path="/app" element={<div>Dashboard ready</div>}/></Routes></AuthProvider></MemoryRouter>)
  fireEvent.change(screen.getByPlaceholderText('Your name'), { target: { value: 'Asha Farmer' } })
  fireEvent.change(screen.getByPlaceholderText('City or region'), { target: { value: 'Pune' } })
  fireEvent.change(screen.getByPlaceholderText('you@example.com'), { target: { value: 'asha@example.com' } })
  fireEvent.change(screen.getByPlaceholderText('At least 8 characters'), { target: { value: 'strong-password' } })
  fireEvent.click(screen.getByRole('button', { name: /Create account/i }))
  await waitFor(() => expect(screen.getByText('Dashboard ready')).toBeInTheDocument())
  expect(fetchMock).toHaveBeenCalledWith('/api/auth/register', expect.objectContaining({ method: 'POST' }))
  expect(localStorage.getItem('agrimind_token')).toBe('test-token')
})

