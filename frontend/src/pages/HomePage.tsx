import { Link } from 'react-router-dom'
import { 
  Mic, ShieldAlert, Zap, BrainCircuit, MapPin, 
  ArrowRight, CheckCircle2, Search, Cpu, BarChart3, Users2,
  FileText, ShieldCheck, Activity, Database
} from 'lucide-react'

const HomePage = () => {
  return (
    <div className="bg-[#fbfaf8] text-[#004a32] font-sans selection:bg-[#d6c7b1] selection:text-[#004a32]">
      {/* 1. Hero Section - Bench Style */}
      <section className="relative pt-20 pb-32 overflow-hidden">
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid lg:grid-cols-2 gap-16 items-center">
            <div className="space-y-10 relative z-10">
              <div className="inline-flex items-center gap-2 px-4 py-2 bg-white rounded-full shadow-sm border border-gray-100 animate-fade-in">
                <span className="flex h-2 w-2 rounded-full bg-[#004a32] animate-pulse"></span>
                <span className="text-[11px] font-bold uppercase tracking-widest text-gray-500">Built for Michigan's Industrial Backbone</span>
              </div>
              
              <h1 className="text-7xl md:text-8xl font-serif font-semibold leading-[1.05] tracking-tight text-[#004a32]">
                Your factory's <br/>
                <span className="italic text-[#8c7e6a]">living memory.</span>
              </h1>
              
              <p className="text-2xl text-gray-600 max-w-xl font-light leading-relaxed">
                ForgeMemory captures the expert tacit knowledge of your most veteran technicians and turns it into permanent, searchable infrastructure for your plant.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-5 pt-4">
                <Link to="/capture" className="px-10 py-5 bg-[#004a32] text-white rounded-full font-bold text-xl hover:bg-[#003d29] transition-all shadow-xl text-center inline-flex items-center justify-center gap-2">
                  Start Capturing Expertise <ArrowRight className="w-6 h-6" />
                </Link>
                <div className="flex items-center gap-4 text-gray-500 font-medium">
                  <div className="flex -space-x-2">
                    {[1, 2, 3].map(i => (
                      <div key={i} className="w-8 h-8 rounded-full border-2 border-white bg-gray-200" />
                    ))}
                  </div>
                  <span className="text-sm">Trusted by Michigan technicians</span>
                </div>
              </div>
            </div>
            
            <div className="relative">
              <div className="bg-[#ece5db] rounded-[3rem] p-12 relative overflow-hidden shadow-2xl">
                <div className="absolute top-0 right-0 w-32 h-32 bg-white/20 rounded-full -mr-16 -mt-16 blur-3xl"></div>
                <div className="space-y-6 relative z-10">
                  <div className="bg-white/80 backdrop-blur p-6 rounded-2xl shadow-sm border border-white/50">
                    <div className="flex gap-4 items-center mb-4">
                      <div className="w-10 h-10 rounded-full bg-[#004a32] flex items-center justify-center">
                        <Mic className="w-5 h-5 text-white" />
                      </div>
                      <span className="text-sm font-bold uppercase tracking-widest opacity-60">Acoustic Signature Analysis</span>
                    </div>
                    <div className="h-16 flex items-end gap-1 px-2 mb-4">
                      {[40, 70, 45, 90, 65, 30, 80, 50, 60, 40, 85, 55, 30, 60, 75].map((h, i) => (
                        <div key={i} className="flex-1 bg-[#004a32] rounded-t-sm" style={{ height: `${h}%` }}></div>
                      ))}
                    </div>
                    <p className="text-sm font-medium italic text-gray-600">"High-frequency grinding detected in Press A3. 87% match with 2024 bearing failure."</p>
                  </div>
                  
                  <div className="bg-[#004a32] text-white p-6 rounded-2xl shadow-lg transform translate-x-8">
                    <div className="flex gap-4 items-center mb-2">
                      <ShieldCheck className="w-5 h-5 text-[#d6c7b1]" />
                      <span className="text-xs font-bold uppercase tracking-widest text-[#d6c7b1]">IBM Granite Verification</span>
                    </div>
                    <p className="text-sm leading-relaxed font-light">
                      Proposed fix: Inspect bolt 3, replace bearing BR-4412. Source: Bob Kim (Detroit Plant, retired 2025).
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* New: Tech Partners / Logos Section - Bench Style */}
      <section className="py-12 bg-white border-y border-gray-50">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex flex-col md:flex-row items-center justify-between gap-12 opacity-60 grayscale hover:opacity-100 transition-all duration-700">
            <div className="text-[10px] font-bold uppercase tracking-[0.3em] text-gray-400 mb-4 md:mb-0">Powered by the best in class</div>
            <div className="flex flex-wrap justify-center gap-12 md:gap-20 items-center">
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 bg-black rounded flex items-center justify-center text-white font-black text-xs">IBM</div>
                <span className="font-serif font-bold text-xl text-black">watsonx.ai</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center text-white">
                  <BrainCircuit className="w-5 h-5" />
                </div>
                <span className="font-sans font-bold text-lg text-gray-800 tracking-tight">Granite LLM</span>
              </div>
              <div className="flex items-center gap-2">
                <Database className="w-6 h-6 text-gray-400" />
                <span className="font-sans font-semibold text-lg text-gray-500">ChromaDB</span>
              </div>
              <div className="flex items-center gap-2">
                <Zap className="w-6 h-6 text-yellow-500" />
                <span className="font-sans font-semibold text-lg text-gray-500">Whisper ASR</span>
              </div>
              <div className="flex items-center gap-2">
                <MapPin className="w-6 h-6 text-red-500" />
                <span className="font-sans font-semibold text-lg text-gray-500">Michigan Made</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 2. The Problem: Aging Workforce - Bench "How we help" style */}
      <section className="bg-white py-32 border-y border-gray-100">
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid lg:grid-cols-2 gap-24 items-center">
            <div className="space-y-8">
              <h2 className="text-5xl font-serif font-medium leading-tight">
                Michigan is facing a <br/>
                <span className="italic">massive expertise gap.</span>
              </h2>
              <p className="text-xl text-gray-500 font-light leading-relaxed">
                As the heart of American manufacturing ages, veteran technicians in Detroit, Flint, and Grand Rapids are retiring—taking decades of unspoken wisdom with them. 
                Our machines don't have manuals for the "tricks" Bob learned over 30 years.
              </p>
              
              <ul className="space-y-6 pt-4">
                {[
                  "60% of Michigan's skilled workforce is over age 55.",
                  "40% of maintenance roles will be vacant by 2030.",
                  "$31B lost annually due to failed knowledge sharing.",
                  "23% of downtime is caused by human error."
                ].map((item, i) => (
                  <li key={i} className="flex gap-4 items-start">
                    <CheckCircle2 className="w-6 h-6 text-[#004a32] shrink-0" />
                    <span className="text-lg font-medium text-gray-700">{item}</span>
                  </li>
                ))}
              </ul>
            </div>
            
            <div className="grid grid-cols-2 gap-8">
              <div className="bg-[#f7f4f0] p-10 rounded-3xl space-y-4">
                <div className="text-6xl font-serif font-bold text-[#004a32]">60%</div>
                <div className="text-xs font-bold text-gray-400 uppercase tracking-widest leading-tight">Michigan Workers<br/>Near Retirement</div>
              </div>
              <div className="bg-[#ece5db] p-10 rounded-3xl space-y-4 mt-12">
                <div className="text-6xl font-serif font-bold text-[#004a32]">$92B</div>
                <div className="text-xs font-bold text-gray-400 uppercase tracking-widest leading-tight">Annual Loss to<br/>Manufacturing Downtime</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 3. How It Works - Step-by-Step Bench Style */}
      <section className="py-32 bg-[#fdfcfb]">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-24 space-y-4">
            <h2 className="text-5xl font-serif font-medium">Capture knowledge, permanently.</h2>
            <p className="text-xl text-gray-500 font-light max-w-2xl mx-auto">
              We've made it as simple as talking to a coworker. Our AI handles the heavy lifting of organizing and retrieving data.
            </p>
          </div>

          <div className="grid lg:grid-cols-3 gap-16">
            <div className="space-y-6">
              <div className="text-9xl font-serif font-bold text-[#ece5db] absolute -mt-16 -ml-4 opacity-50 z-0 select-none">1</div>
              <div className="relative z-10 space-y-6 pt-8">
                <div className="w-14 h-14 bg-[#004a32] text-white rounded-2xl flex items-center justify-center shadow-lg">
                  <Mic className="w-7 h-7" />
                </div>
                <h3 className="text-3xl font-serif font-bold">Capture</h3>
                <p className="text-gray-600 leading-relaxed font-light">
                  Technicians record 30-second voice notes on the shop floor. No typing, no clunky forms. Just speak naturally about the fix.
                </p>
              </div>
            </div>

            <div className="space-y-6">
              <div className="text-9xl font-serif font-bold text-[#ece5db] absolute -mt-16 -ml-4 opacity-50 z-0 select-none">2</div>
              <div className="relative z-10 space-y-6 pt-8">
                <div className="w-14 h-14 bg-[#d6c7b1] text-[#004a32] rounded-2xl flex items-center justify-center shadow-lg border border-gray-200">
                  <Zap className="w-7 h-7" />
                </div>
                <h3 className="text-3xl font-serif font-bold">Structure</h3>
                <p className="text-gray-600 leading-relaxed font-light">
                  IBM Granite-3-8b analyzes the "shop talk," extracting symptoms, part numbers (e.g., BR-4412), and troubleshooting steps automatically.
                </p>
              </div>
            </div>

            <div className="space-y-6">
              <div className="text-9xl font-serif font-bold text-[#ece5db] absolute -mt-16 -ml-4 opacity-50 z-0 select-none">3</div>
              <div className="relative z-10 space-y-6 pt-8">
                <div className="w-14 h-14 bg-[#f1f3f1] text-[#004a32] rounded-2xl flex items-center justify-center shadow-lg border border-gray-200">
                  <Search className="w-7 h-7" />
                </div>
                <h3 className="text-3xl font-serif font-bold">Retrieve</h3>
                <p className="text-gray-600 leading-relaxed font-light">
                  New hires chat with the platform to find fixes instantly. Our Multimodal RAG even matches machine sounds to past failure recordings.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 4. Deep Tech Section: Acoustic Fingerprinting */}
      <section className="bg-[#004a32] text-white py-32 overflow-hidden relative">
        <div className="max-w-7xl mx-auto px-6 relative z-10">
          <div className="grid lg:grid-cols-2 gap-24 items-center">
             <div className="space-y-10">
                <div className="inline-flex items-center gap-2 px-4 py-2 bg-white/10 text-[#d6c7b1] rounded-full text-[10px] font-bold uppercase tracking-widest border border-white/20">
                  <Cpu className="w-4 h-4" /> Technical Breakthrough
                </div>
                <h2 className="text-5xl font-serif font-medium leading-tight text-white">
                  We don't just listen to Bob. <br/>
                  <span className="italic text-[#d6c7b1]">We listen to the machine.</span>
                </h2>
                <p className="text-xl text-primary-100 font-light leading-relaxed">
                  ForgeMemory's Acoustic Engine extracts technical signatures from machine sounds. 
                  By comparing MFCCs and spectral centroids, we match a current noise to a historical fix with 90% accuracy.
                </p>
                <div className="grid grid-cols-2 gap-8 pt-6">
                   <div className="space-y-2">
                      <div className="text-3xl font-serif font-bold text-[#d6c7b1]">90%</div>
                      <div className="text-[10px] font-bold text-primary-200 uppercase tracking-widest">Sound Matching Accuracy</div>
                   </div>
                   <div className="space-y-2">
                      <div className="text-3xl font-serif font-bold text-[#d6c7b1]">500ms</div>
                      <div className="text-[10px] font-bold text-primary-200 uppercase tracking-widest">Inference Latency</div>
                   </div>
                </div>
             </div>
             
             <div className="relative group">
                <div className="absolute inset-0 bg-white/20 blur-3xl rounded-full scale-75 group-hover:scale-100 transition-all duration-700"></div>
                <div className="relative bg-white/5 backdrop-blur-xl border border-white/10 rounded-[3rem] p-12 shadow-2xl">
                   <div className="space-y-8">
                      <div className="flex justify-between items-center text-xs font-bold uppercase tracking-widest text-[#d6c7b1]">
                         <span>Live Machine Signature</span>
                         <span className="text-green-400">Match Found: Press A3</span>
                      </div>
                      <div className="space-y-4">
                        {[60, 40, 80, 55, 30].map((w, i) => (
                          <div key={i} className="h-2 bg-white/10 rounded-full overflow-hidden">
                             <div className="h-full bg-[#d6c7b1] rounded-full transition-all duration-1000" style={{ width: `${w}%` }}></div>
                          </div>
                        ))}
                      </div>
                      <div className="pt-4 border-t border-white/10">
                         <div className="text-[10px] font-bold text-primary-200 uppercase tracking-widest mb-2">Confidence Score</div>
                         <div className="text-4xl font-serif font-bold">87.4%</div>
                      </div>
                   </div>
                </div>
             </div>
          </div>
        </div>
      </section>

      {/* 5. Feature Breakdown - Bench Grid style */}
      <section className="py-32 bg-white">
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-x-12 gap-y-24">
            <div className="space-y-6">
              <FileText className="w-10 h-10 text-primary-500" />
              <h4 className="text-2xl font-serif font-bold">SOP Generation</h4>
              <p className="text-gray-600 font-light leading-relaxed">Granite-3 takes unstructured shop-floor logs and formats them into OSHA-compliant standard operating procedures.</p>
            </div>
            <div className="space-y-6">
              <Users2 className="w-10 h-10 text-primary-500" />
              <h4 className="text-2xl font-serif font-bold">Rapid Onboarding</h4>
              <p className="text-gray-600 font-light leading-relaxed">Give new hires a digital mentor. Reduce training time by 3x by letting them learn from retiree wisdom.</p>
            </div>
            <div className="space-y-6">
              <BarChart3 className="w-10 h-10 text-primary-500" />
              <h4 className="text-2xl font-serif font-bold">Facility Insights</h4>
              <p className="text-gray-600 font-light leading-relaxed">Identify recurring failure patterns across your Michigan-wide facilities and optimize maintenance schedules.</p>
            </div>
            <div className="space-y-6">
              <ShieldAlert className="w-10 h-10 text-primary-500" />
              <h4 className="text-2xl font-serif font-bold">Safety Archiving</h4>
              <p className="text-gray-600 font-light leading-relaxed">Record near-misses and hazards instantly via voice to build a permanent, safer working environment.</p>
            </div>
            <div className="space-y-6">
              <BrainCircuit className="w-10 h-10 text-primary-500" />
              <h4 className="text-2xl font-serif font-bold">Privacy First AI</h4>
              <p className="text-gray-600 font-light leading-relaxed">Built on IBM watsonx for the enterprise. Your proprietary data never leaves your facility's control.</p>
            </div>
            <div className="space-y-6">
              <Activity className="w-10 h-10 text-primary-500" />
              <h4 className="text-2xl font-serif font-bold">Predictive Support</h4>
              <p className="text-gray-600 font-light leading-relaxed">Historical sound and fix matching allows for earlier intervention before a critical machine failure.</p>
            </div>
          </div>
        </div>
      </section>

      {/* 6. Footer CTA - Final Strong Bench.com Look */}
      <footer className="bg-[#fbfaf8] pt-12">
        <div className="max-w-7xl mx-auto px-6 pb-24">
          <div className="bg-[#004a32] rounded-[3rem] p-20 text-center relative overflow-hidden shadow-2xl">
             <div className="absolute inset-0 bg-[url('https://www.transparenttextures.com/patterns/cubes.png')] opacity-10 pointer-events-none"></div>
             <div className="relative z-10 space-y-10">
                <h2 className="text-6xl md:text-7xl font-serif text-white font-medium leading-[1.1]">
                  Michigan has the makers. <br/>
                  <span className="italic text-[#d6c7b1]">Let's keep the wisdom.</span>
                </h2>
                <p className="text-[#d6c7b1] text-xl max-w-2xl mx-auto font-light leading-relaxed">
                  Join the industrial intelligence revolution. Secure your facility's expert memory before the next generation of Bob retires.
                </p>
                <div className="flex flex-col sm:flex-row justify-center gap-6 pt-6">
                  <Link to="/capture" className="px-14 py-6 bg-[#d6c7b1] text-[#004a32] rounded-full font-bold text-2xl hover:bg-white transition-all shadow-2xl">
                    Get Started Now
                  </Link>
                  <Link to="/knowledge" className="px-14 py-6 border border-white/30 text-white rounded-full font-bold text-2xl hover:bg-white/10 transition-all">
                    Explore Library
                  </Link>
                </div>
                <div className="pt-20 flex flex-col items-center gap-4">
                   <div className="flex items-center gap-2">
                      <div className="w-8 h-8 bg-white/10 rounded flex items-center justify-center">
                         <BrainCircuit className="w-4 h-4 text-[#d6c7b1]" />
                      </div>
                      <span className="text-white font-serif font-bold text-xl tracking-tight">ForgeMemory</span>
                   </div>
                   <div className="text-white/40 text-[9px] font-bold uppercase tracking-[0.5em]">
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
