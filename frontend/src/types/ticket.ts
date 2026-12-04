export type Ticket = {
  id: number
  ticket_number: string
  customer_id: number
  assigned_agent_id: number | null
  subject: string
  description: string
  category: string
  priority: 'Low' | 'Medium' | 'High' | 'Critical'
  status: 'Open' | 'In Progress' | 'Pending Customer' | 'Resolved' | 'Closed'
  created_at: string
  updated_at: string
  resolved_at: string | null
}

export type TicketMessage = {
  id: number
  sender_type: string
  message_body: string
  created_at: string
}
