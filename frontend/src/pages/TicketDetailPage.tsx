import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import AppLayout from '../components/layout/AppLayout'
import { api } from '../services/api'
import type { Ticket, TicketMessage } from '../types/ticket'

type AIAnalysis = {
  id: number
  category: string
  subcategory: string
  sentiment: string
  urgency: string
  priority: string
  recommended_department: string
  summary: string
  confidence: number
  model_name: string
}

type AIResponse = {
  id: number
  generated_response: string
  edited_response: string | null
  status: string
}

export default function TicketDetailPage() {
  const { ticketId } = useParams()
  const [ticket, setTicket] = useState<Ticket | null>(null)
  const [messages, setMessages] = useState<TicketMessage[]>([])
  const [body, setBody] = useState('')
  const [analysis, setAnalysis] = useState<AIAnalysis | null>(null)
  const [aiResponse, setAIResponse] = useState<AIResponse | null>(null)
  const [aiError, setAIError] = useState('')
  const [aiLoading, setAILoading] = useState(false)
  const [userRole, setUserRole] = useState('')
  const [resolutionMessage, setResolutionMessage] = useState('')

  const load = async () => {
    const [ticketResult, messageResult] = await Promise.all([
      api.get(`/api/v1/tickets/${ticketId}`),
      api.get(`/api/v1/tickets/${ticketId}/messages`),
    ])
    setTicket(ticketResult.data)
    setMessages(messageResult.data)
    try {
      const analysisResult = await api.get(`/api/v1/tickets/${ticketId}/analysis`)
      setAnalysis(analysisResult.data)
    } catch {
      setAnalysis(null)
    }
    try {
      const responseResult = await api.get(`/api/v1/tickets/${ticketId}/ai-response`)
      setAIResponse(responseResult.data)
    } catch {
      setAIResponse(null)
    }
  }

  useEffect(() => { load() }, [ticketId])

  useEffect(() => {
    api.get('/api/v1/auth/me').then(({ data }) => setUserRole(data.role))
  }, [])

  const send = async (event: React.FormEvent) => {
    event.preventDefault()
    await api.post(`/api/v1/tickets/${ticketId}/messages`, { message_body: body })
    setBody('')
    await load()
  }

  const analyze = async () => {
    setAILoading(true)
    setAIError('')
    try {
      const { data } = await api.post(`/api/v1/tickets/${ticketId}/analyze`)
      setAnalysis(data)
    } catch (error: unknown) {
      setAIError('AI analysis could not be generated. Check the Groq configuration.')
    } finally {
      setAILoading(false)
    }
  }

  const generateResponse = async () => {
    setAILoading(true)
    setAIError('')
    try {
      const { data } = await api.post(`/api/v1/tickets/${ticketId}/generate-response`)
      setAIResponse(data)
    } catch (error: unknown) {
      setAIError('A suggested response could not be generated.')
    } finally {
      setAILoading(false)
    }
  }

  const saveEditedResponse = async () => {
    if (!aiResponse) return
    const edited = aiResponse.edited_response ?? aiResponse.generated_response
    setAILoading(true)
    try {
      const { data } = await api.patch(`/api/v1/ai-responses/${aiResponse.id}`, { edited_response: edited })
      setAIResponse(data)
    } finally {
      setAILoading(false)
    }
  }

  const approveResponse = async () => {
    if (!aiResponse) return
    setAILoading(true)
    setAIError('')
    try {
      await api.patch(`/api/v1/ai-responses/${aiResponse.id}`, {
        edited_response: aiResponse.edited_response ?? aiResponse.generated_response,
      })
      const { data } = await api.post(`/api/v1/ai-responses/${aiResponse.id}/approve`)
      setAIResponse(data)
      await load()
    } catch {
      setAIError('The response could not be approved.')
    } finally {
      setAILoading(false)
    }
  }

  const rejectResponse = async () => {
    if (!aiResponse) return
    const rejectionReason = window.prompt('Reason for rejecting this response:')
    if (!rejectionReason) return
    setAILoading(true)
    setAIError('')
    try {
      const { data } = await api.post(`/api/v1/ai-responses/${aiResponse.id}/reject`, { rejection_reason: rejectionReason })
      setAIResponse(data)
    } catch {
      setAIError('The response could not be rejected.')
    } finally {
      setAILoading(false)
    }
  }

  const requestCustomerConfirmation = async () => {
    setResolutionMessage('')
    try {
      const { data } = await api.patch(`/api/v1/tickets/${ticketId}`, { status: 'Pending Customer' })
      setTicket(data)
      setResolutionMessage('Marked as resolved. Waiting for the customer to confirm.')
    } catch {
      setResolutionMessage('Could not request customer confirmation.')
    }
  }

  const submitCustomerConfirmation = async (confirmed: boolean) => {
    const message = confirmed
      ? window.prompt('Optional message to the support agent:') ?? ''
      : window.prompt('Please explain what still needs help:')
    if (message === null) return
    setResolutionMessage('')
    try {
      const { data } = await api.post(`/api/v1/tickets/${ticketId}/resolution-confirmation`, {
        confirmed,
        message: message || undefined,
      })
      setTicket(data)
      setResolutionMessage(confirmed ? 'Thanks for confirming. This ticket is now closed.' : 'Thanks for letting us know. The ticket is back in progress.')
      await load()
    } catch {
      setResolutionMessage('Your confirmation could not be saved.')
    }
  }

  if (!ticket) return <AppLayout><p>Loading ticket...</p></AppLayout>

  return (
    <AppLayout>
      <div className="grid gap-6 lg:grid-cols-[1fr_280px]">
        <section className="rounded-xl border border-slate-200 bg-white p-6">
          <p className="text-sm text-indigo-600">{ticket.ticket_number}</p>
          <h1 className="mt-1 text-2xl font-semibold">{ticket.subject}</h1>
          <p className="mt-4 whitespace-pre-wrap text-slate-700">{ticket.description}</p>
          {resolutionMessage && <p className="mt-5 rounded-lg bg-indigo-50 px-4 py-3 text-sm text-indigo-800">{resolutionMessage}</p>}
          {userRole !== 'Customer' && ticket.status !== 'Closed' && ticket.status !== 'Pending Customer' && (
            <button type="button" onClick={requestCustomerConfirmation} className="mt-5 rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white">
              Mark resolved & request confirmation
            </button>
          )}
          {userRole === 'Customer' && ticket.status === 'Pending Customer' && (
            <section className="mt-5 rounded-xl border border-amber-200 bg-amber-50 p-4">
              <h2 className="font-semibold">Is your issue resolved?</h2>
              <p className="mt-1 text-sm text-slate-600">Your agent believes this issue is fixed. Confirm, or tell us what still needs help.</p>
              <div className="mt-4 flex flex-wrap gap-2">
                <button type="button" onClick={() => submitCustomerConfirmation(true)} className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white">Yes, it’s resolved</button>
                <button type="button" onClick={() => submitCustomerConfirmation(false)} className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium">No, I still need help</button>
              </div>
            </section>
          )}
          <div className="mt-8 border-t border-slate-200 pt-6">
            <h2 className="font-semibold">Conversation</h2>
            <div className="mt-4 space-y-3">
              {messages.map((message) => (
                <article key={message.id} className="rounded-lg border border-slate-200 p-4">
                  <p className="text-xs font-medium text-slate-500">{message.sender_type} · {new Date(message.created_at).toLocaleString()}</p>
                  <p className="mt-2 text-sm">{message.message_body}</p>
                </article>
              ))}
            </div>
            <form onSubmit={send} className="mt-5">
              <textarea required value={body} onChange={(event) => setBody(event.target.value)} rows={4} placeholder="Write a reply..." className="w-full rounded-lg border border-slate-300 px-3 py-2" />
              <button className="mt-3 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white">Send message</button>
            </form>
          </div>
        </section>
        <aside className="rounded-xl border border-slate-200 bg-white p-5">
          <h2 className="font-semibold">Ticket details</h2>
          <dl className="mt-4 space-y-4 text-sm"><Detail label="Status" value={ticket.status} /><Detail label="Priority" value={ticket.priority} /><Detail label="Category" value={ticket.category} /><Detail label="Assigned agent" value={ticket.assigned_agent_id ? String(ticket.assigned_agent_id) : 'Unassigned'} /></dl>
          <div className="mt-6 border-t border-slate-200 pt-5">
            <h2 className="font-semibold">AI analysis</h2>
            {aiError && <p className="mt-3 rounded-lg bg-red-50 px-3 py-2 text-xs text-red-700">{aiError}</p>}
            {analysis ? (
              <dl className="mt-4 space-y-3 text-sm">
                <Detail label="Category" value={`${analysis.category} - ${analysis.subcategory}`} />
                <Detail label="Sentiment" value={analysis.sentiment} />
                <Detail label="Priority" value={analysis.priority} />
                <Detail label="Urgency" value={analysis.urgency} />
                <Detail label="Department" value={analysis.recommended_department} />
                <Detail label="Summary" value={analysis.summary} />
                <Detail label="Confidence" value={`${Math.round(analysis.confidence * 100)}%`} />
              </dl>
            ) : (
              <p className="mt-3 text-sm text-slate-500">No analysis generated yet.</p>
            )}
            <button type="button" onClick={analyze} disabled={aiLoading} className="mt-5 w-full rounded-lg border border-indigo-200 px-3 py-2 text-sm font-medium text-indigo-700 disabled:opacity-50">
              {analysis ? 'Refresh analysis' : 'Analyse with AI'}
            </button>
          </div>
          {analysis && (
            <div className="mt-6 border-t border-slate-200 pt-5">
              <h2 className="font-semibold">Suggested response</h2>
              {aiResponse ? (
                aiResponse.status === 'Pending' ? (
                  <>
                    <textarea
                      value={aiResponse.edited_response ?? aiResponse.generated_response}
                      onChange={(event) => setAIResponse({ ...aiResponse, edited_response: event.target.value })}
                      rows={8}
                      className="mt-3 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                    />
                    <div className="mt-3 grid grid-cols-2 gap-2">
                      <button type="button" onClick={approveResponse} disabled={aiLoading} className="rounded-lg bg-emerald-600 px-3 py-2 text-sm font-medium text-white disabled:opacity-50">Approve & send</button>
                      <button type="button" onClick={rejectResponse} disabled={aiLoading} className="rounded-lg border border-red-200 px-3 py-2 text-sm font-medium text-red-700 disabled:opacity-50">Reject</button>
                    </div>
                    <button type="button" onClick={saveEditedResponse} disabled={aiLoading} className="mt-2 w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-medium text-slate-600">Save edit</button>
                  </>
                ) : (
                  <>
                    <p className="mt-3 whitespace-pre-wrap rounded-lg bg-slate-50 p-3 text-sm">{aiResponse.edited_response ?? aiResponse.generated_response}</p>
                    <p className={`mt-2 text-xs ${aiResponse.status === 'Approved' ? 'text-emerald-700' : 'text-red-700'}`}>{aiResponse.status}</p>
                  </>
                )
              ) : <p className="mt-3 text-sm text-slate-500">No suggested response generated yet.</p>}
              <button type="button" onClick={generateResponse} disabled={aiLoading} className="mt-4 w-full rounded-lg bg-indigo-600 px-3 py-2 text-sm font-medium text-white disabled:opacity-50">
                Generate response
              </button>
            </div>
          )}
        </aside>
      </div>
    </AppLayout>
  )
}

function Detail({ label, value }: { label: string; value: string }) {
  return <div><dt className="text-slate-500">{label}</dt><dd className="mt-1 font-medium">{value}</dd></div>
}
