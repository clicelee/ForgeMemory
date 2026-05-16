import { Link } from 'react-router-dom'
import { MessageSquare, Mic } from 'lucide-react'

const FloatingActions = () => {
  return (
    <div className="fixed bottom-8 right-8 flex flex-col gap-4 z-[100]">
      {/* Capture Button */}
      <Link 
        to="/capture" 
        className="group relative flex items-center justify-center w-14 h-14 bg-[#d6c7b1] text-[#004a32] rounded-full shadow-2xl hover:bg-white hover:scale-110 transition-all duration-300"
        title="Capture Knowledge"
      >
        <Mic className="w-6 h-6" />
        <span className="absolute right-full mr-4 px-3 py-1.5 bg-[#004a32] text-white text-xs font-bold rounded-lg opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap pointer-events-none">
          Record Note
        </span>
      </Link>

      {/* Assistant Button */}
      <Link 
        to="/assistant" 
        className="group relative flex items-center justify-center w-16 h-16 bg-[#004a32] text-white rounded-full shadow-2xl hover:bg-[#003d29] hover:scale-110 transition-all duration-300"
        title="AI Assistant"
      >
        <MessageSquare className="w-7 h-7" />
        <span className="absolute right-full mr-4 px-3 py-1.5 bg-[#004a32] text-white text-xs font-bold rounded-lg opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap pointer-events-none">
          Ask Assistant
        </span>
      </Link>
    </div>
  )
}

export default FloatingActions
