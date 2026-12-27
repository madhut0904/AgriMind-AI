import { CalendarDays, CheckCircle2, Circle } from 'lucide-react'
import { useMemo, useState } from 'react'
import { EmptyState, ErrorBox, Loading, PageTitle } from '../components/Ui'
import { useData } from '../hooks/useData'
import { api } from '../services/api'
import { formatDate } from '../utils/format'

export function CalendarPage() {
  const { data, setData, loading, error, refresh } = useData(api.plans)
  const [month, setMonth] = useState(() => new Date().toISOString().slice(0, 7))
  const tasks = useMemo(() => (data || []).flatMap(plan => plan.tasks.map(task => ({ ...task, plan: plan.plan_title }))).filter(task => task.scheduled_date.startsWith(month)).sort((a,b) => a.scheduled_date.localeCompare(b.scheduled_date)), [data, month])
  const toggle = async (id: number, status: 'pending' | 'completed') => { try { const updated = await api.updateTask(id, status === 'pending' ? 'completed' : 'pending'); setData(plans => plans?.map(p => ({...p, tasks: p.tasks.map(t => t.id === id ? updated : t)})) || null) } catch { void refresh() } }
  return <><PageTitle eyebrow="Stay on schedule" title="Crop care calendar" description="A dated view of every pending and completed care task." action={<input aria-label="Choose month" type="month" className="field-input mt-0 w-auto" value={month} onChange={e => setMonth(e.target.value)}/>}/>{loading ? <Loading/> : error ? <ErrorBox message={error} retry={refresh}/> : !data?.length ? <EmptyState title="Your calendar is waiting" description="Analyze a crop to create a dated care plan."/> : <div className="card overflow-hidden"><div className="flex items-center gap-3 border-b border-forest-900/5 p-6 text-forest-900"><CalendarDays size={21}/><h2 className="font-display text-lg font-extrabold">{new Date(`${month}-01T00:00:00`).toLocaleDateString('en-IN', { month: 'long', year: 'numeric' })}</h2><span className="ml-auto text-sm text-muted">{tasks.length} tasks</span></div>{tasks.length === 0 ? <div className="p-10 text-center text-muted">No tasks scheduled in this month.</div> : <div className="divide-y divide-forest-900/5">{tasks.map(task => <button key={task.id} onClick={() => toggle(task.id, task.status)} className="flex w-full items-start gap-4 px-6 py-5 text-left hover:bg-canvas"><div className="w-20 shrink-0 text-sm font-bold text-forest-700">{formatDate(task.scheduled_date)}</div><span className="text-forest-700">{task.status === 'completed' ? <CheckCircle2 size={21}/> : <Circle size={21}/>}</span><div className="flex-1"><div className={`font-bold ${task.status === 'completed' ? 'text-muted line-through' : ''}`}>{task.task_name}</div><p className="mt-1 text-sm text-muted">{task.task_description}</p><span className="mt-2 inline-block rounded-full bg-lime-300/30 px-3 py-1 text-xs text-forest-900">{task.plan}</span></div></button>)}</div>}</div>}</>
}

