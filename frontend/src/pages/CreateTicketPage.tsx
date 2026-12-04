import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import AppLayout from '../components/layout/AppLayout'
import { api } from '../services/api'

export default function CreateTicketPage() {
  const navigate = useNavigate()
  const [subject, setSubject] = useState('')
  const [description, setDescription] = useState('')
  const [error, setError] = useState('')

  const submit = async (event: React.FormEvent) => {
    event.preventDefault()
    setError('')
    try {
      const { data } = await api.post('/api/v1/tickets', { subject, description })
      navigate(`/tickets/${data.id}`)
    } catch {
      setError('The ticket could not be created.')
    }
  }

  return (
    <AppLayout>
      <div className="mx-auto max-w-2xl rounded-xl border border-slate-200 bg-white p-6">
        <h1 className="text-2xl font-semibold">Create ticket</h1>
        {error && <p className="mt-4 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}
        <form onSubmit={submit} className="mt-6">
          <label className="block text-sm font-medium">Subject
            <input required minLength={3} value={subject} onChange={(event) => setSubject(event.target.value)} className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-2" />
          </label>
          <label className="mt-4 block text-sm font-medium">Description
            <textarea required minLength={10} rows={8} value={description} onChange={(event) => setDescription(event.target.value)} className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-2" />
          </label>
          <button className="mt-5 rounded-lg bg-indigo-600 px-5 py-2.5 font-medium text-white">Submit ticket</button>
        </form>
      </div>
    </AppLayout>
  )
}
