import React, { useState, useRef, useEffect } from 'react'
import { Send, User, Bot, Loader2, Plus, Mic, Paperclip, X } from 'lucide-react'
import { queryKnowledge, queryMultimodal } from '../lib/api'
import VoiceRecorder from '../components/VoiceRecorder'
import { clsx } from 'clsx'
import ReactMarkdown from 'react-markdown'

interface Message {
  role: 'user' | 'assistant'
  text: string
  context?: string[]
}

const AssistantPage = () => {
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', text: 'ForgeMemory retrieves similar maintenance experiences to support engineering decisions. Acoustic similarity does not confirm a fault. Always follow approved maintenance and safety procedures.' }
  ])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [showOptions, setShowOptions] = useState(false)
  const [showRecorder, setShowRecorder] = useState(false)
  const [pendingAudio, setPendingAudio] = useState<{ blob: Blob, name: string } | null>(null)
  const scrollRef = useRef<HTMLDivElement>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [messages])

  const handleSend = async (textOverride?: string) => {
    const textToSend = (textOverride || input).trim()
    if (!textToSend.trim() && !pendingAudio) return
    if (isLoading) return

    const displayQuestion = textToSend || (pendingAudio ? `[Audio Query: ${pendingAudio.name}]` : '')
    const userMessage: Message = { role: 'user', text: displayQuestion }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setIsLoading(true)

    try {
      let response
      if (pendingAudio) {
        // Use multimodal query if audio is attached
        response = await queryMultimodal(textToSend, pendingAudio.blob)
      } else {
        // Use standard text query
        response = await queryKnowledge(textToSend)
      }

      const assistantMessage: Message = { 
        role: 'assistant', 
        text: response.answer,
        context: response.context
      }
      setMessages(prev => [...prev, assistantMessage])
      setPendingAudio(null) // Clear attachment after success
    } catch (err: any) {
      console.error(err)
      const errorMsg = err.response?.data?.detail || 'Sorry, I encountered an error while processing your request.'
      setMessages(prev => [...prev, { role: 'assistant', text: `Error: ${errorMsg}` }])
    } finally {
      setIsLoading(false)
    }
  }

  const handleVoiceComplete = async (blob: Blob) => {
    setPendingAudio({ blob, name: 'Voice Recording.wav' })
    setShowRecorder(false)
  }

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setPendingAudio({ blob: file, name: file.name })
    setShowOptions(false)
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  const removeAttachment = () => {
    setPendingAudio(null)
  }

  return (
    <div className="max-w-4xl mx-auto flex flex-col h-[calc(100vh-12rem)]">
      <h2 className="text-3xl font-bold mb-6 text-gray-900">AI Maintenance Assistant</h2>
      
      <div 
        ref={scrollRef}
        className="flex-1 overflow-y-auto bg-white rounded-2xl border border-gray-200 shadow-sm p-6 mb-4 space-y-6"
      >
        {messages.map((msg, i) => (
          <div key={i} className={`flex gap-4 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
            <div className={`w-9 h-9 rounded-full flex items-center justify-center shrink-0 shadow-sm ${msg.role === 'user' ? 'bg-primary-600' : 'bg-gray-100 border border-gray-200'}`}>
              {msg.role === 'user' ? <User className="w-5 h-5 text-white" /> : <Bot className="w-5 h-5 text-primary-600" />}
            </div>
            <div className={`flex flex-col max-w-[80%] ${msg.role === 'user' ? 'items-end' : ''}`}>
              <div className={clsx(
                "px-4 py-3 rounded-2xl text-sm leading-relaxed shadow-sm transition-all prose prose-sm max-w-none",
                msg.role === 'user' 
                  ? 'bg-primary-600 text-white rounded-tr-none prose-headings:text-white prose-p:text-white prose-strong:text-white prose-li:text-white' 
                  : 'bg-gray-50 text-gray-800 border border-gray-100 rounded-tl-none'
              )}>
                <ReactMarkdown>{msg.text}</ReactMarkdown>
              </div>
              {msg.context && msg.context.length > 0 && (
                <details className="mt-2 text-xs text-gray-600">
                  <summary className="cursor-pointer">Retrieved excerpts ({msg.context.length})</summary>
                  <ul className="mt-2 space-y-2">
                    {msg.context.map((excerpt, index) => (
                      <li key={index} className="whitespace-pre-wrap break-words">{excerpt}</li>
                    ))}
                  </ul>
                </details>
              )}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="flex gap-4">
            <div className="w-9 h-9 rounded-full bg-gray-50 border border-gray-200 flex items-center justify-center">
              <Bot className="w-5 h-5 text-primary-600" />
            </div>
            <div className="bg-gray-50 border border-gray-100 px-4 py-3 rounded-2xl rounded-tl-none flex items-center gap-2">
              <Loader2 className="w-4 h-4 animate-spin text-primary-600" />
              <span className="text-xs text-gray-500 font-medium">Processing...</span>
            </div>
          </div>
        )}
      </div>

      {showRecorder && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-[100] flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl p-8 max-w-sm w-full relative shadow-2xl">
            <button onClick={() => setShowRecorder(false)} className="absolute top-4 right-4 p-2 hover:bg-gray-100 rounded-full">
              <X className="w-5 h-5 text-gray-500" />
            </button>
            <h3 className="text-xl font-bold mb-6 text-center text-gray-900">Record Voice Message</h3>
            <VoiceRecorder onRecordingComplete={handleVoiceComplete} isUploading={isLoading} />
          </div>
        </div>
      )}

      {pendingAudio && (
        <div className="mb-2 flex items-center gap-2 bg-primary-50 border border-primary-100 px-3 py-2 rounded-xl animate-in fade-in slide-in-from-bottom-1">
          <div className="w-8 h-8 rounded-lg bg-primary-100 text-primary-600 flex items-center justify-center">
            <Mic className="w-4 h-4" />
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-xs font-bold text-primary-700 truncate">{pendingAudio.name}</p>
            <p className="text-[10px] text-primary-500 font-medium">Ready to query with this sound</p>
          </div>
          <button 
            onClick={removeAttachment}
            className="p-1.5 hover:bg-primary-200 text-primary-600 rounded-lg transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      <div className="relative group">
        <form 
          onSubmit={(e) => { e.preventDefault(); handleSend(); }} 
          className="relative flex items-center gap-2 bg-white rounded-2xl border border-gray-300 focus-within:border-primary-500 focus-within:ring-4 focus-within:ring-primary-100 transition-all shadow-sm p-1.5"
        >
          <div className="relative">
            <button 
              type="button"
              onClick={() => setShowOptions(!showOptions)}
              className={clsx(
                "w-10 h-10 rounded-xl flex items-center justify-center transition-all",
                showOptions ? "bg-gray-200 text-gray-700 rotate-45" : "bg-gray-100 text-gray-500 hover:bg-gray-200"
              )}
            >
              <Plus className="w-5 h-5" />
            </button>

            {showOptions && (
              <div className="absolute bottom-full left-0 mb-4 bg-white rounded-2xl shadow-xl border border-gray-200 p-2 min-w-[160px] animate-in fade-in slide-in-from-bottom-2">
                <button 
                  type="button"
                  onClick={() => { setShowRecorder(true); setShowOptions(false); }}
                  className="w-full flex items-center gap-3 px-3 py-2.5 hover:bg-primary-50 hover:text-primary-700 rounded-xl transition-colors text-sm font-semibold text-gray-600"
                >
                  <div className="w-8 h-8 rounded-lg bg-red-100 text-red-600 flex items-center justify-center">
                    <Mic className="w-4 h-4" />
                  </div>
                  Record Audio
                </button>
                <button 
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  className="w-full flex items-center gap-3 px-3 py-2.5 hover:bg-primary-50 hover:text-primary-700 rounded-xl transition-colors text-sm font-semibold text-gray-600"
                >
                  <div className="w-8 h-8 rounded-lg bg-blue-100 text-blue-600 flex items-center justify-center">
                    <Paperclip className="w-4 h-4" />
                  </div>
                  Upload File
                </button>
                <input 
                  type="file" 
                  ref={fileInputRef} 
                  onChange={handleFileUpload} 
                  accept="audio/*" 
                  className="hidden" 
                />
              </div>
            )}
          </div>

          <input 
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Describe the issue. Include Machine ID: SP-200, for example."
            className="flex-1 bg-white py-3 px-2 text-gray-900 placeholder:text-gray-400 outline-none text-sm font-medium"
          />
          
          <button 
            type="submit"
            disabled={(!input.trim() && !pendingAudio) || isLoading}
            className="w-10 h-10 bg-primary-600 hover:bg-primary-700 disabled:bg-gray-300 text-white rounded-xl flex items-center justify-center transition-all shadow-sm active:scale-95"
          >
            <Send className="w-5 h-5" />
          </button>
        </form>
      </div>
    </div>
  )
}

export default AssistantPage
