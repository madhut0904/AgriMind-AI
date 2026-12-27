import { useEffect, useState } from 'react'
import { ImageOff } from 'lucide-react'
import { api } from '../services/api'

export function ProtectedImage({ id, className = '' }: Readonly<{ id: number; className?: string }>) {
  const [url, setUrl] = useState('')
  useEffect(() => { let active = true; let objectUrl = ''; api.image(id).then(value => { objectUrl = value; if (active) setUrl(value); else URL.revokeObjectURL(value) }).catch(() => {}); return () => { active = false; if (objectUrl) URL.revokeObjectURL(objectUrl) } }, [id])
  return url ? <img src={url} alt="Uploaded crop leaf" className={className} /> : <div className={`grid place-items-center bg-lime-300/20 text-forest-700 ${className}`}><ImageOff size={24}/></div>
}

