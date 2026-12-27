import { AlertCircle, ArrowRight, LoaderCircle } from 'lucide-react'
import { Link } from 'react-router-dom'

export function PageTitle({ eyebrow, title, description, action }: Readonly<{ eyebrow: string; title: string; description?: string; action?: React.ReactNode }>) {
  return <div className="mb-8 flex flex-wrap items-end justify-between gap-4"><div><div className="eyebrow">{eyebrow}</div><h1 className="font-display text-3xl font-extrabold tracking-tight text-ink md:text-4xl">{title}</h1>{description && <p className="mt-2 max-w-2xl text-muted">{description}</p>}</div>{action}</div>
}

export function EmptyState({ title, description, action = '/app/analyze', label = 'Analyze a crop' }: Readonly<{ title: string; description: string; action?: string; label?: string }>) {
  return <div className="card flex flex-col items-center px-8 py-16 text-center"><div className="mb-5 grid size-16 place-items-center rounded-3xl bg-lime-300/50 text-forest-800"><AlertCircle size={28} /></div><h3 className="font-display text-xl font-bold">{title}</h3><p className="mt-2 max-w-md text-muted">{description}</p><Link className="btn-primary mt-6" to={action}>{label}<ArrowRight size={17}/></Link></div>
}

export function Loading({ label = 'Loading your farm data...' }: Readonly<{ label?: string }>) {
  return <div className="card p-8" role="status"><div className="flex items-center gap-3 text-muted"><LoaderCircle className="animate-spin text-forest-700" size={20}/>{label}</div><div className="mt-6 grid animate-pulse gap-3"><div className="h-5 w-2/5 rounded-full bg-forest-900/10"/><div className="h-4 w-4/5 rounded-full bg-forest-900/5"/><div className="h-4 w-3/5 rounded-full bg-forest-900/5"/></div></div>
}

export function Toast({ message }: Readonly<{ message: string }>) {
  return message ? <div role="status" className="fixed bottom-6 right-6 z-50 rounded-2xl bg-forest-950 px-5 py-3 text-sm font-semibold text-white shadow-xl">{message}</div> : null
}

export function ErrorBox({ message, retry }: Readonly<{ message: string; retry?: () => void }>) {
  return <div className="rounded-2xl border border-red-200 bg-red-50 p-5 text-red-800"><strong>Could not load data.</strong> {message} {retry && <button className="ml-2 font-bold underline" onClick={retry}>Try again</button>}</div>
}

export function StatusPill({ status }: Readonly<{ status: string }>) {
  const good = status === 'completed'
  return <span className={`inline-flex rounded-full px-3 py-1 text-xs font-bold capitalize ${good ? 'bg-lime-300/55 text-forest-900' : status === 'failed' ? 'bg-red-100 text-red-700' : 'bg-amber-100 text-amber-800'}`}>{status}</span>
}

