import { ExternalLink, Leaf } from 'lucide-react'
import { Link } from 'react-router-dom'
import { EmptyState, ErrorBox, Loading, PageTitle } from '../components/Ui'
import { useData } from '../hooks/useData'
import { api } from '../services/api'
import { formatDate } from '../utils/format'

export function AdvisoryPage() {
  const { data, loading, error, refresh } = useData(api.history)
  const analyses = data?.filter(a => a.advisory) || []
  return <><PageTitle eyebrow="Agricultural guidance" title="Advisory library" description="Practical advice connected to your own crop observations and reference sources."/>{loading ? <Loading/> : error ? <ErrorBox message={error} retry={refresh}/> : analyses.length === 0 ? <EmptyState title="No advisories yet" description="Analyze a crop photo to receive an advisory grounded in reference guidance."/> : <div className="grid gap-5 lg:grid-cols-2">{analyses.map(a => <div key={a.id} className="card p-7"><div className="mb-5 flex items-center justify-between"><span className="grid size-12 place-items-center rounded-2xl bg-lime-300/50 text-forest-900"><Leaf size={22}/></span><span className="text-xs text-muted">{formatDate(a.created_at)}</span></div><div className="text-xs font-bold uppercase tracking-widest text-forest-700">{a.crop_name} · {a.growth_stage}</div><h2 className="mt-2 font-display text-xl font-extrabold">{a.predicted_disease || 'Care guidance'}</h2><p className="mt-3 line-clamp-3 text-sm leading-relaxed text-muted">{a.advisory?.disease_explanation}</p><div className="mt-5 border-t border-forest-900/5 pt-4"><div className="mb-2 text-xs font-bold uppercase tracking-widest text-muted">Sources</div>{a.advisory?.knowledge_sources.slice(0, 2).map(source => <a key={source.url} href={source.url} rel="noreferrer" target="_blank" className="mr-3 inline-flex items-center gap-1 text-xs font-semibold text-forest-700 hover:underline">{source.title}<ExternalLink size={12}/></a>)}</div><Link to={`/app/results/${a.id}`} className="mt-6 inline-flex text-sm font-bold text-forest-800 hover:underline">Read full advisory →</Link></div>)}</div>}</>
}

