export interface Knowledge {
  id: number
  title: string
  content: string
  category: string
  source_type: string
  source_name: string
  created_at: string
}

export interface QueryResponse {
  answer: string
  context: string[]
}

export interface IngestResponse {
  id: number
  title: string
  status: string
}
