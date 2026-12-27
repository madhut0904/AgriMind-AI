import { Search, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { ProtectedImage } from '../components/ProtectedImage'
import { EmptyState, ErrorBox, Loading, PageTitle, StatusPill } from '../components/Ui'
import { useData } from '../hooks/useData'
import { api } from '../services/api'
import { formatDate, percent } from '../utils/format'

export function HistoryPage() {
  const { data, setData, loading, error, refresh } = useData(api.history)
  const [query, setQuery] = useState('')
  const [actionError, setActionError] = useState('')
  const filtered = data?.filter(a => `${a.crop_name} ${a.predicted_disease || ''}`.toLowerCase().includes(query.toLowerCase())) || []
  async function remove(id: number) { if (!window.confirm('Delete this analysis and its care plan?')) return; try { await api.deleteAnalysis(id); setData(current => current?.filter(a => a.id !== id) || null) } catch (e) { setActionError(e instanceof Error ? e.message : 'Could not delete analysis') } }
  return <><PageTitle eyebrow="Your records" title="Detection history" description="Every crop observation, advisory and plan in one place." action={<div className="relative"><Search size={17} className="absolute left-4 top-1/2 -translate-y-1/2 text-muted"/><input aria-label="Search analyses" className="field-input mt-0 pl-11" placeholder="Search crop or finding" value={query} onChange={e => setQuery(e.target.value)}/></div>}/>{actionError && <ErrorBox message={actionError}/ >}{loading ? <Loading/> : error ? <ErrorBox message={error} retry={refresh}/> : !data?.length ? <EmptyState title="No analyses yet" description="Upload a crop image to start a searchable record of your field observations."/> : <div className="card table-wrap"><table className="data-table"><thead><tr><th>Crop</th><th>Possible finding</th><th>Date</th><th>Confidence</th><th>Status</th><th></th></tr></thead><tbody>{filtered.map(a => <tr key={a.id}><td><Link to={`/app/results/${a.id}`} className="flex items-center gap-3 font-bold hover:text-forest-700"><ProtectedImage id={a.id} className="size-11 rounded-lg object-cover"/>{a.crop_name}</Link></td><td className="text-muted">{a.predicted_disease || 'No clear identification'}</td><td className="text-muted">{formatDate(a.created_at)}</td><td className="font-bold text-forest-800">{percent(a.confidence_score)}</td><td><StatusPill status={a.analysis_status}/></td><td><button aria-label={`Delete ${a.crop_name} analysis`} onClick={() => remove(a.id)} className="rounded-lg p-2 text-muted hover:bg-red-50 hover:text-red-700"><Trash2 size={17}/></button></td></tr>)}</tbody></table>{filtered.length === 0 && <div className="p-8 text-center text-muted">No analyses match your search.</div>}</div>}</>
}

