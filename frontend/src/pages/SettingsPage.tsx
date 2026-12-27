import { Save, ShieldCheck } from 'lucide-react'
import { FormEvent, useState } from 'react'
import { PageTitle, Toast } from '../components/Ui'
import { useAuth } from '../hooks/useAuth'
import { api } from '../services/api'

export function SettingsPage() {
  const { user, setUser } = useAuth()
  const [name, setName] = useState(user?.full_name || '')
  const [location, setLocation] = useState(user?.location || '')
  const [message, setMessage] = useState('')
  const [saving, setSaving] = useState(false)
  async function submit(event: FormEvent) { event.preventDefault(); setSaving(true); setMessage(''); try { const updated = await api.updateMe({ full_name: name, location: location || null }); setUser(updated); setMessage('Profile saved.') } catch (e) { setMessage(e instanceof Error ? e.message : 'Unable to save') } finally { setSaving(false); window.setTimeout(() => setMessage(''), 4000) } }
  return <><Toast message={message}/><PageTitle eyebrow="Your account" title="Profile & settings" description="Keep your details current for more relevant crop care advice."/><div className="grid gap-6 lg:grid-cols-[1.1fr_.9fr]"><form onSubmit={submit} className="card p-7"><h2 className="font-display text-lg font-extrabold">Profile details</h2><div className="mt-6 space-y-5"><label className="field-label">Full name<input className="field-input" value={name} onChange={e => setName(e.target.value)} minLength={2} required/></label><label className="field-label">Email address<input className="field-input bg-canvas text-muted" value={user?.email || ''} readOnly/></label><label className="field-label">Farm location<input className="field-input" value={location} onChange={e => setLocation(e.target.value)} placeholder="City or region"/></label></div>{message && <div role="status" className="mt-5 rounded-xl bg-lime-300/30 p-3 text-sm text-forest-900">{message}</div>}<button disabled={saving} className="btn-primary mt-6"><Save size={17}/>{saving ? 'Saving...' : 'Save changes'}</button></form><div className="card h-fit p-7"><div className="mb-5 grid size-12 place-items-center rounded-2xl bg-lime-300/50 text-forest-900"><ShieldCheck size={23}/></div><h2 className="font-display text-lg font-extrabold">Your data stays yours</h2><p className="mt-3 text-sm leading-relaxed text-muted">Your analyses, photos, advisories and care plans are available only to your account. You can delete an analysis and its associated records from Detection history.</p><div className="mt-6 rounded-xl bg-canvas p-4 text-sm text-muted">AI findings are based on image evidence and should be checked with a local agricultural expert for important decisions.</div></div></div></>
}



