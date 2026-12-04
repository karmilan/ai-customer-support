import { Navigate, Route, Routes } from 'react-router-dom'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import TicketsPage from './pages/TicketsPage'
import TicketDetailPage from './pages/TicketDetailPage'
import CreateTicketPage from './pages/CreateTicketPage'
import DashboardPage from './pages/DashboardPage'
import SettingsPage from './pages/SettingsPage'

function App() {
  const authenticated = Boolean(localStorage.getItem('access_token'))
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/dashboard" element={authenticated ? <DashboardPage /> : <Navigate to="/login" />} />
      <Route path="/tickets" element={authenticated ? <TicketsPage /> : <Navigate to="/login" />} />
      <Route path="/tickets/assigned" element={authenticated ? <TicketsPage assigned /> : <Navigate to="/login" />} />
      <Route path="/settings" element={authenticated ? <SettingsPage /> : <Navigate to="/login" />} />
      <Route path="/tickets/new" element={authenticated ? <CreateTicketPage /> : <Navigate to="/login" />} />
      <Route path="/tickets/:ticketId" element={authenticated ? <TicketDetailPage /> : <Navigate to="/login" />} />
      <Route path="*" element={<Navigate to={authenticated ? '/tickets' : '/login'} />} />
    </Routes>
  )
}

export default App
