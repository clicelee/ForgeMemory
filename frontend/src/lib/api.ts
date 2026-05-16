import axios from 'axios'

const API_BASE_URL = '/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
})

export const ingestText = async (title: string, content: string) => {
  const formData = new FormData()
  formData.append('title', title)
  formData.append('content', content)
  const response = await api.post('/ingest', formData)
  return response.data
}

export const ingestFile = async (title: string, file: File) => {
  const formData = new FormData()
  formData.append('title', title)
  formData.append('file', file)
  const response = await api.post('/ingest', formData)
  return response.data
}

export const ingestVoice = async (title: string, file: Blob) => {
  const formData = new FormData()
  formData.append('title', title)
  formData.append('file', file, 'recording.wav')
  const response = await api.post('/ingest/voice', formData)
  return response.data
}

export const queryKnowledge = async (question: string) => {
  const response = await api.post('/query', { question })
  return response.data
}

export const queryMultimodal = async (question: string, audioBlob?: Blob) => {
  const formData = new FormData()
  formData.append('question', question)
  if (audioBlob) {
    formData.append('file', audioBlob, 'query_audio.wav')
  }
  const response = await api.post('/query/multimodal', formData)
  return response.data
}

export const getKnowledgeList = async () => {
  const response = await api.get('/knowledge')
  return response.data
}

export default api
