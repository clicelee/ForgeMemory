import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import HomePage from './pages/HomePage'
import CapturePage from './pages/CapturePage'
import AssistantPage from './pages/AssistantPage'
import KnowledgePage from './pages/KnowledgePage'
import Navbar from './components/Navbar'
import FloatingActions from './components/FloatingActions'
import ServerStatus from './components/ServerStatus'

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50 text-gray-900">
        <Navbar />
        <ServerStatus />
        <main className="container mx-auto px-4 py-8 pb-24">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/capture" element={<CapturePage />} />
            <Route path="/assistant" element={<AssistantPage />} />
            <Route path="/knowledge" element={<KnowledgePage />} />
          </Routes>
        </main>
        <FloatingActions />
      </div>
    </Router>
  )
}

export default App
