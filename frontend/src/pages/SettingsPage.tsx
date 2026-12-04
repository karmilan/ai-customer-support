import { useEffect, useState } from 'react'
import AppLayout from '../components/layout/AppLayout'
import { api } from '../services/api'

type UserProfile = {
  id: number
  full_name: string
  email: string
  role: string
}

type Agent = {
  id: number
  full_name: string
  email: string
  department: string | null
}

export default function SettingsPage() {
  const [profile, setProfile] = useState<UserProfile | null>(null)
  const [agents, setAgents] = useState<Agent[]>([])
  const [departments, setDepartments] = useState<Record<number, string>>({})
  const [message, setMessage] = useState('')
  const [newAgent, setNewAgent] = useState({ full_name: '', email: '', password: '', department: '' })

  useEffect(() => {
    api.get('/api/v1/auth/me').then(async ({ data }) => {
      setProfile(data)
      if (data.role === 'Admin') {
        const { data: agentData } = await api.get('/api/v1/users/agents')
        setAgents(agentData)
        setDepartments(Object.fromEntries(agentData.map((agent: Agent) => [agent.id, agent.department ?? ''])))
      }
    })
  }, [])

  const saveDepartment = async (agent: Agent) => {
    setMessage('')
    try {
      const { data } = await api.patch(`/api/v1/users/${agent.id}/department`, {
        department: departments[agent.id],
      })
      setAgents((current) => current.map((item) => item.id === agent.id ? data : item))
      setMessage(`Department updated for ${agent.full_name}.`)
    } catch {
      setMessage('Could not update the agent department.')
    }
  }

  const createAgent = async (event: React.FormEvent) => {
    event.preventDefault()
    setMessage('')
    try {
      const { data } = await api.post('/api/v1/users/agents', newAgent)
      setAgents((current) => [...current, data])
      setDepartments((current) => ({ ...current, [data.id]: data.department ?? '' }))
      setNewAgent({ full_name: '', email: '', password: '', department: '' })
      setMessage(`Support agent ${data.full_name} created.`)
    } catch {
      setMessage('Could not create support agent. Check the email and required fields.')
    }
  }

  return (
    <AppLayout>
      <div className="max-w-3xl space-y-6">
        <section className="rounded-xl border border-slate-200 bg-white p-6">
          <h1 className="text-2xl font-semibold">Settings</h1>
          {profile ? (
            <dl className="mt-6 space-y-5">
              <Setting label="Full name" value={profile.full_name} />
              <Setting label="Email" value={profile.email} />
              <Setting label="Role" value={profile.role} />
            </dl>
          ) : (
            <p className="mt-6 text-sm text-slate-500">Loading profile...</p>
          )}
        </section>

        {profile?.role === 'Admin' && (
          <section className="rounded-xl border border-slate-200 bg-white p-6">
            <h2 className="text-lg font-semibold">Agent departments</h2>
            <p className="mt-1 text-sm text-slate-500">Tickets route to matching departments. General Support is the fallback.</p>
            {message && <p className="mt-4 rounded-lg bg-indigo-50 px-3 py-2 text-sm text-indigo-800">{message}</p>}
            <div className="mt-5 space-y-4">
              {agents.map((agent) => (
                <div key={agent.id} className="grid gap-3 rounded-lg border border-slate-200 p-4 sm:grid-cols-[1fr_1fr_auto] sm:items-end">
                  <div><p className="font-medium">{agent.full_name}</p><p className="text-sm text-slate-500">{agent.email}</p></div>
                  <label className="text-sm font-medium">Department
                    <input
                      value={departments[agent.id] ?? ''}
                      onChange={(event) => setDepartments({ ...departments, [agent.id]: event.target.value })}
                      className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2"
                    />
                  </label>
                  <button onClick={() => saveDepartment(agent)} className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white">Save</button>
                </div>
              ))}
              {agents.length === 0 && <p className="text-sm text-slate-500">No support agents found.</p>}
            </div>
            <form onSubmit={createAgent} className="mt-6 border-t border-slate-200 pt-5">
              <h3 className="font-medium">Add support agent</h3>
              <div className="mt-3 grid gap-3 sm:grid-cols-2">
                <input required minLength={2} placeholder="Full name" value={newAgent.full_name} onChange={(event) => setNewAgent({ ...newAgent, full_name: event.target.value })} className="rounded-lg border border-slate-300 px-3 py-2 text-sm" />
                <input required type="email" placeholder="Email" value={newAgent.email} onChange={(event) => setNewAgent({ ...newAgent, email: event.target.value })} className="rounded-lg border border-slate-300 px-3 py-2 text-sm" />
                <input required minLength={8} type="password" placeholder="Temporary password" value={newAgent.password} onChange={(event) => setNewAgent({ ...newAgent, password: event.target.value })} className="rounded-lg border border-slate-300 px-3 py-2 text-sm" />
                <input required minLength={2} placeholder="Department" value={newAgent.department} onChange={(event) => setNewAgent({ ...newAgent, department: event.target.value })} className="rounded-lg border border-slate-300 px-3 py-2 text-sm" />
              </div>
              <button className="mt-3 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white">Create agent</button>
            </form>
          </section>
        )}
      </div>
    </AppLayout>
  )
}

function Setting({ label, value }: { label: string; value: string }) {
  return <div className="border-b border-slate-100 pb-4"><dt className="text-sm text-slate-500">{label}</dt><dd className="mt-1 font-medium">{value}</dd></div>
}
