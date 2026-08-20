import React, { useState } from 'react'
import { Upload, FileText, CheckCircle2, AlertCircle, X } from 'lucide-react'
import VoiceRecorder from '../components/VoiceRecorder'
import { ingestText, ingestFile, ingestVoice } from '../lib/api'
import { clsx } from 'clsx'

const findingFields = [
  'Machine ID',
  'Symptoms and operating conditions',
  'Possible cause',
  'Verification result and evidence',
  'Action taken and outcome',
] as const

const CapturePage = () => {
  const [title, setTitle] = useState('')
  const [content, setContent] = useState('')
  const [findings, setFindings] = useState<Partial<Record<typeof findingFields[number], string>>>({})
  const [category, setCategory] = useState('Maintenance')
  
  // Attachments can be a file or a voice blob. We only allow one attachment at a time for simplicity.
  const [attachedFile, setAttachedFile] = useState<File | null>(null)
  const [attachedVoice, setAttachedVoice] = useState<Blob | null>(null)

  const [isDragging, setIsDragging] = useState(false)
  const [status, setStatus] = useState<'idle' | 'uploading' | 'success' | 'error'>('idle')
  const [errorMessage, setErrorMessage] = useState('')

  const categories = [
    'Maintenance',
    'Safety',
    'Operations',
    'Quality Control',
    'Logistics',
    'General'
  ]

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
      setAttachedFile(e.dataTransfer.files[0])
      setAttachedVoice(null)
    }
  }

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setAttachedFile(e.target.files[0])
      setAttachedVoice(null)
    }
  }

  const handleVoiceComplete = (blob: Blob) => {
    setAttachedVoice(blob)
    setAttachedFile(null)
  }

  const clearAttachment = () => {
    setAttachedFile(null)
    setAttachedVoice(null)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!title) return alert('Please enter a title')
    const findingLines = findingFields.flatMap(label => {
      const value = findings[label]?.trim()
      if (value) return [`${label}: ${value}`]
      if (label === 'Verification result and evidence') return [`${label}: Unconfirmed`]
      return []
    })
    const hasFindings = Object.values(findings).some(value => value?.trim())
    const notes = hasFindings ? [content.trim(), findingLines.join('\n')].filter(Boolean).join('\n\n') : content
    if (!notes.trim() && !attachedFile && !attachedVoice) return alert('Please provide text content or an attachment')
    
    setStatus('uploading')
    setErrorMessage('')
    try {
      if (attachedVoice) {
        await ingestVoice(title, attachedVoice, category, notes)
      } else if (attachedFile) {
        // If the user uploads an audio file (e.g. .wav, .mp3), we send it to ingestVoice for audio processing
        if (attachedFile.type.startsWith('audio/') || attachedFile.name.endsWith('.wav') || attachedFile.name.endsWith('.mp3')) {
          await ingestVoice(title, attachedFile, category, notes)
        } else {
          await ingestFile(title, attachedFile, category, notes)
        }
      } else {
        await ingestText(title, notes, category)
      }
      setStatus('success')
      setTitle('')
      setContent('')
      setFindings({})
      clearAttachment()
      setTimeout(() => setStatus('idle'), 3000)
    } catch (err: any) {
      console.error(err)
      setErrorMessage(err.response?.data?.detail || 'Unexpected error occurred during ingestion.')
      setStatus('error')
    }
  }

  return (
    <div className="max-w-2xl mx-auto pb-12">
      <h2 className="text-3xl font-bold mb-8 text-gray-900">Capture New Knowledge</h2>
      
      <div className="bg-white rounded-2xl shadow-sm border border-gray-200 overflow-hidden">
        <form onSubmit={handleSubmit} className="p-8">
          
          <div className="grid grid-cols-2 gap-4 mb-6">
            <div>
              <label className="block text-sm font-bold text-gray-700 mb-2">Title</label>
              <input 
                type="text" 
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g., Press machine grinding noise"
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

          <div className="mb-6">
            <label className="block text-sm font-bold text-gray-700 mb-2">Instructions / Notes</label>
            <textarea 
              rows={4}
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="If the machine makes this sound, check bolt 3 first..."
              className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all resize-none text-gray-900 bg-white"
            />
          </div>

          <details className="mb-6">
            <summary className="cursor-pointer text-sm font-bold text-gray-700">Field verification (optional)</summary>
            <div className="mt-3 space-y-3">
              {findingFields.map(label => (
                <label key={label} className="block text-sm font-medium text-gray-700">
                  {label}
                  <input
                    type="text"
                    value={findings[label] || ''}
                    placeholder={label === 'Verification result and evidence' ? 'Unconfirmed' : undefined}
                    onChange={e => setFindings({ ...findings, [label]: e.target.value })}
                    className="mt-1 w-full px-4 py-2 rounded-lg border border-gray-300 text-gray-900"
                  />
                </label>
              ))}
            </div>
          </details>

          <div className="mb-8">
            <label className="block text-sm font-bold text-gray-700 mb-2">Attachment (Sound or File)</label>
            
            {(attachedFile || attachedVoice) ? (
              <div className="flex items-center justify-between p-4 border border-green-200 bg-green-50 rounded-lg">
                <div className="flex items-center gap-3">
                  <CheckCircle2 className="w-6 h-6 text-green-600" />
                  <div>
                    <p className="text-sm font-bold text-gray-900">
                      {attachedFile ? attachedFile.name : 'Recorded Audio.wav'}
                    </p>
                    <p className="text-xs text-gray-500">
                      {attachedFile ? `${(attachedFile.size / 1024 / 1024).toFixed(2)} MB` : 'Voice note'}
                    </p>
                  </div>
                </div>
                <button 
                  type="button" 
                  onClick={clearAttachment}
                  className="text-gray-400 hover:text-red-500 transition-colors"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
            ) : (
              <div className="grid grid-cols-2 gap-4">
                <div 
                  onDragOver={handleDragOver}
                  onDragLeave={handleDragLeave}
                  onDrop={handleDrop}
                  className={clsx(
                    "p-6 border-2 border-dashed rounded-xl flex flex-col items-center justify-center transition-all cursor-pointer h-full",
                    isDragging 
                      ? "border-primary-500 bg-primary-50 scale-[1.02] shadow-lg shadow-primary-100" 
                      : "border-gray-300 bg-gray-50 hover:bg-gray-100 hover:border-gray-400"
                  )}
                  onClick={() => document.getElementById('file-upload')?.click()}
                >
                  <input 
                    id="file-upload"
                    type="file" 
                    onChange={handleFileChange}
                    className="hidden"
                  />
                  <div className="w-12 h-12 rounded-full bg-gray-200 text-gray-500 flex items-center justify-center mb-3">
                    <Upload className="w-6 h-6" />
                  </div>
                  <p className="text-sm font-bold text-gray-700 text-center">Upload File / Audio</p>
                </div>

                <div className="border border-gray-200 rounded-xl p-4 bg-gray-50 flex flex-col items-center justify-center">
                  <p className="text-sm font-bold text-gray-700 mb-3">Record Machine Sound</p>
                  <VoiceRecorder 
                    onRecordingComplete={handleVoiceComplete} 
                    isUploading={status === 'uploading'} 
                  />
                </div>
              </div>
            )}
          </div>

          <button 
            type="submit"
            disabled={status === 'uploading'}
            className="w-full bg-primary-600 hover:bg-primary-700 text-white font-bold py-4 rounded-xl transition-all shadow-md shadow-primary-100 flex items-center justify-center gap-2 disabled:bg-gray-300 disabled:shadow-none"
          >
            {status === 'uploading' ? 'Processing...' : 'Save Knowledge'}
            <FileText className="w-5 h-5" />
          </button>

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
        </form>
      </div>
    </div>
  )
}

export default CapturePage
