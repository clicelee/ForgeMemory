import { Link } from 'react-router-dom'
import { Mic, MessageSquare, Database, ArrowRight } from 'lucide-react'

const HomePage = () => {
  return (
    <div className="max-w-4xl mx-auto text-center py-12">
      <h1 className="text-5xl font-extrabold text-gray-900 mb-6">
        Forge Your <span className="text-primary-600">Institutional Memory</span>
      </h1>
      <p className="text-xl text-gray-600 mb-12 max-w-2xl mx-auto">
        Transform voice recordings, documents, and messy notes into structured, 
        queryable knowledge using IBM Granite.
      </p>

      <div className="grid md:grid-cols-3 gap-6 text-left">
        <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm">
          <div className="w-12 h-12 bg-primary-100 text-primary-600 rounded-lg flex items-center justify-center mb-4">
            <Mic className="w-6 h-6" />
          </div>
          <h3 className="text-lg font-bold mb-2">Capture</h3>
          <p className="text-gray-600 text-sm mb-4">Record voice notes or upload files to ingest new knowledge.</p>
          <Link to="/capture" className="text-primary-600 text-sm font-semibold flex items-center gap-1 hover:underline">
            Get Started <ArrowRight className="w-3 h-3" />
          </Link>
        </div>

        <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm">
          <div className="w-12 h-12 bg-green-100 text-green-600 rounded-lg flex items-center justify-center mb-4">
            <MessageSquare className="w-6 h-6" />
          </div>
          <h3 className="text-lg font-bold mb-2">Ask</h3>
          <p className="text-gray-600 text-sm mb-4">Get instant answers based on your stored technical knowledge.</p>
          <Link to="/assistant" className="text-green-600 text-sm font-semibold flex items-center gap-1 hover:underline">
            Troubleshoot <ArrowRight className="w-3 h-3" />
          </Link>
        </div>

        <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm">
          <div className="w-12 h-12 bg-purple-100 text-purple-600 rounded-lg flex items-center justify-center mb-4">
            <Database className="w-6 h-6" />
          </div>
          <h3 className="text-lg font-bold mb-2">Manage</h3>
          <p className="text-gray-600 text-sm mb-4">Browse and organize your structured knowledge base.</p>
          <Link to="/knowledge" className="text-purple-600 text-sm font-semibold flex items-center gap-1 hover:underline">
            View Library <ArrowRight className="w-3 h-3" />
          </Link>
        </div>
      </div>
    </div>
  )
}

export default HomePage
