import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import AppLayout from '../components/layout/AppLayout'
import { api } from '../services/api'
import type { Ticket } from '../types/ticket'

export default function TicketsPage({ assigned = false }: { assigned?: boolean }) {
  const [tickets, setTickets] = useState<Ticket[]>([])
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [priority, setPriority] = useState('')
  const [loading, setLoading] = useState(true)
  const [isAdmin, setIsAdmin] = useState(false)
  const [routing, setRouting] = useState(false)
  const [routingMessage, setRoutingMessage] = useState('')

  const load = async () => {
    setLoading(true)
    const params: Record<string, string> = {}
    if (assigned) params.assigned_to_me = 'true'
    if (search) params.search = search
    if (status) params.status = status
    if (priority) params.priority = priority
    try {
      const { data } = await api.get('/api/v1/tickets', { params })
      setTickets(data.items)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
    api.get('/api/v1/auth/me').then(({ data }) => setIsAdmin(data.role === 'Admin'))
  }, [])

  const routeUnassigned = async () => {
    setRouting(true)
    setRoutingMessage('')
    try {
      const { data } = await api.post('/api/v1/tickets/route-unassigned')
      setRoutingMessage(`${data.assigned} tickets assigned; ${data.unassigned} remain unassigned.`)
      await load()
    } catch {
      setRoutingMessage('Could not route unassigned tickets.')
    } finally {
      setRouting(false)
    }
  }

  return (
    <AppLayout>
      <div className="mb-6 flex items-end justify-between gap-4">
        <div><p className="text-sm text-indigo-600">Workspace</p><h1 className="mt-1 text-2xl font-semibold">{assigned ? 'My assigned tickets' : 'Tickets'}</h1></div>
        {!assigned && isAdmin && <button onClick={routeUnassigned} disabled={routing} className="rounded-lg border border-indigo-200 px-4 py-2 text-sm font-medium text-indigo-700 disabled:opacity-50">{routing ? 'Routing tickets...' : 'Route unassigned'}</button>}
      </div>
      {routingMessage && <p className="mb-4 rounded-lg bg-indigo-50 px-4 py-3 text-sm text-indigo-800">{routingMessage}</p>}
      <div className="mb-4 grid gap-3 rounded-xl border border-slate-200 bg-white p-4 md:grid-cols-[1fr_180px_180px]">
        <input value={search} onChange={(event) => setSearch(event.target.value)} onBlur={load} placeholder="Search tickets..." className="rounded-lg border border-slate-300 px-3 py-2" />
        <select value={status} onChange={(event) => { setStatus(event.target.value); setTimeout(load, 0) }} className="rounded-lg border border-slate-300 px-3 py-2">
          <option value="">All statuses</option><option>Open</option><option>In Progress</option><option>Pending Customer</option><option>Resolved</option><option>Closed</option>
        </select>
        <select value={priority} onChange={(event) => { setPriority(event.target.value); setTimeout(load, 0) }} className="rounded-lg border border-slate-300 px-3 py-2">
          <option value="">All priorities</option><option>Low</option><option>Medium</option><option>High</option><option>Critical</option>
        </select>
      </div>
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
        {loading ? <p className="p-6 text-slate-500">Loading tickets...</p> : tickets.length === 0 ? (
          <div className="p-10 text-center"><p className="font-medium">No tickets found</p><Link to="/tickets/new" className="mt-2 inline-block text-sm text-indigo-600">Create your first ticket</Link></div>
        ) : (
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50 text-slate-500"><tr><th className="px-5 py-3">Ticket</th><th className="px-5 py-3">Status</th><th className="px-5 py-3">Priority</th><th className="px-5 py-3">Updated</th></tr></thead>
            <tbody>{tickets.map((ticket) => (
              <tr key={ticket.id} className="border-b border-slate-100 last:border-0">
                <td className="px-5 py-4"><Link to={`/tickets/${ticket.id}`} className="font-medium text-indigo-700">{ticket.ticket_number}</Link><p className="mt-1 text-slate-600">{ticket.subject}</p></td>
                <td className="px-5 py-4">{ticket.status}</td><td className="px-5 py-4">{ticket.priority}</td><td className="px-5 py-4 text-slate-500">{new Date(ticket.updated_at).toLocaleDateString()}</td>
              </tr>
            ))}</tbody>
          </table>
        )}
      </div>
    </AppLayout>
  )
}
