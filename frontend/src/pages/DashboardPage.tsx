import { useEffect, useState } from 'react'
import { Area, AreaChart, Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { AlertCircle, CheckCircle2, Inbox, Ticket } from 'lucide-react'
import { Link } from 'react-router-dom'
import AppLayout from '../components/layout/AppLayout'
import { api } from '../services/api'

type Overview = {
  total_tickets: number
  open_tickets: number
  resolved_tickets: number
  high_priority_tickets: number
  recent_tickets: Array<{
    id: number
    ticket_number: string
    subject: string
    status: string
    priority: string
    created_at: string
  }>
}

type Statistics = {
  tickets_by_category: Array<{ name: string; count: number }>
  tickets_by_priority: Array<{ name: string; count: number }>
  ticket_volume: Array<{ date: string; count: number }>
}

export default function DashboardPage() {
  const [overview, setOverview] = useState<Overview | null>(null)
  const [statistics, setStatistics] = useState<Statistics | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([
      api.get('/api/v1/dashboard/overview'),
      api.get('/api/v1/dashboard/statistics'),
    ]).then(([overviewResult, statisticsResult]) => {
      setOverview(overviewResult.data)
      setStatistics(statisticsResult.data)
    }).catch(() => setError('Dashboard data could not be loaded.'))
  }, [])

  return (
    <AppLayout>
      <div>
        <p className="text-sm font-medium text-indigo-600">Overview</p>
        <h1 className="mt-1 text-2xl font-semibold">Support dashboard</h1>
      </div>
      {error && <p className="mt-6 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">{error}</p>}
      {overview && (
        <>
          <section className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard icon={<Ticket size={20} />} label="Total tickets" value={overview.total_tickets} />
            <StatCard icon={<Inbox size={20} />} label="Open tickets" value={overview.open_tickets} />
            <StatCard icon={<CheckCircle2 size={20} />} label="Resolved" value={overview.resolved_tickets} />
            <StatCard icon={<AlertCircle size={20} />} label="High priority" value={overview.high_priority_tickets} />
          </section>
          {statistics && (
            <section className="mt-6 grid gap-6 lg:grid-cols-2">
              <ChartCard title="Ticket volume">
                <ResponsiveContainer width="100%" height={240}>
                  <AreaChart data={statistics.ticket_volume}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="date" tickFormatter={(value) => value.slice(5)} />
                    <YAxis allowDecimals={false} />
                    <Tooltip />
                    <Area type="monotone" dataKey="count" stroke="#4f46e5" fill="#c7d2fe" />
                  </AreaChart>
                </ResponsiveContainer>
              </ChartCard>
              <ChartCard title="Tickets by category">
                <ResponsiveContainer width="100%" height={240}>
                  <BarChart data={statistics.tickets_by_category} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                    <XAxis type="number" allowDecimals={false} />
                    <YAxis type="category" dataKey="name" width={120} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#6366f1" radius={[0, 4, 4, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </ChartCard>
            </section>
          )}
          <section className="mt-6 overflow-hidden rounded-xl border border-slate-200 bg-white">
            <div className="border-b border-slate-200 px-5 py-4"><h2 className="font-semibold">Recent tickets</h2></div>
            {overview.recent_tickets.length === 0 ? (
              <p className="p-6 text-sm text-slate-500">No tickets yet.</p>
            ) : (
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-50 text-slate-500"><tr><th className="px-5 py-3">Ticket</th><th className="px-5 py-3">Status</th><th className="px-5 py-3">Priority</th></tr></thead>
                <tbody>{overview.recent_tickets.map((ticket) => (
                  <tr key={ticket.id} className="border-t border-slate-100">
                    <td className="px-5 py-4"><Link to={`/tickets/${ticket.id}`} className="font-medium text-indigo-700">{ticket.ticket_number}</Link><p className="mt-1 text-slate-500">{ticket.subject}</p></td>
                    <td className="px-5 py-4">{ticket.status}</td><td className="px-5 py-4">{ticket.priority}</td>
                  </tr>
                ))}</tbody>
              </table>
            )}
          </section>
        </>
      )}
    </AppLayout>
  )
}

function StatCard({ icon, label, value }: { icon: React.ReactNode; label: string; value: number }) {
  return (
    <article className="rounded-xl border border-slate-200 bg-white p-5">
      <div className="flex items-center justify-between"><span className="grid h-10 w-10 place-items-center rounded-lg bg-indigo-50 text-indigo-600">{icon}</span><strong className="text-2xl">{value}</strong></div>
      <p className="mt-3 text-sm text-slate-500">{label}</p>
    </article>
  )
}

function ChartCard({ title, children }: { title: string; children: React.ReactNode }) {
  return <article className="rounded-xl border border-slate-200 bg-white p-5"><h2 className="mb-4 font-semibold">{title}</h2>{children}</article>
}
