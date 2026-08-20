import { Link } from 'react-router-dom'
import { 
  Mic, ShieldAlert, BrainCircuit, 
  ArrowRight, CheckCircle2, Search, Cpu, BarChart3, Users2,
  FileText, ShieldCheck, Activity, Database
} from 'lucide-react'

const HomePage = () => {
  return (
    <div className="bg-[#fbfaf8] text-[#004a32] font-sans selection:bg-[#d6c7b1] selection:text-[#004a32] overflow-x-hidden">
      {/* 1. Hero Section - Bench Style */}
      <section className="relative pt-12 md:pt-20 pb-20 md:pb-32 overflow-hidden text-center lg:text-left">
        <div className="max-w-7xl mx-auto px-4 md:px-6">
          <div className="grid lg:grid-cols-2 gap-12 md:gap-16 items-center">
            <div className="space-y-6 md:space-y-10 relative z-10">
              <div className="inline-flex items-center gap-2 px-3 md:px-4 py-1.5 md:py-2 bg-white rounded-full shadow-sm border border-gray-100 animate-fade-in mx-auto lg:mx-0">
                <span className="flex h-2 w-2 rounded-full bg-[#004a32] animate-pulse"></span>
                <span className="text-[9px] md:text-[11px] font-bold uppercase tracking-widest text-gray-500">Securing Michigan's Industrial Backbone</span>
              </div>
              
              <h1 className="text-5xl sm:text-6xl md:text-7xl lg:text-8xl font-serif font-semibold leading-[1.1] md:leading-[1.05] tracking-tight text-[#004a32]">
                Your factory's <br/>
                <span className="italic text-[#8c7e6a]">institutional memory.</span>
              </h1>
              
              <p className="text-lg md:text-2xl text-gray-600 max-w-xl font-light leading-relaxed mx-auto lg:mx-0">
                ForgeMemory captures the 90% of expert tacit knowledge that manuals miss, turning shop-floor intuition into permanent technical data.
              </p>
              
              <div className="flex flex-col gap-6 pt-4 items-center lg:items-start">
                <Link to="/capture" className="w-full sm:w-auto px-10 py-5 bg-[#004a32] text-white rounded-full font-bold text-lg md:text-xl hover:bg-[#003d29] transition-all shadow-xl text-center inline-flex items-center justify-center gap-2">
                  Capture Now <ArrowRight className="w-6 h-6" />
                </Link>
                <div className="flex items-center gap-4 text-gray-500 font-medium">
                  <div className="flex -space-x-2">
                    {[1, 2, 3].map(i => (
                      <div key={i} className="w-8 h-8 rounded-full border-2 border-white bg-gray-200" />
                    ))}
                  </div>
                  <span className="text-xs md:text-sm tracking-tight">Used by Michigan's lead technicians</span>
                </div>
              </div>
            </div>
            
            <div className="relative mt-8 lg:mt-0 px-2 sm:px-0">
              <div className="bg-[#ece5db] rounded-[2rem] md:rounded-[3rem] p-6 md:p-12 relative overflow-hidden shadow-2xl">
                <div className="absolute top-0 right-0 w-32 h-32 bg-white/20 rounded-full -mr-16 -mt-16 blur-3xl"></div>
                <div className="space-y-4 md:space-y-6 relative z-10 text-left">
                  <div className="bg-white/80 backdrop-blur p-5 md:p-6 rounded-2xl shadow-sm border border-white/50">
                    <div className="flex gap-4 items-center mb-4">
                      <div className="w-8 h-8 md:w-10 md:h-10 rounded-full bg-[#004a32] flex items-center justify-center">
                        <Mic className="w-4 h-4 md:w-5 md:h-5 text-white" />
                      </div>
                      <span className="text-[10px] md:text-sm font-bold uppercase tracking-widest opacity-60">Acoustic Incident Search</span>
                    </div>
                    <div className="h-12 md:h-16 flex items-end gap-1 px-1 md:px-2 mb-4">
                      {[40, 70, 45, 90, 65, 30, 80, 50, 60, 40, 85, 55, 30, 60, 75].map((h, i) => (
                        <div key={i} className="flex-1 bg-[#004a32] rounded-t-sm" style={{ height: `${h}%` }}></div>
                      ))}
                    </div>
                    <p className="text-xs md:text-sm font-medium italic text-gray-600">"Example match: a press operator recorded a similar grinding sound."</p>
                  </div>
                  
                  <div className="bg-[#004a32] text-white p-5 md:p-6 rounded-2xl shadow-lg transform md:translate-x-8">
                    <div className="flex gap-4 items-center mb-2">
                      <ShieldCheck className="w-4 h-4 md:w-5 md:h-5 text-[#d6c7b1]" />
                      <span className="text-[10px] md:text-xs font-bold uppercase tracking-widest text-[#d6c7b1]">IBM Granite Analysis</span>
                    </div>
                    <p className="text-xs md:text-sm leading-relaxed font-light">
                      In this example, the technician found a loose housing bolt. Which press and operating conditions does the current recording come from?
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Tech Partners Section */}
      <section className="py-10 md:py-12 bg-white border-y border-gray-50">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex flex-col md:flex-row items-center justify-between gap-8 md:gap-12 opacity-60 grayscale hover:opacity-100 transition-all duration-700">
            <div className="text-[9px] md:text-[10px] font-bold uppercase tracking-[0.3em] text-gray-400">Enterprise AI Infrastructure</div>
            <div className="flex flex-wrap justify-center gap-8 md:gap-12 lg:gap-20 items-center">
              <div className="flex items-center gap-2">
                <div className="w-6 h-6 md:w-8 md:h-8 bg-black rounded flex items-center justify-center text-white font-black text-[10px] md:text-xs">IBM</div>
                <span className="font-serif font-bold text-lg md:text-xl text-black">watsonx.ai API</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-6 h-6 md:w-8 md:h-8 bg-blue-600 rounded-full flex items-center justify-center text-white">
                  <BrainCircuit className="w-4 h-4 md:w-5 md:h-5" />
                </div>
                <span className="font-sans font-bold text-base md:text-lg text-gray-800 tracking-tight">Granite-13B LLM</span>
              </div>
              <div className="flex items-center gap-2">
                <Database className="w-5 h-5 md:w-6 md:h-6 text-gray-400" />
                <span className="font-sans font-semibold text-base md:text-lg text-gray-500">ChromaDB</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 2. The Problem: Tribal Knowledge Crisis */}
      <section className="bg-white py-20 md:py-32 border-y border-gray-100 overflow-hidden">
        <div className="max-w-7xl mx-auto px-4 md:px-6">
          <div className="grid lg:grid-cols-2 gap-16 md:gap-24 items-center">
            <div className="space-y-6 md:space-y-8 order-2 lg:order-1">
              <h2 className="text-4xl md:text-5xl font-serif font-medium leading-tight">
                Michigan’s industrial legacy is <br/>
                <span className="italic">evaporating.</span>
              </h2>
              <p className="text-lg md:text-xl text-gray-500 font-light leading-relaxed">
                As the backbone of American manufacturing ages, veteran technicians are taking decades of plant-specific expertise with them. 70% of critical operational knowledge is currently undocumented.
              </p>
              
              <ul className="space-y-4 md:space-y-6 pt-4">
                {[
                  "Michigan's skilled trades shortage continues through 2030 (State Materials).",
                  "40–50% of maintenance workforce near retirement age (MaintainX).",
                  "$31.5B lost annually due to failed knowledge sharing (Harvard Business Review).",
                  "90% of expert performance is driven by undocumented tacit knowledge."
                ].map((item, i) => (
                  <li key={i} className="flex gap-3 md:gap-4 items-start">
                    <CheckCircle2 className="w-5 h-5 md:w-6 md:h-6 text-[#004a32] shrink-0 mt-1" />
                    <span className="text-base md:text-lg font-medium text-gray-700">{item}</span>
                  </li>
                ))}
              </ul>
            </div>
            
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 md:gap-8 order-1 lg:order-2 text-center sm:text-left">
              <div className="bg-[#f7f4f0] p-8 md:p-10 rounded-3xl space-y-4 shadow-sm border border-[#ece5db]">
                <div className="text-5xl md:text-6xl font-serif font-bold text-[#004a32]">50%</div>
                <div className="text-[10px] md:text-xs font-bold text-gray-400 uppercase tracking-widest leading-tight">Workforce Retiring<br/>Within 5 Years</div>
              </div>
              <div className="bg-[#ece5db] p-8 md:p-10 rounded-3xl space-y-4 sm:mt-12 shadow-sm border border-[#d6c7b1]">
                <div className="text-5xl md:text-6xl font-serif font-bold text-[#004a32]">$31.5B</div>
                <div className="text-[10px] md:text-xs font-bold text-gray-400 uppercase tracking-widest leading-tight">Annual Loss from<br/>Knowledge Failure</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 3. How It Works - Iceberg Concept */}
      <section className="py-20 md:py-32 bg-[#fdfcfb]">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-16 md:mb-24 space-y-4">
            <h2 className="text-4xl md:text-5xl font-serif font-medium leading-tight text-[#004a32]">Capture the Invisible 90%.</h2>
            <p className="text-lg md:text-xl text-gray-500 font-light max-w-2xl mx-auto">
              We go beyond the 10% of explicit manuals to secure the implicit intuition of your best masters.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-12 md:gap-16">
            {[
              { 
                step: "1", 
                title: "Voice-to-Data", 
                icon: Mic, 
                desc: "Technicians record 30-second fix notes while working. AI transforms 'shop talk' into structured technical data.",
                color: "bg-[#004a32]" 
              },
              { 
                step: "2", 
                title: "Acoustic Indexing", 
                icon: Cpu, 
                desc: "We extract frequency signatures from machine sounds, indexing mechanical 'voices' alongside text repair logs.",
                color: "bg-[#d6c7b1]",
                iconColor: "text-[#004a32]"
              },
              { 
                step: "3", 
                title: "Instant Retrieval", 
                icon: Search, 
                desc: "New hires record a machine's sound to retrieve past incidents and compare the recorded symptoms and repairs.",
                color: "bg-[#f1f3f1]",
                iconColor: "text-[#004a32]"
              }
            ].map((item, i) => (
              <div key={i} className="relative space-y-6 group">
                <div className="text-8xl md:text-9xl font-serif font-bold text-[#ece5db] absolute -top-12 -left-2 opacity-50 z-0 select-none group-hover:scale-110 transition-transform duration-500">{item.step}</div>
                <div className="relative z-10 space-y-6 pt-8">
                  <div className={`w-12 h-12 md:w-14 md:h-14 ${item.color} ${item.iconColor || 'text-white'} rounded-2xl flex items-center justify-center shadow-lg`}>
                    <item.icon className="w-6 h-6 md:w-7 md:h-7" />
                  </div>
                  <h3 className="text-2xl md:text-3xl font-serif font-bold">{item.title}</h3>
                  <p className="text-base md:text-lg text-gray-600 leading-relaxed font-light">
                    {item.desc}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 4. Feature Grid - Verified Proto-Features Only */}
      <section className="py-20 md:py-32 bg-white border-t border-gray-100">
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-x-12 gap-y-16 md:gap-y-24">
            {[
              { icon: FileText, title: "Structured Memory", desc: "IBM Granite extracts part numbers, symptoms, and procedures from messy unstructured transcripts." },
              { icon: Activity, title: "Acoustic Matching", desc: "Use a machine recording to find similar sounds in past maintenance records." },
              { icon: Users2, title: "Knowledge Anchoring", desc: "Keep 30 years of technician wisdom anchored to Michigan soil, even when workers move on." },
              { icon: ShieldAlert, title: "Safety Intelligence", desc: "Securely document near-misses and hazards via voice to build a permanent institutional safety record." },
              { icon: BrainCircuit, title: "watsonx Privacy", desc: "Built on IBM's enterprise AI backbone. Your proprietary factory data stays within your control." },
              { icon: BarChart3, title: "Failure Analytics", desc: "Identify recurring mechanical failure patterns across facilities to optimize maintenance cycles." }
            ].map((item, i) => (
              <div key={i} className="space-y-4 md:space-y-6 group">
                <item.icon className="w-8 h-8 md:w-10 md:h-10 text-primary-500 group-hover:scale-110 transition-transform" />
                <h4 className="text-xl md:text-2xl font-serif font-bold text-gray-900 tracking-tight">{item.title}</h4>
                <p className="text-sm md:text-base text-gray-600 font-light leading-relaxed">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 6. Footer CTA */}
      <footer className="bg-[#fbfaf8] pt-12">
        <div className="max-w-7xl mx-auto px-4 md:px-6 pb-12 md:pb-24">
          <div className="bg-[#004a32] rounded-[2rem] md:rounded-[3rem] p-10 md:p-20 text-center relative overflow-hidden shadow-2xl">
             <div className="absolute inset-0 bg-[url('https://www.transparenttextures.com/patterns/cubes.png')] opacity-10 pointer-events-none"></div>
             <div className="relative z-10 space-y-8 md:space-y-10">
                <h2 className="text-4xl sm:text-5xl md:text-7xl font-serif text-white font-medium leading-[1.15] md:leading-[1.1]">
                  Michigan has the makers. <br className="hidden md:block"/>
                  <span className="italic text-[#d6c7b1]">Let's keep the wisdom.</span>
                </h2>
                <p className="text-[#d6c7b1] text-base md:text-xl max-w-2xl mx-auto font-light leading-relaxed">
                  Bridge the gap between retiring masters and Michigan's future workforce. Secure your expertise today.
                </p>
                <div className="flex flex-col sm:flex-row justify-center gap-4 md:gap-6 pt-4 md:pt-6">
                  <Link to="/capture" className="w-full sm:w-auto px-10 md:px-14 py-5 md:py-6 bg-[#d6c7b1] text-[#004a32] rounded-full font-bold text-lg md:text-2xl hover:bg-white transition-all shadow-2xl">
                    Get Started
                  </Link>
                  <Link to="/knowledge" className="w-full sm:w-auto px-10 md:px-14 py-5 md:py-6 border border-white/30 text-white rounded-full font-bold text-lg md:text-2xl hover:bg-white/10 transition-all">
                    View Library
                  </Link>
                </div>
                <div className="pt-16 md:pt-20 flex flex-col items-center gap-4 text-white/40">
                   <div className="flex items-center gap-2">
                      <div className="w-8 h-8 bg-white/10 rounded flex items-center justify-center">
                         <BrainCircuit className="w-4 h-4 text-[#d6c7b1]" />
                      </div>
                      <span className="text-white font-serif font-bold text-xl tracking-tight opacity-100">ForgeMemory</span>
                   </div>
                   <div className="text-[8px] md:text-[9px] font-bold uppercase tracking-[0.3em] md:tracking-[0.5em] px-4 text-center">
                      IBM watsonx &middot; Hack Michigan 2026 &middot; Built for the Heartland
                   </div>
                </div>
             </div>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default HomePage
