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
    <nav className="bg-white border-b border-gray-200 sticky top-0 z-50">
      <div className="container mx-auto px-4">
        <div className="flex justify-between items-center h-16">
          <Link to="/" className="flex items-center gap-2">
            <BrainCircuit className="w-8 h-8 text-primary-600" />
            <span className="font-bold text-xl tracking-tight text-gray-900">ForgeMemory</span>
          </Link>
          
          <div className="flex items-center gap-6">
            <div className="hidden md:flex items-center gap-2 px-3 py-1 bg-gray-100 rounded-full border border-gray-200">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-blue-600"></span>
              </span>
              <span className="text-[10px] font-black text-gray-500 uppercase tracking-widest">Hack Michigan 2026</span>
            </div>
            <div className="flex gap-2">
              {navItems.map((item) => {
                const Icon = item.icon
                const isActive = location.pathname === item.path
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={clsx(
                      "flex items-center gap-1.5 px-3 py-2 rounded-md text-sm font-medium transition-colors",
                      isActive 
                        ? "bg-primary-50 text-primary-700" 
                        : "text-gray-600 hover:text-gray-900 hover:bg-gray-100"
                    )}
                  >
                    <Icon className="w-4 h-4" />
                    {item.name}
                  </Link>
                )
              })}
            </div>
          </div>
        </div>
      </div>
    </nav>
  )
}

export default Navbar
