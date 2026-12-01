export type Scheme = {
  id: string; name: string; description: string; department: string; level: string; category: string;
  location: string; beneficiaries: string[]; eligibility: { field: string; label: string; operator: string; value: unknown; explanation: string }[];
  required_documents: string[]; application_steps: string[]; official_url: string | null; sources: { title: string; url: string }[];
  verification_status: string; last_verified: string | null;
}
export type DocumentRecord = { id: number; file_name: string; content_type: string; size_bytes: number; category: string; extracted_text: string; processing_status: string; created_at: string }
export type Checklist = { id: number; scheme_id: string; scheme_name: string; score: number; score_explanation: string; items: { id: string; label: string; kind: string; done: boolean; available: boolean }[] }
export type AssistantStatus = { openai_configured: boolean }
export type DocumentSummary = { text: string; ai_used: boolean; notice: string }

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, init)
  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try { const body = await response.json(); message = body.detail || message } catch { /* retain status message */ }
    throw new Error(message)
  }
  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}
const json = (data: unknown): RequestInit => ({ method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
export const api = {
  schemes: (search = '', category = '', location = '') => {
    const params = new URLSearchParams()
    if (search) params.set('search', search)
    if (category) params.set('category', category)
    if (location) params.set('location', location)
    return request<Scheme[]>(`/api/v1/schemes${params.size ? `?${params.toString()}` : ''}`)
  },
  scheme: (id: string) => request<Scheme>(`/api/v1/schemes/${encodeURIComponent(id)}`),
  documents: () => request<DocumentRecord[]>('/api/v1/documents'),
  upload: (file: File) => { const form = new FormData(); form.append('file', file); return request<DocumentRecord>('/api/v1/documents/upload', { method: 'POST', body: form }) },
  removeDocument: (id: number) => request<void>(`/api/v1/documents/${id}`, { method: 'DELETE' }),
  setCategory: (id: number, category: string) => request<DocumentRecord>(`/api/v1/documents/${id}`, { method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ category }) }),
  documentSummary: (id: number) => request<{ summary: DocumentSummary | null; openai_configured: boolean }>(`/api/v1/documents/${id}/summary`),
  explainDocument: (id: number, consent: boolean) => request<{ summary: DocumentSummary; openai_configured: boolean }>(`/api/v1/documents/${id}/explain`, json({ consent })),
  askDocument: (id: number, question: string, consent: boolean) => request<{ answer: string; notice: string }>(`/api/v1/documents/${id}/ask`, json({ question, consent })),
  assess: (scheme_id: string, answers: Record<string, unknown>, document_ids: number[]) => request<any>('/api/v1/eligibility/assess', json({ scheme_id, answers, document_ids })),
  generateChecklist: (scheme_id: string, answers: Record<string, unknown>, document_ids: number[]) => request<Checklist>('/api/v1/checklist/generate', json({ scheme_id, answers, document_ids })),
  checklist: (id: number) => request<Checklist>(`/api/v1/checklist/${id}`),
  toggleItem: (checklistId: number, itemId: string, completed: boolean) => request<Checklist>(`/api/v1/checklist/${checklistId}/items/${encodeURIComponent(itemId)}`, { method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ completed }) }),
  assistantStatus: () => request<AssistantStatus>('/api/v1/assistant/status'),
  ask: (question: string, use_openai = false) => request<any>('/api/v1/assistant/ask', json({ question, use_openai })),
  explainGuideline: (text: string, consent: boolean) => request<any>('/api/v1/assistant/explain-guideline', json({ text, consent })),
  personalizedGuidance: (checklist_id: number, consent: boolean) => request<any>('/api/v1/assistant/personalized-guidance', json({ checklist_id, consent })),
}

export const STORAGE = { scheme: 'papertrail.selectedScheme', answers: 'papertrail.answers', checklist: 'papertrail.checklist' }
