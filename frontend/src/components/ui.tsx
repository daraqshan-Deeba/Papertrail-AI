import type { ButtonHTMLAttributes, CSSProperties, InputHTMLAttributes, ReactNode, SelectHTMLAttributes } from 'react'
import { LoaderCircle } from 'lucide-react'
import { Slot } from '@radix-ui/react-slot'

export function Button({ children, variant = 'primary', className = '', asChild = false, ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: 'primary' | 'secondary' | 'ghost' | 'danger'; asChild?: boolean }) {
  const variants = { primary: 'bg-moss text-white hover:bg-[#285e50]', secondary: 'border border-slate-200 bg-white text-ink hover:bg-slate-50', ghost: 'text-slate-600 hover:bg-slate-100', danger: 'text-red-700 hover:bg-red-50' }
  const classes = `inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-medium transition disabled:cursor-not-allowed disabled:opacity-50 ${variants[variant]} ${className}`
  const Component = asChild ? Slot : 'button'
  return <Component className={classes} {...props as any}>{children}</Component>
}
export function Card({ children, className = '', style }: { children: ReactNode; className?: string; style?: CSSProperties }) { return <section style={style} className={`rounded-2xl border border-slate-200 bg-white p-5 shadow-sm ${className}`}>{children}</section> }
export function Field({ label, hint, children }: { label: string; hint?: string; children: ReactNode }) { return <label className="grid gap-2 text-sm font-medium text-slate-700">{label}{children}{hint && <span className="text-xs font-normal text-slate-500">{hint}</span>}</label> }
export function Input(props: InputHTMLAttributes<HTMLInputElement>) { return <input {...props} className={`w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-sm text-ink outline-none placeholder:text-slate-400 focus:border-moss focus:ring-2 focus:ring-moss/10 ${props.className || ''}`} /> }
export function Select(props: SelectHTMLAttributes<HTMLSelectElement>) { return <select {...props} className={`w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-sm text-ink outline-none focus:border-moss focus:ring-2 focus:ring-moss/10 ${props.className || ''}`}>{props.children}</select> }
export function Badge({ children, tone = 'neutral' }: { children: ReactNode; tone?: 'neutral' | 'green' | 'amber' }) { const tones = { neutral: 'bg-slate-100 text-slate-600', green: 'bg-emerald-50 text-emerald-700', amber: 'bg-amber-50 text-amber-800' }; return <span className={`inline-flex rounded-full px-2.5 py-1 text-xs font-medium ${tones[tone]}`}>{children}</span> }
export function ErrorNotice({ children }: { children: ReactNode }) { return <div role="alert" className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">{children}</div> }
export function Loading() { return <div className="flex items-center gap-2 py-8 text-sm text-slate-500"><LoaderCircle className="animate-spin" size={18} /> Loading…</div> }
