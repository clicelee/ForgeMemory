import { Link } from 'react-router-dom'
import { 
  Mic, MessageSquare, Database, ArrowRight, ShieldAlert, Zap, 
  Factory, BrainCircuit, Activity, GraduationCap, Clock, TrendingDown,
  Wrench, CheckCircle, Search, Cpu, MapPin
} from 'lucide-react'

const HomePage = () => {
  return (
    <div className="max-w-6xl mx-auto space-y-32 py-12 px-4 pb-32">
      {/* Hero Section & Quick Actions */}
      <section className="text-center space-y-12">
        <div className="space-y-6">
          <div className="inline-flex items-center gap-2 px-4 py-1.5 bg-blue-600 text-white rounded-full text-xs font-black uppercase tracking-widest animate-fade-in shadow-lg shadow-blue-200">
            <MapPin className="w-3 h-3 fill-current" />
            Empowering Michigan's Industrial Backbone
          </div>
          <h1 className="text-6xl md:text-7xl font-black text-gray-900 leading-tight tracking-tight">
            Preserving the <span className="text-primary-600 bg-primary-50 px-4 rounded-3xl">Expertise</span> <br/> 
            of Michigan's Makers
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto font-medium leading-relaxed">
            In Detroit's press plants and Flint's part suppliers, 28 years of experience is retiring every day. 
            ForgeMemory uses IBM Granite to capture that tribal knowledge before the shop floor goes silent.
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-6 text-left pt-8">
          <div className="group bg-white p-8 rounded-[2.5rem] border border-gray-200 shadow-sm hover:shadow-2xl hover:border-primary-200 transition-all duration-500">
            <div className="w-16 h-16 bg-primary-100 text-primary-600 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-500">
              <Mic className="w-8 h-8" />
            </div>
            <h3 className="text-2xl font-bold mb-3 text-gray-900">Capture Note</h3>
            <p className="text-gray-600 text-sm mb-8 leading-relaxed">Record a 30-second fix note while on the floor. AI turns "shop talk" into structured technical data.</p>
            <Link to="/capture" className="inline-flex items-center gap-2 text-primary-600 text-sm font-black group-hover:gap-4 transition-all">
              Launch Recorder <ArrowRight className="w-4 h-4" />
            </Link>
          </div>

          <div className="group bg-white p-8 rounded-[2.5rem] border border-gray-200 shadow-sm hover:shadow-2xl hover:border-green-200 transition-all duration-500">
            <div className="w-16 h-16 bg-green-100 text-green-600 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-500">
              <MessageSquare className="w-8 h-8" />
            </div>
            <h3 className="text-2xl font-bold mb-3 text-gray-900">Ask the Brain</h3>
            <p className="text-gray-600 text-sm mb-8 leading-relaxed">Let new hires chat with the collective memory of your best technicians. Instant, verified AI guidance.</p>
            <Link to="/assistant" className="inline-flex items-center gap-2 text-green-600 text-sm font-black group-hover:gap-4 transition-all">
              Open Assistant <ArrowRight className="w-4 h-4" />
            </Link>
          </div>

          <div className="group bg-white p-8 rounded-[2.5rem] border border-gray-200 shadow-sm hover:shadow-2xl hover:border-purple-200 transition-all duration-500">
            <div className="w-16 h-16 bg-purple-100 text-purple-600 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-500">
              <Database className="w-8 h-8" />
            </div>
            <h3 className="text-2xl font-bold mb-3 text-gray-900">Knowledge Hub</h3>
            <p className="text-gray-600 text-sm mb-8 leading-relaxed">A structured, auto-categorized repository of every fix, sound, and SOP ever recorded in your facility.</p>
            <Link to="/knowledge" className="inline-flex items-center gap-2 text-purple-600 text-sm font-black group-hover:gap-4 transition-all">
              Browse Wisdom <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </section>

      {/* The Michigan Crisis Section */}
      <section className="bg-slate-900 rounded-[4rem] p-12 md:p-24 text-white relative overflow-hidden">
        <div className="absolute top-0 right-0 w-1/2 h-full bg-gradient-to-l from-primary-500/10 to-transparent pointer-events-none" />
        <div className="relative z-10 space-y-20">
          <div className="grid lg:grid-cols-2 gap-16">
            <div className="space-y-8">
              <div className="inline-flex items-center gap-2 px-4 py-2 bg-red-500/10 text-red-400 rounded-full text-[10px] font-black uppercase tracking-[0.2em] border border-red-500/20">
                <ShieldAlert className="w-4 h-4" /> The Local Crisis
              </div>
              <h2 className="text-5xl font-black leading-tight">
                Michigan's <span className="text-primary-400">Aging Expertise</span> Gap
              </h2>
              <p className="text-xl text-gray-400 leading-relaxed font-medium">
                Our state is the heart of manufacturing, but that heart is retiring. Within 5 years, over 40% of Michigan's skilled maintenance workforce will reach retirement age.
              </p>
              <div className="space-y-6 pt-4">
                <div className="flex gap-4">
                  <div className="w-12 h-12 bg-white/5 rounded-xl flex items-center justify-center shrink-0 border border-white/10">
                    <TrendingDown className="w-6 h-6 text-red-400" />
                  </div>
                  <div>
                    <h5 className="font-bold text-lg text-white">Loss of Tribal Knowledge</h5>
                    <p className="text-sm text-gray-400">The "Bob from Detroit" tricks for fixing legacy presses aren't in any official PDF.</p>
                  </div>
                </div>
                <div className="flex gap-4">
                  <div className="w-12 h-12 bg-white/5 rounded-xl flex items-center justify-center shrink-0 border border-white/10">
                    <Clock className="w-6 h-6 text-primary-400" />
                  </div>
                  <div>
                    <h5 className="font-bold text-lg text-white">Slower Onboarding</h5>
                    <p className="text-sm text-gray-400">New technicians in Flint and Grand Rapids take months longer to learn without direct mentorship.</p>
                  </div>
                </div>
              </div>
            </div>
            
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 self-center">
              <div className="bg-white/5 border border-white/10 p-10 rounded-[2.5rem] space-y-3 hover:bg-white/10 transition-colors group">
                <div className="text-5xl font-black text-primary-400 group-hover:scale-105 transition-transform">60%</div>
                <div className="text-xs font-bold text-gray-400 uppercase tracking-widest leading-loose">Michigan Skilled Workers<br/>Over Age 55</div>
              </div>
              <div className="bg-white/5 border border-white/10 p-10 rounded-[2.5rem] space-y-3 hover:bg-white/10 transition-colors group sm:mt-12">
                <div className="text-5xl font-black text-red-400 group-hover:scale-105 transition-transform">$92B</div>
                <div className="text-xs font-bold text-gray-400 uppercase tracking-widest leading-loose">National Loss Due to<br/>Manufacturing Human Error</div>
              </div>
              <div className="bg-white/5 border border-white/10 p-10 rounded-[2.5rem] space-y-3 hover:bg-white/10 transition-colors group sm:-mt-6">
                <div className="text-5xl font-black text-green-400">90%</div>
                <div className="text-xs font-bold text-gray-400 uppercase tracking-widest leading-loose">Expert Wisdom<br/>is Unstructured</div>
              </div>
              <div className="bg-white/5 border border-white/10 p-10 rounded-[2.5rem] space-y-3 hover:bg-white/10 transition-colors group sm:mt-6">
                <div className="text-5xl font-black text-purple-400">23%</div>
                <div className="text-xs font-bold text-gray-400 uppercase tracking-widest leading-loose">Downtime Caused<br/>by Skill Shortage</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Powered by IBM Granite */}
      <section className="grid lg:grid-cols-2 gap-24 items-center">
        <div className="order-2 lg:order-1 relative">
          <div className="absolute -top-20 -left-20 w-64 h-64 bg-primary-100 rounded-full blur-3xl opacity-50" />
          <div className="relative bg-white p-2 rounded-[3rem] border border-gray-100 shadow-2xl overflow-hidden">
             <div className="bg-gray-50 p-8 rounded-[2.5rem] space-y-6">
                <div className="flex items-center gap-4 text-primary-600">
                  <BrainCircuit className="w-10 h-10" />
                  <span className="font-black text-2xl tracking-tight">IBM watsonx.ai</span>
                </div>
                <div className="space-y-4">
                   {[
                     { icon: Wrench, title: "SOP Generation", desc: "Turns a 30-second voice note into a 10-step structured SOP." },
                     { icon: CheckCircle, title: "Fact Verification", desc: "Cross-references floor input with Michigan-specific safety standards." },
                     { icon: Search, title: "Semantic Retrieval", desc: "Finds the exact fix even if the terminology is different." },
                     { icon: Cpu, title: "Acoustic Signatures", desc: "Analyzes machine sound patterns as technical fingerprints." }
                   ].map((item, i) => (
                     <div key={i} className="bg-white p-4 rounded-2xl border border-gray-100 flex gap-4 items-center">
                       <item.icon className="w-5 h-5 text-gray-400" />
                       <div>
                         <div className="font-bold text-sm text-gray-900">{item.title}</div>
                         <div className="text-xs text-gray-500 font-medium">{item.desc}</div>
                       </div>
                     </div>
                   ))}
                </div>
             </div>
          </div>
        </div>
        <div className="order-1 lg:order-2 space-y-8">
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-primary-50 text-primary-700 rounded-full text-xs font-black uppercase tracking-widest">
            <Zap className="w-4 h-4" /> Technical Core
          </div>
          <h2 className="text-5xl font-black text-gray-900 leading-tight">
            High-Performance AI for the <span className="text-primary-600 underline decoration-primary-200">Shop Floor</span>
          </h2>
          <p className="text-xl text-gray-600 leading-relaxed font-medium italic underline decoration-gray-100 decoration-8 underline-offset-[-2px]">
            "Building a digital twin of technician wisdom for the Great Lakes state."
          </p>
          <div className="space-y-6">
            <p className="text-gray-600 leading-relaxed font-medium">
              Using <strong>IBM Granite-3-8b-instruct</strong>, ForgeMemory processes unstructured natural language from noisy environments. It extracts critical technical entities: 
              Machine IDs, Symptoms, Root Causes, and Tool Requirements.
            </p>
            <p className="text-gray-600 leading-relaxed font-medium">
              Our <strong>Multimodal RAG</strong> architecture stores machine sound signatures alongside text, allowing diagnostic search by both description and acoustic pattern.
            </p>
          </div>
        </div>
      </section>

      {/* Capabilities / Use Cases */}
      <section className="space-y-16 py-12">
        <div className="text-center space-y-4">
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-green-50 text-green-700 rounded-full text-xs font-black uppercase tracking-widest">
            <Activity className="w-4 h-4" /> Impact
          </div>
          <h2 className="text-4xl md:text-5xl font-black text-gray-900">Keeping Michigan Moving</h2>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[
            { 
              icon: Factory, 
              color: "bg-blue-50 text-blue-600", 
              title: "Press Plant Logs", 
              desc: "Automate manual log entry with voice-to-structured data, built for high-noise floor environments." 
            },
            { 
              icon: GraduationCap, 
              color: "bg-purple-50 text-purple-600", 
              title: "Rapid Training", 
              desc: "Give new hires a mentor in their pocket. 24/7 access to tribal knowledge from retirees." 
            },
            { 
              icon: ShieldAlert, 
              color: "bg-orange-50 text-orange-600", 
              title: "Safety Compliance", 
              desc: "Instantly capture hazards to generate OSHA-ready reports and safety alerts." 
            },
            { 
              icon: Activity, 
              color: "bg-green-50 text-green-600", 
              title: "Acoustic Diagnosis", 
              desc: "Diagnose mechanical failures by comparing machine sounds to past Michigan-wide records." 
            }
          ].map((item, i) => (
            <div key={i} className="bg-white p-8 rounded-[2.5rem] border border-gray-100 shadow-sm hover:-translate-y-2 transition-all duration-300">
              <div className={`w-12 h-12 ${item.color} rounded-xl flex items-center justify-center mb-6`}>
                <item.icon className="w-6 h-6" />
              </div>
              <h4 className="text-xl font-black text-gray-900 mb-3">{item.title}</h4>
              <p className="text-gray-500 text-sm leading-relaxed font-medium">{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Footer CTA */}
      <footer className="bg-primary-600 rounded-[4rem] p-16 md:p-24 text-center text-white space-y-12 shadow-2xl shadow-primary-200 relative overflow-hidden">
        <div className="absolute top-0 left-0 w-full h-full bg-[url('https://www.transparenttextures.com/patterns/cubes.png')] opacity-10" />
        <div className="relative z-10 space-y-8">
          <h2 className="text-5xl md:text-6xl font-black leading-tight">
            Stop Knowledge Leaking <br/>From Our Factories
          </h2>
          <p className="text-primary-100 text-xl max-w-2xl mx-auto font-medium leading-relaxed">
            Michigan has the workers. Michigan has the machines. ForgeMemory makes sure the expertise stays with both.
          </p>
          <div className="pt-8 flex flex-col sm:flex-row gap-4 justify-center">
            <Link 
              to="/capture" 
              className="inline-flex items-center gap-3 px-12 py-5 bg-white text-primary-600 rounded-2xl font-black text-xl hover:scale-105 transition-all shadow-xl active:scale-95"
            >
              Start Recording <ArrowRight className="w-6 h-6" />
            </Link>
            <Link 
              to="/knowledge" 
              className="inline-flex items-center gap-3 px-12 py-5 bg-primary-700 text-white rounded-2xl font-black text-xl hover:bg-primary-800 transition-all active:scale-95"
            >
              Explore Library
            </Link>
          </div>
          <div className="pt-12 text-primary-200 text-sm font-bold uppercase tracking-[0.3em]">
            Powered by IBM Granite · Built for Hack Michigan 2026
          </div>
        </div>
      </footer>
    </div>
  )
}

export default HomePage
