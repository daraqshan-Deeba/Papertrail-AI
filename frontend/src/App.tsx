import { Navigate, Route, Routes } from 'react-router-dom'
import AppShell from './components/AppShell'
import { DashboardPage, DocumentsPage, EligibilityPage, ReadinessPage, SchemeDetailPage, SchemesPage } from './pages/Pages'

export default function App() {
  return <Routes><Route element={<AppShell />}>
    <Route index element={<DashboardPage />} />
    <Route path="/schemes" element={<SchemesPage />} />
    <Route path="/schemes/:id" element={<SchemeDetailPage />} />
    <Route path="/documents" element={<DocumentsPage />} />
    <Route path="/eligibility" element={<EligibilityPage />} />
    <Route path="/readiness" element={<ReadinessPage />} />
    <Route path="/assistant" element={<Navigate to="/documents" replace />} />
    <Route path="*" element={<Navigate to="/" replace />} />
  </Route></Routes>
}
