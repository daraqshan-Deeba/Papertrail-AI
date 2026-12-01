import { NavLink, Outlet } from 'react-router-dom'
import { Compass, FileStack, LayoutDashboard, Landmark } from 'lucide-react'

const links = [
  { to: '/', label: 'Overview', icon: LayoutDashboard },
  { to: '/documents', label: 'Documents', icon: FileStack },
  { to: '/schemes', label: 'Schemes', icon: Compass },
]

export default function AppShell() {
  return <div className="min-h-screen bg-[#f6f8f6] text-ink">
    <aside className="fixed inset-y-0 left-0 z-20 hidden w-64 flex-col border-r border-slate-200 bg-white lg:flex">
      <a href="/" className="flex items-center gap-3 border-b border-slate-100 px-6 py-5"><span className="grid h-10 w-10 place-items-center rounded-xl bg-ink text-white"><Landmark size={20} /></span><span className="font-semibold">PaperTrail <span className="text-moss">AI</span><span className="mt-0.5 block text-[11px] font-normal text-slate-500">Public services, made clearer</span></span></a>
      <nav className="flex-1 space-y-1 px-3 py-5">{links.map(({ to, label, icon: Icon }) => <NavLink key={to} to={to} end={to === '/'} className={({ isActive }) => `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm transition ${isActive ? 'bg-[#edf5f1] font-medium text-moss' : 'text-slate-600 hover:bg-slate-50'}`}><Icon size={18} />{label}</NavLink>)}</nav>
      <div className="m-3 rounded-xl bg-[#f7f8f6] p-4"><div className="flex items-center gap-2 text-xs font-medium text-ink"><FileStack size={15} className="text-moss" /> Your choice, each time</div><p className="mt-2 text-xs leading-5 text-slate-500">Files stay local unless you choose to send one to OpenAI for an explanation.</p></div>
    </aside>
    <div className="lg:pl-64"><header className="sticky top-0 z-10 border-b border-slate-200 bg-white/95 backdrop-blur"><div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-8"><div className="font-semibold lg:hidden">PaperTrail <span className="text-moss">AI</span></div><div className="hidden text-sm text-slate-500 lg:block">Guidance for your next step</div><div className="flex items-center gap-2 rounded-full bg-[#f3f6f4] px-3 py-1.5 text-xs text-slate-600"><span className="h-2 w-2 rounded-full bg-emerald-500" /> Local workspace</div></div><nav className="flex gap-1 overflow-x-auto px-3 pb-2 lg:hidden">{links.map(({ to, label }) => <NavLink key={to} to={to} end={to === '/'} className={({ isActive }) => `whitespace-nowrap rounded-full px-3 py-1.5 text-xs ${isActive ? 'bg-ink text-white' : 'bg-slate-100 text-slate-600'}`}>{label}</NavLink>)}</nav></header>
      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-8"><Outlet /></main>
      <footer className="mx-auto max-w-6xl px-4 pb-8 text-xs leading-5 text-slate-500 sm:px-8">Guidance is informational. The relevant government authority makes all final decisions. Only records marked verified should be treated as official scheme information.</footer>
    </div>
  </div>
}
