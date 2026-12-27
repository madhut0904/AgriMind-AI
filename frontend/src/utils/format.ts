export const formatDate = (value: string) => new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'short', year: 'numeric' }).format(new Date(value))
export const percent = (value: number | null) => value == null ? '—' : `${Math.round(value * 100)}%`
export const isHealthy = (value: string | null) => !!value && /healthy|no visible disease|none detected/i.test(value)

