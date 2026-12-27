import { ArrowRight, Leaf } from 'lucide-react'
import { FormEvent, useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { Brand } from '../components/Brand'
import { useAuth } from '../hooks/useAuth'
import { api } from '../services/api'

export function AuthPage({ mode }: Readonly<{ mode: 'login' | 'register' }>) {
  const { user, signIn } = useAuth()
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  if (user) return <Navigate to="/app" replace/>
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    try { const response = mode === 'login' ? await api.login({ email: String(form.get('email')), password: String(form.get('password')) }) : await api.register({ full_name: String(form.get('full_name')), email: String(form.get('email')), password: String(form.get('password')), location: String(form.get('location') || '') }); signIn(response); navigate('/app') }
    catch (e) { setError(e instanceof Error ? e.message : 'Unable to continue') } finally { setBusy(false) }
  }
  return <div className="grid min-h-screen bg-canvas lg:grid-cols-2"><div className="flex flex-col p-6 sm:p-10"><Brand/><div className="mx-auto flex w-full max-w-md flex-1 flex-col justify-center py-12"><div className="eyebrow">Your field starts here</div><h1 className="mt-3 font-display text-4xl font-extrabold tracking-tight">{mode === 'login' ? 'Welcome back.' : 'Create your account.'}</h1><p className="mt-3 text-muted">{mode === 'login' ? 'Sign in to continue caring for your crops.' : 'Build a clearer picture of your crop health.'}</p><form className="mt-9 space-y-5" onSubmit={submit}>{mode === 'register' && <><label className="field-label">Full name<input className="field-input" name="full_name" required minLength={2} placeholder="Your name"/></label><label className="field-label">Farm location<input className="field-input" name="location" placeholder="City or region"/></label></>}<label className="field-label">Email address<input className="field-input" type="email" name="email" required placeholder="you@example.com"/></label><label className="field-label">Password<input className="field-input" type="password" name="password" required minLength={mode === 'register' ? 8 : undefined} placeholder="At least 8 characters"/></label>{error && <div role="alert" className="rounded-xl bg-red-50 p-3 text-sm text-red-700">{error}</div>}<button disabled={busy} className="btn-primary w-full justify-center">{busy ? 'Please wait...' : mode === 'login' ? 'Sign in' : 'Create account'}<ArrowRight size={18}/></button></form><p className="mt-6 text-center text-sm text-muted">{mode === 'login' ? <>New to AgriMind? <Link className="font-bold text-forest-800 hover:underline" to="/register">Create an account</Link></> : <>Already have an account? <Link className="font-bold text-forest-800 hover:underline" to="/login">Sign in</Link></>}</p></div></div><div className="relative hidden overflow-hidden bg-forest-950 p-16 text-white lg:flex lg:flex-col lg:justify-end"><div className="absolute right-[-10%] top-[-10%] size-[600px] rounded-full border-[100px] border-lime-300/10"/><div className="absolute bottom-[18%] left-[15%] rotate-[-25deg] text-lime-300/70"><Leaf size={310} strokeWidth={0.8}/></div><div className="relative"><div className="mb-5 inline-flex rounded-full bg-lime-400/15 px-4 py-2 text-xs font-bold uppercase tracking-widest text-lime-300">Observe · Understand · Act</div><h2 className="max-w-md font-display text-4xl font-extrabold leading-tight">A healthier field starts with a clearer view.</h2><p className="mt-4 max-w-md leading-relaxed text-white/60">Bring your photos, observations and care tasks together in one intelligent workspace.</p></div></div></div>
}

