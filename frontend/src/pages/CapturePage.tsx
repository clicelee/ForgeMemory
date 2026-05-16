import React, { useState } from 'react'
import { Upload, FileText, CheckCircle2, AlertCircle } from 'lucide-react'
import VoiceRecorder from '../components/VoiceRecorder'
import { ingestText, ingestFile, ingestVoice } from '../lib/api'
import { clsx } from 'clsx'

const CapturePage = () => {
  const [title, setTitle] = useState('')
  const [content, setContent] = useState('')
  const [category, setCategory] = useState('Maintenance')
  const [file, setFile] = useState<File | null>(null)
  const [isDragging, setIsDragging] = useState(false)
  const [status, setStatus] = useState<'idle' | 'uploading' | 'success' | 'error'>('idle')

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }

  const handleDragLeave = () => {
    setIsDragging(false)
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0])
    }
  }

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
    }
  }
  const [errorMessage, setErrorMessage] = useState('')
  const [mode, setMode] = useState<'text' | 'file' | 'voice'>('text')

  const categories = [
    'Maintenance',
    'Safety',
    'Operations',
    'Quality Control',
    'Logistics',
    'General'
  ]

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!title) return alert('Please enter a title')
    
    setStatus('uploading')
    setErrorMessage('')
    try {
      if (mode === 'text') {
        await ingestText(title, content, category)
      } else if (mode === 'file' && file) {
        await ingestFile(title, file, category)
      }
      setStatus('success')
      setTitle('')
      setContent('')
      setFile(null)
      setTimeout(() => setStatus('idle'), 3000)
    } catch (err: any) {
      console.error(err)
      setErrorMessage(err.response?.data?.detail || 'Unexpected error occurred during ingestion.')
      setStatus('error')
    }
  }

  const handleVoiceComplete = async (blob: Blob) => {
    if (!title) return alert('Please enter a title before recording')
    setStatus('uploading')
    setErrorMessage('')
    try {
      await ingestVoice(title, blob, category)
      setStatus('success')
      setTitle('')
      setTimeout(() => setStatus('idle'), 3000)
    } catch (err: any) {
      console.error(err)
      setErrorMessage(err.response?.data?.detail || 'Unexpected error occurred during voice ingestion.')
      setStatus('error')
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <h2 className="text-3xl font-bold mb-8 text-gray-900">Capture New Knowledge</h2>
      
      <div className="bg-white rounded-2xl shadow-sm border border-gray-200 overflow-hidden">
        <div className="flex border-b">
          <button 
            onClick={() => setMode('text')}
            className={`flex-1 py-4 text-sm font-semibold ${mode === 'text' ? 'bg-primary-50 text-primary-700 border-b-2 border-primary-700' : 'text-gray-500'}`}
          >
            Text Input
          </button>
          <button 
            onClick={() => setMode('file')}
            className={`flex-1 py-4 text-sm font-semibold ${mode === 'file' ? 'bg-primary-50 text-primary-700 border-b-2 border-primary-700' : 'text-gray-500'}`}
          >
            File Upload
          </button>
          <button 
            onClick={() => setMode('voice')}
            className={`flex-1 py-4 text-sm font-semibold ${mode === 'voice' ? 'bg-primary-50 text-primary-700 border-b-2 border-primary-700' : 'text-gray-500'}`}
          >
            Voice Note
          </button>
        </div>

        <div className="p-8">
          <div className="grid grid-cols-2 gap-4 mb-6">
            <div>
              <label className="block text-sm font-bold text-gray-700 mb-2">Title</label>
              <input 
                type="text" 
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g., Database Connection Setup"
                className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all text-gray-900 bg-white"
              />
            </div>
            <div>
              <label className="block text-sm font-bold text-gray-700 mb-2">Category</label>
              <select 
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all text-gray-900 bg-white"
              >
                {categories.map(cat => (
                  <option key={cat} value={cat}>{cat}</option>
                ))}
              </select>
            </div>
          </div>

          {mode === 'text' && (
            <form onSubmit={handleSubmit}>
              <div className="mb-6">
                <label className="block text-sm font-bold text-gray-700 mb-2">Content</label>
                <textarea 
                  rows={8}
                  value={content}
                  onChange={(e) => setContent(e.target.value)}
                  placeholder="Paste your technical notes or SOP content here..."
                  className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all resize-none text-gray-900 bg-white"
                />
              </div>
              <button 
                type="submit"
                disabled={status === 'uploading'}
                className="w-full bg-primary-600 hover:bg-primary-700 text-white font-bold py-3 rounded-lg transition-colors flex items-center justify-center gap-2"
              >
                {status === 'uploading' ? 'Ingesting...' : 'Save Knowledge'}
                <FileText className="w-5 h-5" />
              </button>
            </form>
          )}

          {mode === 'file' && (
            <form onSubmit={handleSubmit}>
              <div 
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                className={clsx(
                  "mb-8 p-12 border-2 border-dashed rounded-2xl flex flex-col items-center justify-center transition-all cursor-pointer",
                  isDragging 
                    ? "border-primary-500 bg-primary-50 scale-[1.02] shadow-lg shadow-primary-100" 
                    : "border-gray-300 bg-gray-50 hover:bg-gray-100 hover:border-gray-400",
                  file && "border-green-400 bg-green-50"
                )}
                onClick={() => document.getElementById('file-upload')?.click()}
              >
                <input 
                  id="file-upload"
                  type="file" 
                  onChange={handleFileChange}
                  className="hidden"
                />
                
                {file ? (
                  <div className="flex flex-col items-center text-center">
                    <div className="w-16 h-16 bg-green-100 text-green-600 rounded-full flex items-center justify-center mb-4">
                      <CheckCircle2 className="w-8 h-8" />
                    </div>
                    <p className="text-sm font-bold text-gray-900">{file.name}</p>
                    <p className="text-xs text-gray-500 mt-1">{(file.size / 1024 / 1024).toFixed(2)} MB • Click or drag to change</p>
                  </div>
                ) : (
                  <div className="flex flex-col items-center text-center">
                    <div className={clsx(
                      "w-16 h-16 rounded-full flex items-center justify-center mb-4 transition-colors",
                      isDragging ? "bg-primary-100 text-primary-600" : "bg-gray-200 text-gray-400"
                    )}>
                      <Upload className="w-8 h-8" />
                    </div>
                    <p className="text-sm font-bold text-gray-700">Click to upload or drag and drop</p>
                    <p className="mt-2 text-xs text-gray-500">PDF, CSV, TXT, DOCX supported</p>
                  </div>
                )}
              </div>
              <button 
                type="submit"
                disabled={status === 'uploading' || !file}
                className="w-full bg-primary-600 hover:bg-primary-700 text-white font-bold py-4 rounded-xl transition-all shadow-md shadow-primary-100 flex items-center justify-center gap-2 disabled:bg-gray-300 disabled:shadow-none"
              >
                {status === 'uploading' ? 'Processing File...' : 'Upload & Ingest'}
                <Upload className="w-5 h-5" />
              </button>
            </form>
          )}

          {mode === 'voice' && (
            <div className="py-8">
              <VoiceRecorder 
                onRecordingComplete={handleVoiceComplete} 
                isUploading={status === 'uploading'} 
              />
            </div>
          )}

          {status === 'success' && (
            <div className="mt-6 flex items-center gap-2 text-green-600 bg-green-50 p-4 rounded-lg">
              <CheckCircle2 className="w-5 h-5" />
              <span className="font-semibold text-sm">Knowledge successfully ingested!</span>
            </div>
          )}

          {status === 'error' && (
            <div className="mt-6 flex flex-col gap-2 text-red-600 bg-red-50 p-4 rounded-lg border border-red-100">
              <div className="flex items-center gap-2">
                <AlertCircle className="w-5 h-5" />
                <span className="font-bold text-sm">Ingestion Failed</span>
              </div>
              <p className="text-xs font-medium ml-7">{errorMessage}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default CapturePage
