import { Sprout } from 'lucide-react'
import { Link } from 'react-router-dom'

export function Brand({ light = false }: Readonly<{ light?: boolean }>) {
  return <Link to="/" className={`flex items-center gap-3 font-display text-xl font-extrabold tracking-tight ${light ? 'text-white' : 'text-forest-900'}`}><span className="grid size-10 place-items-center rounded-2xl bg-lime-400 text-forest-950"><Sprout size={23} strokeWidth={2.5} /></span><span>AgriMind <span className={light ? 'text-lime-300' : 'text-forest-700'}>AI</span></span></Link>
}

