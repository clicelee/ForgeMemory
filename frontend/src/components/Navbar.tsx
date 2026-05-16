import { Link, useLocation } from 'react-router-dom'
import { BrainCircuit, Mic, MessageSquare, Database } from 'lucide-react'
import { clsx } from 'clsx'

const Navbar = () => {
  const location = useLocation()

  const navItems = [
    { name: 'Capture', path: '/capture', icon: Mic },
    { name: 'Assistant', path: '/assistant', icon: MessageSquare },
    { name: 'Knowledge', path: '/knowledge', icon: Database },
  ]

  return (
    <nav className="bg-[#fbfaf8] border-b border-gray-100 sticky top-0 z-50">
      <div className="container mx-auto px-6">
        <div className="flex justify-between items-center h-20">
          <Link to="/" className="flex items-center gap-2">
            <div className="w-10 h-10 bg-[#004a32] rounded-lg flex items-center justify-center">
               <BrainCircuit className="w-6 h-6 text-[#d6c7b1]" />
            </div>
            <span className="font-serif font-bold text-2xl tracking-tight text-[#004a32]">ForgeMemory</span>
          </Link>
          
          <div className="flex items-center gap-8">
            <div className="hidden lg:flex items-center gap-4">
              {navItems.map((item) => {
                const Icon = item.icon
                const isActive = location.pathname === item.path
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={clsx(
                      "text-sm font-semibold transition-all hover:text-[#004a32]",
                      isActive 
                        ? "text-[#004a32] underline decoration-2 underline-offset-8" 
                        : "text-gray-500"
                    )}
                  >
                    {item.name}
                  </Link>
                )
              })}
            </div>
            
            <div className="h-6 w-px bg-gray-200 hidden lg:block"></div>
            
            <div className="flex items-center gap-3">
               <div className="flex items-center gap-2 px-3 py-1 bg-sage-100 rounded-full border border-sage-200">
                  <span className="relative flex h-1.5 w-1.5">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                    <span className="relative inline-flex rounded-full h-1.5 w-1.5 bg-green-600"></span>
                  </span>
                  <span className="text-[9px] font-bold text-sage-700 uppercase tracking-widest">Live: Hack MI 2026</span>
               </div>
            </div>
          </div>
        </div>
      </div>
    </nav>
  )
}

export default Navbar
