const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function apiFetch(endpoint: string, options: RequestInit = {}) {
  const token = localStorage.getItem('omnia_token');

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token && { 'Authorization': `Bearer ${token}` }),
      ...options.headers,
    },
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }

  return response.json();
}

export const api = {
  // Auth
  login: (email: string, password: string) => 
    apiFetch('/api/v1/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) }),

  register: (data: any) => 
    apiFetch('/api/v1/auth/register', { method: 'POST', body: JSON.stringify(data) }),

  me: () => apiFetch('/api/v1/auth/me'),

  // Chat
  getConversations: () => apiFetch('/api/v1/chat/conversations'),
  getMessages: (conversationId: string) => apiFetch(`/api/v1/chat/conversations/${conversationId}/messages`),
  sendMessage: (data: any) => apiFetch('/api/v1/chat/messages', { method: 'POST', body: JSON.stringify(data) }),

  // Agents
  getAgents: () => apiFetch('/api/v1/agents'),
  getAgent: (id: string) => apiFetch(`/api/v1/agents/${id}`),
  executeAgent: (id: string, data: any) => apiFetch(`/api/v1/agents/${id}/execute`, { method: 'POST', body: JSON.stringify(data) }),

  // Tasks
  getTasks: () => apiFetch('/api/v1/tasks'),
  createTask: (data: any) => apiFetch('/api/v1/tasks', { method: 'POST', body: JSON.stringify(data) }),
  updateTask: (id: string, data: any) => apiFetch(`/api/v1/tasks/${id}`, { method: 'PUT', body: JSON.stringify(data) }),

  // Email
  getEmails: () => apiFetch('/api/v1/email'),
  sendEmail: (data: any) => apiFetch('/api/v1/email/send', { method: 'POST', body: JSON.stringify(data) }),

  // Calendar
  getEvents: () => apiFetch('/api/v1/calendar/events'),
  createEvent: (data: any) => apiFetch('/api/v1/calendar/events', { method: 'POST', body: JSON.stringify(data) }),

  // CRM
  getContacts: () => apiFetch('/api/v1/crm/contacts'),
  getDeals: () => apiFetch('/api/v1/crm/deals'),

  // Analytics
  getDashboardStats: () => apiFetch('/api/v1/analytics/dashboard'),
  getAgentActivity: () => apiFetch('/api/v1/analytics/agent-activity'),

  // Voice
  startVoiceSession: () => apiFetch('/api/v1/voice/start', { method: 'POST' }),
  sendVoiceData: (sessionId: string, audioData: Blob) => {
    const formData = new FormData();
    formData.append('audio', audioData);
    return apiFetch(`/api/v1/voice/${sessionId}/audio`, { 
      method: 'POST', 
      body: formData,
      headers: {} 
    });
  },

  // Memory
  getMemory: (type?: string) => apiFetch(`/api/v1/memory${type ? `?type=${type}` : ''}`),
  searchMemory: (query: string) => apiFetch(`/api/v1/memory/search?q=${encodeURIComponent(query)}`),

  // Documents
  getDocuments: () => apiFetch('/api/v1/documents'),
  uploadDocument: (formData: FormData) => apiFetch('/api/v1/documents/upload', { method: 'POST', body: formData, headers: {} }),

  // Browser Automation
  getBrowserSessions: () => apiFetch('/api/v1/browser/sessions'),
  startBrowserSession: (data: any) => apiFetch('/api/v1/browser/sessions', { method: 'POST', body: JSON.stringify(data) }),
};
