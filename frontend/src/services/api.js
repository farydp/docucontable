import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
})

// Adjuntar token JWT en cada request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Redirigir a login si el token expiró
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// Auth
export const login = (email, password) =>
  api.post('/auth/login', { email, password })

export const register = (data) =>
  api.post('/auth/register', data)

export const getMe = () =>
  api.get('/auth/me')

// Companies
export const getCompanies = () =>
  api.get('/companies/')

export const createCompany = (data) =>
  api.post('/companies/', data)

export const updateCompany = (id, data) =>
  api.put(`/companies/${id}`, data)

export const deleteCompany = (id) =>
  api.delete(`/companies/${id}`)

export const getCompanyPuc = (companyId) =>
  api.get(`/companies/${companyId}/puc`)

export const seedCompanyPuc = (companyId) =>
  api.post(`/companies/${companyId}/puc/seed`)

// Third Parties
export const getThirdParties = (companyId, params) =>
  api.get(`/companies/${companyId}/thirds/`, { params })

export const createThirdParty = (companyId, data) =>
  api.post(`/companies/${companyId}/thirds/`, data)

export const updateThirdParty = (companyId, id, data) =>
  api.put(`/companies/${companyId}/thirds/${id}`, data)

export const deleteThirdParty = (companyId, id) =>
  api.delete(`/companies/${companyId}/thirds/${id}`)

// Documents
export const uploadDocument = (companyId, file) => {
  const form = new FormData()
  form.append('file', file)
  return api.post(`/companies/${companyId}/documents/upload`, form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export const getDocuments = (companyId, params) =>
  api.get(`/companies/${companyId}/documents/`, { params })

export const getDocument = (companyId, docId) =>
  api.get(`/companies/${companyId}/documents/${docId}`)

export const updateDocument = (companyId, docId, data) =>
  api.put(`/companies/${companyId}/documents/${docId}`, data)

export const deleteDocument = (companyId, docId) =>
  api.delete(`/companies/${companyId}/documents/${docId}`)

// Export
export const exportToSheets = (companyId, docId) =>
  api.post(`/companies/${companyId}/documents/${docId}/export/sheets`)

export default api
