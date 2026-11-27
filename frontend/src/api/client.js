const API_BASE = import.meta.env.VITE_API_BASE_URL || '';
const TOKEN_KEY = 'pulsewatch_token';

export function getStoredToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token) {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

export async function apiRequest(path, options = {}) {
  const token = getStoredToken();
  const headers = {
    ...(options.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }),
    ...(options.headers || {}),
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers,
    });
  } catch (err) {
    const error = new Error('Network error: Unable to reach PulseWatch server. Check your internet connection.');
    error.isNetworkError = true;
    throw error;
  }

  if (response.status === 401) {
    setStoredToken(null);
  }

  const text = await response.text();
  let data = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { detail: text };
    }
  }

  if (!response.ok) {
    const message = data?.detail || `Request failed (${response.status})`;
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }

  return data;
}

export const api = {
  // Auth
  register: (body) => apiRequest('/api/auth/register', { method: 'POST', body: JSON.stringify(body) }),
  login: (body) => apiRequest('/api/auth/login', { method: 'POST', body: JSON.stringify(body) }),
  logout: () => apiRequest('/api/auth/logout', { method: 'POST' }),

  // Patient
  getProfile: () => apiRequest('/api/patient/profile'),
  updateProfile: (body) => apiRequest('/api/patient/profile', { method: 'PUT', body: JSON.stringify(body) }),

  // Health
  getLatestHealth: () => apiRequest('/api/health/latest'),
  getHealthHistory: (params = {}) => {
    const q = new URLSearchParams();
    if (params.metric_type) q.set('metric_type', params.metric_type);
    if (params.days) q.set('days', String(params.days));
    if (params.include_simulated) q.set('include_simulated', 'true');
    return apiRequest(`/api/health/history?${q.toString()}`);
  },
  ingestHealth: (body) => apiRequest('/api/health/ingest', { method: 'POST', body: JSON.stringify(body) }),
  importCsv: (metricType, file) => {
    const fd = new FormData();
    fd.append('metric_type', metricType);
    fd.append('file', file);
    return apiRequest('/api/health/import-csv', { method: 'POST', body: fd });
  },

  // Device
  getDeviceStatus: () => apiRequest('/api/device/status'),
  recordDeviceSync: (body) => apiRequest('/api/device/sync', { method: 'POST', body: JSON.stringify(body) }),

  // Baseline & Alerts
  getBaseline: () => apiRequest('/api/baseline'),
  recalculateBaseline: () => apiRequest('/api/baseline/recalculate', { method: 'POST' }),
  getAlerts: () => apiRequest('/api/alerts'),
  evaluatePatterns: () => apiRequest('/api/alerts/evaluate', { method: 'POST' }),
  resolveAlert: (id) => apiRequest(`/api/alerts/${id}/resolve`, { method: 'POST' }),

  // Calendar
  getCalendar: () => apiRequest('/api/calendar'),
  createCalendarEvent: (body) => apiRequest('/api/calendar', { method: 'POST', body: JSON.stringify(body) }),
  updateCalendarEvent: (id, body) => apiRequest(`/api/calendar/${id}`, { method: 'PUT', body: JSON.stringify(body) }),
  deleteCalendarEvent: (id) => apiRequest(`/api/calendar/${id}`, { method: 'DELETE' }),

  // Emergency & SOS
  getEmergencyContacts: () => apiRequest('/api/emergency-contacts'),
  addEmergencyContact: (body) => apiRequest('/api/emergency-contacts', { method: 'POST', body: JSON.stringify(body) }),
  deleteEmergencyContact: (id) => apiRequest(`/api/emergency-contacts/${id}`, { method: 'DELETE' }),
  triggerSos: (body) => apiRequest('/api/emergency/sos', { method: 'POST', body: JSON.stringify(body) }),
  getSosHistory: () => apiRequest('/api/emergency/sos-history'),

  // Conditions (Asthma & Heart)
  getHealthProfile: () => apiRequest('/api/conditions/profile'),
  updateHealthProfile: (body) => apiRequest('/api/conditions/profile', { method: 'PUT', body: JSON.stringify(body) }),
  getSymptoms: () => apiRequest('/api/conditions/symptoms'),
  logSymptom: (body) => apiRequest('/api/conditions/symptoms', { method: 'POST', body: JSON.stringify(body) }),
  getInhalerLogs: () => apiRequest('/api/conditions/inhaler'),
  logInhaler: (body) => apiRequest('/api/conditions/inhaler', { method: 'POST', body: JSON.stringify(body) }),

  // Integrations
  getTelegramConfig: () => apiRequest('/api/integrations/telegram'),
  updateTelegramConfig: (body) => apiRequest('/api/integrations/telegram', { method: 'PUT', body: JSON.stringify(body) }),
  testTelegram: () => apiRequest('/api/integrations/telegram/test', { method: 'POST' }),
  getWeather: (params = {}) => {
    const q = new URLSearchParams();
    if (params.lat != null) q.set('lat', String(params.lat));
    if (params.lon != null) q.set('lon', String(params.lon));
    if (params.city) q.set('city', params.city);
    const qs = q.toString();
    return apiRequest(`/api/integrations/weather${qs ? `?${qs}` : ''}`);
  },
  getSimulations: () => apiRequest('/api/integrations/simulation'),
  postSimulation: (body) => apiRequest('/api/integrations/simulation', { method: 'POST', body: JSON.stringify(body) }),
};
