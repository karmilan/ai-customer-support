import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api } from '../services/api'

export default function LoginPage() {
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')

  const submit = async (event: React.FormEvent) => {
    event.preventDefault()
    setError('')
    try {
      const { data } = await api.post('/api/v1/auth/login', { email, password })
      localStorage.setItem('access_token', data.access_token)
      navigate('/tickets')
    } catch {
      setError('Email or password is incorrect.')
    }
  }

  return (
    <main className="grid min-h-screen place-items-center bg-slate-50 px-6">
      <form onSubmit={submit} className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-semibold">Welcome back</h1>
        <p className="mt-1 text-sm text-slate-500">Sign in to the support desk</p>
        {error && <p className="mt-4 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}
        <label className="mt-6 block text-sm font-medium">Email
          <input required type="email" value={email} onChange={(event) => setEmail(event.target.value)} className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-2" />
        </label>
        <label className="mt-4 block text-sm font-medium">Password
          <input required type="password" value={password} onChange={(event) => setPassword(event.target.value)} className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-2" />
        </label>
        <button className="mt-6 w-full rounded-lg bg-indigo-600 px-4 py-2.5 font-medium text-white">Sign in</button>
        <p className="mt-5 text-center text-sm text-slate-500">No account? <Link to="/register" className="text-indigo-600">Register</Link></p>
      </form>
    </main>
  )
}
