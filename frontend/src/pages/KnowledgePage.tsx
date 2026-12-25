import { useState, useEffect } from 'react'
import { Search, Database, Calendar, FileText, Mic, FileDigit, X, User, Tag } from 'lucide-react'
import { getKnowledgeList } from '../lib/api'
import type { Knowledge } from '../lib/types'
import { clsx } from 'clsx'
import ReactMarkdown from 'react-markdown'

const KnowledgePage = () => {
  const [knowledgeList, setKnowledgeList] = useState<Knowledge[]>([])
  const [searchTerm, setSearchTerm] = useState('')
  const [isLoading, setIsLoading] = useState(true)
  const [activeCategory, setActiveCategory] = useState<string>('All')
  const [selectedItem, setSelectedItem] = useState<Knowledge | null>(null)

  useEffect(() => {
    let retry: ReturnType<typeof setTimeout>
    const fetchKnowledge = async () => {
      try {
        const data = await getKnowledgeList()
        setKnowledgeList(data)
        setIsLoading(false)
      } catch (err) {
        // The server may still be starting.
        console.error(err)
        retry = setTimeout(fetchKnowledge, 5000)
      }
    }
    fetchKnowledge()
    return () => clearTimeout(retry)
  }, [])

  const categories = ['All', ...Array.from(new Set(knowledgeList.map(k => k.category)))]

  const filteredList = knowledgeList.filter(k => {
    const matchesSearch = k.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
                        k.content.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesCategory = activeCategory === 'All' || k.category === activeCategory
    return matchesSearch && matchesCategory
  })

  // Group by category for GitBook style if "All" is selected
  const groupedKnowledge = filteredList.reduce((acc, item) => {
    if (!acc[item.category]) acc[item.category] = []
    acc[item.category].push(item)
    return acc
  }, {} as Record<string, Knowledge[]>)

  const getSourceIcon = (type: string) => {
    switch (type) {
      case 'voice': return <Mic className="w-4 h-4" />
      case 'file': return <FileDigit className="w-4 h-4" />
      default: return <FileText className="w-4 h-4" />
    }
  }

  return (
    <div className="max-w-7xl mx-auto flex gap-8">
      {/* Sidebar - GitBook Style */}
      <div className="w-64 shrink-0 hidden lg:block">
        <h3 className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-4 px-2">Library Categories</h3>
        <div className="space-y-1">
          {categories.map(cat => (
            <button
              key={cat}
              onClick={() => setActiveCategory(cat)}
              className={clsx(
                "w-full text-left px-4 py-2.5 rounded-xl text-sm font-semibold transition-all",
                activeCategory === cat 
                  ? "bg-primary-600 text-white shadow-md shadow-primary-200" 
                  : "text-gray-600 hover:bg-gray-100"
              )}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      <div className="flex-1">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-10">
          <div>
            <h2 className="text-3xl font-bold text-gray-900">Knowledge Library</h2>
            <p className="text-gray-500 mt-1">
              {activeCategory === 'All' ? `Showing all ${knowledgeList.length} items` : `${filteredList.length} items in ${activeCategory}`}
            </p>
          </div>
          
          <div className="relative w-full md:w-80">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input 
              type="text" 
              placeholder="Search titles or content..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-10 pr-4 py-2 bg-white border border-gray-300 rounded-lg outline-none focus:ring-2 focus:ring-primary-500 transition-all text-gray-900"
            />
          </div>
        </div>

        {isLoading ? (
          <div className="grid md:grid-cols-2 gap-6">
            {[1,2,3,4].map(i => (
              <div key={i} className="h-48 bg-gray-100 animate-pulse rounded-2xl border border-gray-100" />
            ))}
          </div>
        ) : filteredList.length === 0 ? (
          <div className="text-center py-20 bg-white rounded-3xl border border-dashed border-gray-300">
            <Database className="w-12 h-12 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-500 font-medium">No knowledge found matching your search.</p>
          </div>
        ) : (
          <div className="space-y-12">
            {Object.entries(groupedKnowledge).map(([cat, items]) => (
              <div key={cat}>
                <div className="flex items-center gap-3 mb-6">
                  <div className="h-px bg-gray-200 flex-1"></div>
                  <h3 className="text-sm font-black text-gray-400 uppercase tracking-widest">{cat}</h3>
                  <div className="h-px bg-gray-200 flex-1"></div>
                </div>
                <div className="grid md:grid-cols-2 gap-6">
                  {items.map((item) => (
                    <div 
                      key={item.id} 
                      className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm hover:shadow-lg hover:border-primary-200 transition-all group flex flex-col"
                    >
                      <div className="flex items-center gap-2 mb-4">
                        <div className="p-1.5 bg-gray-50 text-gray-400 rounded-lg group-hover:bg-primary-50 group-hover:text-primary-600 transition-colors">
                          {getSourceIcon(item.source_type)}
                        </div>
                        <span className="text-[10px] font-bold uppercase tracking-wider text-gray-400">
                          {item.source_type}
                        </span>
                        <span className="ml-auto text-[10px] font-medium text-gray-400 flex items-center gap-1">
                          <Calendar className="w-3 h-3" />
                          {new Date(item.created_at).toLocaleDateString()}
                        </span>
                      </div>
                      
                      <h3 className="text-lg font-bold text-gray-900 mb-3 group-hover:text-primary-600 transition-colors">
                        {item.title}
                      </h3>
                      
                      <p className="text-sm text-gray-600 line-clamp-3 flex-1 mb-4 leading-relaxed">
                        {item.content}
                      </p>
                      
                      <div className="pt-4 border-t border-gray-50 mt-auto flex items-center justify-between">
                        <span className="text-[10px] bg-gray-100 text-gray-600 px-2 py-1 rounded-md font-bold uppercase">
                          {item.category}
                        </span>
                        <button 
                          onClick={() => setSelectedItem(item)}
                          className="text-xs font-bold text-primary-600 hover:text-primary-700 transition-colors"
                        >
                          View Details →
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Detail Modal */}
      {selectedItem && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-[100] flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-white rounded-3xl max-w-3xl w-full shadow-2xl relative animate-in zoom-in-95 duration-200 max-h-[90vh] flex flex-col">
            <div className="sticky top-0 bg-white z-10 p-6 border-b flex justify-between items-center rounded-t-3xl">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary-50 text-primary-600 rounded-xl">
                  {getSourceIcon(selectedItem.source_type)}
                </div>
                <div>
                  <h3 className="text-xl font-black text-gray-900">{selectedItem.title}</h3>
                  <div className="flex items-center gap-3 mt-1">
                    <span className="text-[10px] font-bold uppercase tracking-widest text-primary-600 bg-primary-50 px-2 py-0.5 rounded">
                      {selectedItem.category}
                    </span>
                    <span className="text-[10px] text-gray-400 flex items-center gap-1">
                      <Calendar className="w-3 h-3" />
                      {new Date(selectedItem.created_at).toLocaleDateString()}
                    </span>
                  </div>
                </div>
              </div>
              <button 
                onClick={() => setSelectedItem(null)} 
                className="p-2 hover:bg-gray-100 rounded-full transition-colors"
              >
                <X className="w-6 h-6 text-gray-500" />
              </button>
            </div>
            
            <div className="p-8 overflow-y-auto flex-1 bg-gray-50/50">
              <div className="bg-white p-8 rounded-2xl border border-gray-200 shadow-sm">
                <div className="flex items-center gap-4 mb-8 pb-4 border-b border-gray-100">
                  <div className="flex items-center gap-2">
                    <User className="w-4 h-4 text-gray-400" />
                    <span className="text-sm font-bold text-gray-600">{selectedItem.source_name || 'System'}</span>
                  </div>
                  <div className="w-1 h-1 bg-gray-300 rounded-full"></div>
                  <div className="flex items-center gap-2">
                    <Tag className="w-4 h-4 text-gray-400" />
                    <span className="text-sm font-bold text-gray-600">{selectedItem.source_type}</span>
                  </div>
                </div>

                {selectedItem.source_name && (selectedItem.source_type === 'voice' || selectedItem.source_name.endsWith('.wav')) && (
                  <div className="mb-6 p-4 bg-gray-50 rounded-xl border border-gray-200">
                    <p className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">Attached Audio</p>
                    <audio 
                      controls 
                      src={`/static/audio/${selectedItem.source_name}`}
                      className="w-full h-10 outline-none"
                    />
                  </div>
                )}
                
                <div className="prose prose-sm max-w-none">
                  <div className="text-gray-800 leading-relaxed font-medium whitespace-pre-wrap">
                    <ReactMarkdown>{selectedItem.content}</ReactMarkdown>
                  </div>
                </div>
              </div>
            </div>

            <div className="p-6 bg-white border-t flex justify-end rounded-b-3xl">
              <button 
                onClick={() => setSelectedItem(null)}
                className="px-6 py-2.5 bg-gray-100 hover:bg-gray-200 text-gray-600 font-bold rounded-xl transition-all"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default KnowledgePage
