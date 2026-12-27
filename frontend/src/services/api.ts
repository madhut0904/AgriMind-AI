import type { Analysis, AuthResponse, Plan, Task, User } from '../types'

const base = import.meta.env.VITE_API_URL ?? ''
const tokenKey = 'agrimind_token'
export const getToken = () => localStorage.getItem(tokenKey)
export const setToken = (token: string | null) => token ? localStorage.setItem(tokenKey, token) : localStorage.removeItem(tokenKey)

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getToken()
  const headers = new Headers(init.headers)
  if (token) headers.set('Authorization', `Bearer ${token}`)
  if (init.body && !(init.body instanceof FormData)) headers.set('Content-Type', 'application/json')
  const response = await fetch(base + path, { ...init, headers })
  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try { const body = await response.json(); message = typeof body.detail === 'string' ? body.detail : message } catch { /* use status */ }
    throw new Error(message)
  }
  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}

export const api = {
  register: (data: { full_name: string; email: string; password: string; location?: string }) => request<AuthResponse>('/api/auth/register', { method: 'POST', body: JSON.stringify(data) }),
  login: (data: { email: string; password: string }) => request<AuthResponse>('/api/auth/login', { method: 'POST', body: JSON.stringify(data) }),
  me: () => request<User>('/api/auth/me'),
  updateMe: (data: { full_name: string; location: string | null }) => request<User>('/api/auth/me', { method: 'PATCH', body: JSON.stringify(data) }),
  history: () => request<Analysis[]>('/api/crops/history'),
  analysis: (id: number) => request<Analysis>(`/api/crops/${id}`),
  analyze: (data: FormData) => request<Analysis>('/api/crops/analyze', { method: 'POST', body: data }),
  deleteAnalysis: (id: number) => request<void>(`/api/crops/${id}`, { method: 'DELETE' }),
  plans: () => request<Plan[]>('/api/plans'),
  plan: (id: number) => request<Plan>(`/api/plans/${id}`),
  generatePlan: (analysis_id: number) => request<Plan>('/api/plans/generate', { method: 'POST', body: JSON.stringify({ analysis_id }) }),
  updateTask: (id: number, status: Task['status']) => request<Task>(`/api/tasks/${id}`, { method: 'PATCH', body: JSON.stringify({ status }) }),
  image: async (id: number) => { const response = await fetch(`${base}/api/crops/${id}/image`, { headers: { Authorization: `Bearer ${getToken()}` } }); if (!response.ok) throw new Error('Image unavailable'); return URL.createObjectURL(await response.blob()) }
}

