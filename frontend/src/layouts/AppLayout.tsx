import { CalendarDays, ChartNoAxesCombined, ClipboardList, History, LayoutDashboard, Leaf, LogOut, Menu, ScanSearch, Settings2, Sprout, X } from 'lucide-react'
import { useState } from 'react'
import { NavLink, Navigate, Outlet, useNavigate } from 'react-router-dom'
import { Brand } from '../components/Brand'
import { useAuth } from '../hooks/useAuth'

const links = [
  { to: '/app', label: 'Overview', icon: LayoutDashboard, end: true },
  { to: '/app/analyze', label: 'Crop analysis', icon: ScanSearch },
  { to: '/app/advisory', label: 'Advisory', icon: Leaf },
  { to: '/app/plans', label: 'Care plans', icon: ClipboardList },
  { to: '/app/calendar', label: 'Calendar', icon: CalendarDays },
  { to: '/app/timeline', label: 'Health timeline', icon: ChartNoAxesCombined },
  { to: '/app/history', label: 'History', icon: History },
]

export function AppLayout() {
  const { user, loading, signOut } = useAuth()
  const [open, setOpen] = useState(false)
  const navigate = useNavigate()
  if (loading) return <div className="grid min-h-screen place-items-center text-forest-900">Loading AgriMind...</div>
  if (!user) return <Navigate to="/login" replace />
  return <div className="min-h-screen bg-canvas text-ink"><aside className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col bg-forest-950 px-4 py-6 text-white transition-transform lg:translate-x-0 ${open ? 'translate-x-0' : '-translate-x-full'}`}><div className="flex items-center justify-between px-3"><Brand light/><button className="lg:hidden" onClick={() => setOpen(false)} aria-label="Close navigation"><X/></button></div><div className="mb-4 mt-10 px-4 text-[10px] font-bold uppercase tracking-[0.2em] text-white/40">Workspace</div><nav className="space-y-1">{links.map(({ to, label, icon: Icon, end }) => <NavLink key={to} to={to} end={end} onClick={() => setOpen(false)} className={({ isActive }) => `flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-semibold transition ${isActive ? 'bg-lime-400 text-forest-950' : 'text-white/70 hover:bg-white/10 hover:text-white'}`}><Icon size={18}/>{label}</NavLink>)}</nav><div className="mt-auto rounded-2xl bg-white/10 p-4"><div className="mb-2 flex items-center gap-2 text-lime-300"><Sprout size={18}/><span className="text-xs font-bold uppercase tracking-widest">Field note</span></div><p className="text-xs leading-relaxed text-white/70">Visual analysis is a guide. Confirm uncertain findings with a local crop expert.</p></div><div className="mt-5 space-y-1"><NavLink to="/app/settings" onClick={() => setOpen(false)} className="flex items-center gap-3 rounded-xl px-4 py-3 text-sm text-white/70 hover:bg-white/10"><Settings2 size={18}/>Settings</NavLink><button onClick={() => { signOut(); navigate('/') }} className="flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-sm text-white/70 hover:bg-white/10"><LogOut size={18}/>Sign out</button></div></aside>{open && <button aria-label="Close navigation" className="fixed inset-0 z-30 bg-black/40 lg:hidden" onClick={() => setOpen(false)}/>}<div className="lg:pl-64"><header className="sticky top-0 z-20 flex h-20 items-center justify-between border-b border-black/5 bg-canvas/90 px-5 backdrop-blur md:px-10"><div className="flex items-center gap-4"><button className="lg:hidden" aria-label="Open navigation" onClick={() => setOpen(true)}><Menu/></button><div className="hidden text-sm text-muted sm:block">Your field intelligence workspace</div></div><div className="flex items-center gap-3"><div className="hidden text-right sm:block"><div className="text-sm font-bold">{user.full_name}</div><div className="text-xs text-muted">{user.location || 'Your farm'}</div></div><div className="grid size-10 place-items-center rounded-full bg-forest-900 font-bold text-white">{user.full_name[0]?.toUpperCase()}</div></div></header><main className="mx-auto max-w-[1480px] px-5 py-8 md:px-10 md:py-10"><Outlet/></main></div></div>
}

