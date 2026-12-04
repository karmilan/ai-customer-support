import type { ReactNode } from 'react'
import { Inbox, LayoutDashboard, LogOut, Plus, Settings } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'

export default function AppLayout({ children }: { children: ReactNode }) {
  const navigate = useNavigate()
  const logout = () => {
    localStorage.removeItem('access_token')
    navigate('/login')
  }

  return (
    <main className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <Link to="/tickets" className="flex items-center gap-2 font-semibold">
            <span className="grid h-9 w-9 place-items-center rounded-lg bg-indigo-600 text-white"><Inbox size={18} /></span>
            Support Desk
          </Link>
          <nav className="ml-8 hidden items-center gap-5 text-sm md:flex">
            <Link to="/dashboard" className="flex items-center gap-2 text-slate-600"><LayoutDashboard size={16} /> Dashboard</Link>
            <Link to="/tickets" className="flex items-center gap-2 text-slate-600"><Inbox size={16} /> Tickets</Link>
            <Link to="/tickets/assigned" className="flex items-center gap-2 text-slate-600">Assigned</Link>
          </nav>
          <div className="flex items-center gap-2">
            <Link to="/tickets/new" className="flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white">
              <Plus size={16} /> New ticket
            </Link>
            <Link to="/settings" className="grid h-9 w-9 place-items-center rounded-lg border border-slate-200 text-slate-500" title="Settings"><Settings size={17} /></Link>
            <button onClick={logout} className="grid h-9 w-9 place-items-center rounded-lg border border-slate-200 text-slate-500" title="Log out">
              <LogOut size={17} />
            </button>
          </div>
        </div>
      </header>
      <div className="mx-auto max-w-6xl px-6 py-8">{children}</div>
    </main>
  )
}
