import React, { useState, useRef, useEffect } from 'react'
import { Mic, Square, Loader2 } from 'lucide-react'
import { clsx } from 'clsx'

interface VoiceRecorderProps {
  onRecordingComplete: (blob: Blob) => void
  isUploading?: boolean
}

const VoiceRecorder: React.FC<VoiceRecorderProps> = ({ onRecordingComplete, isUploading }) => {
  const [isRecording, setIsRecording] = useState(false)
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const chunksRef = useRef<Blob[]>([])
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const animationRef = useRef<number>()
  const audioContextRef = useRef<AudioContext | null>(null)
  const analyserRef = useRef<AnalyserNode | null>(null)

  const startRecording = async () => {
    try {
      // Browsers clean up microphones for calls by default, which removes machine noise.
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false }
      })
      
      // Setup Visualizer
      const audioContext = new (window.AudioContext || (window as any).webkitAudioContext)()
      const source = audioContext.createMediaStreamSource(stream)
      const analyser = audioContext.createAnalyser()
      analyser.fftSize = 256
      source.connect(analyser)
      
      audioContextRef.current = audioContext
      analyserRef.current = analyser
      
      const mediaRecorder = new MediaRecorder(stream)
      mediaRecorderRef.current = mediaRecorder
      chunksRef.current = []

      mediaRecorder.ondataavailable = (e) => {
        if (e.data.size > 0) {
          chunksRef.current.push(e.data)
        }
      }

      mediaRecorder.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: 'audio/wav' })
        onRecordingComplete(blob)
        stream.getTracks().forEach(track => track.stop())
        if (audioContext.state !== 'closed') {
          audioContext.close()
        }
      }

      mediaRecorder.start()
      setIsRecording(true)
      draw()
    } catch (err) {
      console.error('Error accessing microphone:', err)
      alert('Microphone access denied or not available.')
    }
  }

  const stopRecording = () => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop()
      setIsRecording(false)

      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current)
      }
    } else {
      // Fallback: force state to false if recorder is already dead
      setIsRecording(false)
    }
  }

  const draw = () => {
    if (!analyserRef.current || !canvasRef.current) return

    const canvas = canvasRef.current
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    const bufferLength = analyserRef.current.frequencyBinCount
    const dataArray = new Uint8Array(bufferLength)

    const renderFrame = () => {
      animationRef.current = requestAnimationFrame(renderFrame)
      analyserRef.current!.getByteFrequencyData(dataArray)

      ctx.clearRect(0, 0, canvas.width, canvas.height)
      
      const barWidth = (canvas.width / bufferLength) * 2.5
      let barHeight
      let x = 0

      for (let i = 0; i < bufferLength; i++) {
        barHeight = dataArray[i] / 2

        ctx.fillStyle = `rgb(79, 70, 229)` // primary-600
        ctx.fillRect(x, canvas.height - barHeight, barWidth, barHeight)

        x += barWidth + 1
      }
    }

    renderFrame()
  }

  useEffect(() => {
    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current)
      }
      if (audioContextRef.current) {
        audioContextRef.current.close()
      }
    }
  }, [])

  return (
    <div className="flex flex-col items-center gap-6 w-full">
      <div className="relative w-full h-24 bg-gray-50 rounded-xl overflow-hidden border border-gray-100 flex items-center justify-center">
        {!isRecording && !isUploading && (
          <div className="absolute inset-0 flex items-center justify-center text-gray-300">
            <Mic className="w-8 h-8 opacity-20" />
          </div>
        )}
        <canvas 
          ref={canvasRef} 
          width={400} 
          height={100} 
          className={clsx("w-full h-full", !isRecording && "hidden")}
        />
        {isUploading && (
          <div className="absolute inset-0 bg-white/80 backdrop-blur-sm flex items-center justify-center gap-2">
            <Loader2 className="w-5 h-5 text-primary-600 animate-spin" />
            <span className="text-sm font-medium text-primary-700">Analyzing audio features...</span>
          </div>
        )}
      </div>

      <div className="flex flex-col items-center gap-3">
        <button
          type="button"
          onClick={isRecording ? stopRecording : startRecording}
          disabled={isUploading}
          className={clsx(
            "w-16 h-16 rounded-full flex items-center justify-center transition-all shadow-lg",
            isRecording 
              ? "bg-red-500 hover:bg-red-600 ring-4 ring-red-100" 
              : "bg-primary-600 hover:bg-primary-700 ring-4 ring-primary-100",
            isUploading && "opacity-50 cursor-not-allowed"
          )}
        >
          {isRecording ? (
            <Square className="w-6 h-6 text-white" />
          ) : (
            <Mic className="w-6 h-6 text-white" />
          )}
        </button>
        <p className="text-sm font-semibold text-gray-500">
          {isRecording ? 'Recording... click to stop' : 'Tap to record sound'}
        </p>
      </div>
    </div>
  )
}

export default VoiceRecorder
