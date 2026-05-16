import React, { useState, useRef, useEffect } from 'react'
import { Send, User, Bot, Loader2, Plus, Mic, Paperclip, X } from 'lucide-react'
import { queryKnowledge, ingestVoice } from '../lib/api'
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
    { role: 'assistant', text: 'Hello! I am your technical assistant. Ask me anything about your stored knowledge.' }
  ])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [showOptions, setShowOptions] = useState(false)
  const [showRecorder, setShowRecorder] = useState(false)
  const scrollRef = useRef<HTMLDivElement>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [messages])

  const handleSend = async (textOverride?: string) => {
    const textToSend = textOverride || input
    if (!textToSend.trim() || isLoading) return

    const userMessage: Message = { role: 'user', text: textToSend }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setIsLoading(true)

    try {
      const response = await queryKnowledge(textToSend)
      const assistantMessage: Message = { 
        role: 'assistant', 
        text: response.answer,
        context: response.context
      }
      setMessages(prev => [...prev, assistantMessage])
    } catch (err: any) {
      console.error(err)
      const errorMsg = err.response?.data?.detail || 'Sorry, I encountered an error while processing your request.'
      setMessages(prev => [...prev, { role: 'assistant', text: `Error: ${errorMsg}` }])
    } finally {
      setIsLoading(false)
    }
  }

  const handleVoiceComplete = async (blob: Blob) => {
    setIsLoading(true)
    setShowRecorder(false)
    try {
      await ingestVoice("Voice Query", blob)
      setMessages(prev => [...prev, { role: 'user', text: '(Voice Input Recorded)' }])
      setMessages(prev => [...prev, { role: 'assistant', text: 'I have processed your voice note and added it to the knowledge base. You can now ask questions about it!' }])
    } catch (err) {
      console.error(err)
    } finally {
      setIsLoading(false)
    }
  }

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setIsLoading(true)
    setShowOptions(false)
    try {
      await ingestVoice("Audio Upload", file)
      setMessages(prev => [...prev, { role: 'user', text: `(Uploaded Audio: ${file.name})` }])
      setMessages(prev => [...prev, { role: 'assistant', text: 'Audio file processed and added to knowledge. How can I help you with this?' }])
    } catch (err) {
      console.error(err)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto flex flex-col h-[calc(100vh-12rem)]">
      <h2 className="text-3xl font-bold mb-6 text-gray-900">Troubleshooting Assistant</h2>
      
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
                <div className="mt-2 text-[10px] text-gray-400 font-bold uppercase tracking-wider">
                  Sources: {msg.context.length} relevant context chunks
                </div>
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
            placeholder="Describe the issue or ask a question..."
            className="flex-1 bg-white py-3 px-2 text-gray-900 placeholder:text-gray-400 outline-none text-sm font-medium"
          />
          
          <button 
            type="submit"
            disabled={!input.trim() || isLoading}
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
