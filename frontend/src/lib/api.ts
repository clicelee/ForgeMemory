import axios from 'axios'
import type { IngestResponse, Knowledge, QueryResponse } from './types'

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
})

const buildIngestForm = (title: string, category: string, content?: string) => {
  const formData = new FormData()
  formData.append('title', title)
  formData.append('category', category)
  if (content) {
    formData.append('content', content)
  }
  return formData
}

export const ingestText = async (title: string, content: string, category: string = 'General'): Promise<IngestResponse> => {
  const formData = buildIngestForm(title, category, content)
  const response = await api.post<IngestResponse>('/ingest', formData)
  return response.data
}

export const ingestFile = async (title: string, file: File, category: string = 'General', content?: string): Promise<IngestResponse> => {
  const formData = buildIngestForm(title, category, content)
  formData.append('file', file)
  const response = await api.post<IngestResponse>('/ingest', formData)
  return response.data
}

export const ingestVoice = async (title: string, file: Blob, category: string = 'General', content?: string): Promise<IngestResponse> => {
  const formData = buildIngestForm(title, category, content)
  formData.append('file', file, file instanceof File ? file.name : 'recording.wav')
  const response = await api.post<IngestResponse>('/ingest/voice', formData)
  return response.data
}

export const queryKnowledge = async (question: string): Promise<QueryResponse> => {
  const response = await api.post<QueryResponse>('/query', { question })
  return response.data
}

export const queryMultimodal = async (question: string, audioBlob?: Blob): Promise<QueryResponse> => {
  const formData = new FormData()
  formData.append('question', question)
  if (audioBlob) {
    formData.append('file', audioBlob, audioBlob instanceof File ? audioBlob.name : 'query_audio.wav')
  }
  const response = await api.post<QueryResponse>('/query/multimodal', formData)
  return response.data
}

export const getKnowledgeList = async (): Promise<Knowledge[]> => {
  const response = await api.get<Knowledge[]>('/knowledge')
  // A sleeping server can answer with a web page instead of JSON.
  if (!Array.isArray(response.data)) throw new Error('Server is not ready')
  return response.data
}

export const checkHealth = async (): Promise<void> => {
  const response = await api.get<{ status?: string }>('/health', { timeout: 30000 })
  if (response.data?.status !== 'healthy') throw new Error('Server is not ready')
}

export default api
