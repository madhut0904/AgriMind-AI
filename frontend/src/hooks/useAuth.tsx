import { createContext, useContext, useEffect, useState } from 'react'
import { api, getToken, setToken } from '../services/api'
import type { AuthResponse, User } from '../types'

type AuthContextValue = { user: User | null; loading: boolean; signIn: (response: AuthResponse) => void; signOut: () => void; setUser: (user: User) => void }
const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: Readonly<{ children: React.ReactNode }>) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(!!getToken())
  useEffect(() => { if (getToken()) api.me().then(setUser).catch(() => setToken(null)).finally(() => setLoading(false)) }, [])
  const signIn = (response: AuthResponse) => { setToken(response.access_token); setUser(response.user) }
  const signOut = () => { setToken(null); setUser(null) }
  return <AuthContext.Provider value={{ user, loading, signIn, signOut, setUser }}>{children}</AuthContext.Provider>
}

export function useAuth() { const value = useContext(AuthContext); if (!value) throw new Error('AuthProvider missing'); return value }

