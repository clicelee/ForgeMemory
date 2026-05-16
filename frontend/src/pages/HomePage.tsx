import { Link } from 'react-router-dom'
import { 
  Mic, MessageSquare, Database, ArrowRight, ShieldAlert, Zap, 
  Factory, BrainCircuit, Activity, GraduationCap, Clock, TrendingDown,
  Wrench, CheckCircle, Search, Cpu, MapPin
} from 'lucide-react'

const HomePage = () => {
  return (
    <div className="space-y-32 pb-32">
      {/* Hero Section */}
      <section className="bg-[#004a32] text-white py-24 px-4 overflow-hidden relative">
        <div className="absolute top-0 right-0 w-1/3 h-full opacity-10 pointer-events-none">
           <svg viewBox="0 0 100 100" className="w-full h-full fill-white">
              <path d="M0,0 L100,0 L100,100 L0,100 Z" />
           </svg>
        </div>
        
        <div className="max-w-6xl mx-auto grid lg:grid-cols-2 gap-16 items-center relative z-10">
          <div className="space-y-8 animate-fade-in">
            <div className="inline-flex items-center gap-2 px-3 py-1 bg-white/10 text-white rounded-full text-[10px] font-bold uppercase tracking-widest border border-white/20">
              <MapPin className="w-3 h-3" /> Michigan's Manufacturing Ally
            </div>
            <h1 className="text-6xl md:text-7xl font-serif font-semibold leading-tight tracking-tight">
              The smartest way to <br/>
              <span className="italic text-[#d6c7b1]">capture expertise.</span>
            </h1>
            <p className="text-xl text-primary-100 max-w-xl font-light leading-relaxed">
              Don't let 30 years of industrial wisdom walk out the door. ForgeMemory turns shop-floor tacit knowledge into your plant's most valuable asset.
            </p>
            <div className="flex flex-wrap gap-4 pt-4">
              <Link to="/capture" className="px-8 py-4 bg-[#d6c7b1] text-[#004a32] rounded-full font-bold text-lg hover:bg-white transition-all shadow-xl">
                Get Started
              </Link>
              <Link to="/assistant" className="px-8 py-4 border border-white/30 text-white rounded-full font-bold text-lg hover:bg-white/10 transition-all">
                See How it Works
              </Link>
            </div>
          </div>
          
          <div className="hidden lg:block relative">
             <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-[2rem] p-8 shadow-2xl">
                <div className="space-y-6">
                   <div className="flex gap-4 items-start bg-white/10 p-4 rounded-xl border border-white/10">
                      <div className="w-10 h-10 rounded-full bg-[#d6c7b1] flex items-center justify-center shrink-0">
                         <Mic className="w-5 h-5 text-[#004a32]" />
                      </div>
                      <div>
                         <div className="text-xs font-bold uppercase tracking-widest text-[#d6c7b1] mb-1">Acoustic Signature Captured</div>
                         <div className="text-sm font-medium">"Bearing vibration detected on Press A3. Frequency: 4.2kHz."</div>
                      </div>
                   </div>
                   <div className="flex gap-4 items-start bg-white/10 p-4 rounded-xl border border-white/10 ml-8">
                      <div className="w-10 h-10 rounded-full bg-green-500 flex items-center justify-center shrink-0">
                         <Zap className="w-5 h-5 text-white" />
                      </div>
                      <div>
                         <div className="text-xs font-bold uppercase tracking-widest text-green-400 mb-1">IBM Granite Analysis</div>
                         <div className="text-sm font-medium">"Identified as 'Bearing Wear' based on Bob's 2024 fix notes."</div>
                      </div>
                   </div>
                </div>
             </div>
          </div>
        </div>
      </section>

      {/* Trust & Legacy Section */}
      <section className="max-w-6xl mx-auto px-4 grid lg:grid-cols-3 gap-12">
        <div className="space-y-4">
          <div className="w-12 h-12 bg-primary-100 text-primary-500 rounded-lg flex items-center justify-center">
            <Factory className="w-6 h-6" />
          </div>
          <h3 className="text-2xl font-serif font-bold text-gray-900">Built for Michigan</h3>
          <p className="text-gray-600 leading-relaxed font-light">Specifically engineered for Detroit press plants, Flint suppliers, and the Great Lakes manufacturing backbone.</p>
        </div>
        <div className="space-y-4">
          <div className="w-12 h-12 bg-primary-100 text-primary-500 rounded-lg flex items-center justify-center">
            <ShieldAlert className="w-6 h-6" />
          </div>
          <h3 className="text-2xl font-serif font-bold text-gray-900">Institutional Safety</h3>
          <p className="text-gray-600 leading-relaxed font-light">Reduce human error by 23% by putting a veteran's mentorship in every new hire's pocket.</p>
        </div>
        <div className="space-y-4">
          <div className="w-12 h-12 bg-primary-100 text-primary-500 rounded-lg flex items-center justify-center">
            <BrainCircuit className="w-6 h-6" />
          </div>
          <h3 className="text-2xl font-serif font-bold text-gray-900">Powered by Granite</h3>
          <p className="text-gray-600 leading-relaxed font-light">Enterprise-grade AI by IBM watsonx, ensuring your proprietary shop-floor data remains private and secure.</p>
        </div>
      </section>

      {/* The Crisis - More Elegant Style */}
      <section className="bg-white py-32 border-y border-gray-100">
        <div className="max-w-6xl mx-auto px-4 text-center space-y-16">
          <div className="max-w-3xl mx-auto space-y-6">
            <h2 className="text-5xl font-serif font-medium text-gray-900 leading-tight">
              Michigan is losing <span className="italic">40% of its technical memory</span> within 5 years.
            </h2>
            <p className="text-lg text-gray-500 font-light">
              As the heart of American manufacturing ages out, tribal knowledge is leaking from our plants. 
              We're not just building an app; we're building a digital twin of technician wisdom.
            </p>
          </div>
          
          <div className="grid md:grid-cols-4 gap-8">
            {[
              { val: "60%", label: "Skilled Workers Over 55" },
              { val: "$92B", label: "Annual Downtime Loss" },
              { val: "90%", label: "Wisdom is Unstructured" },
              { val: "3x", label: "Faster Onboarding" }
            ].map((stat, i) => (
              <div key={i} className="space-y-2">
                <div className="text-5xl font-serif font-bold text-primary-500">{stat.val}</div>
                <div className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">{stat.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer CTA - Dark and Sophisticated */}
      <footer className="max-w-6xl mx-auto px-4 pb-24">
        <div className="bg-[#004a32] rounded-[2rem] p-16 text-center space-y-8 shadow-2xl">
          <h2 className="text-5xl font-serif text-white leading-tight">
            Ready to secure your <br/>
            plant's expertise?
          </h2>
          <p className="text-[#d6c7b1] text-lg max-w-xl mx-auto font-light">
            Start capturing the expert tacit knowledge that keeps your machines running. Deploy in your facility today.
          </p>
          <div className="flex justify-center gap-6 pt-6">
            <Link to="/capture" className="px-12 py-5 bg-[#d6c7b1] text-[#004a32] rounded-full font-bold text-xl hover:bg-white transition-all">
              Capture Now
            </Link>
          </div>
          <div className="pt-12 text-white/30 text-[10px] font-bold uppercase tracking-[0.4em]">
            ForgeMemory &middot; IBM Watsonx &middot; Hack Michigan 2026
          </div>
        </div>
      </footer>
    </div>
  )
}

export default HomePage
