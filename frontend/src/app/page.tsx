import Link from 'next/link';

export default function Home() {
  return (
    <main className="min-h-screen bg-slate-950 text-slate-50 flex flex-col items-center justify-center p-10 font-sans">
      <div className="max-w-4xl text-center space-y-8">
        <h1 className="text-6xl font-extrabold tracking-tighter bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-emerald-400">
          The Bridge Architecture
        </h1>
        <p className="text-xl text-slate-400">
          Select your execution environment.
        </p>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-12">
          {/* Routing to the SaaS AI Backend */}
          <Link href="/saas-terminal" className="block group">
            <div className="p-8 border border-slate-800 rounded-xl bg-slate-900 hover:bg-slate-800 transition-all cursor-pointer h-full">
              <div className="w-4 h-4 rounded-full bg-blue-500 mb-4 group-hover:animate-pulse" />
              <h2 className="text-2xl font-bold mb-2">Fundamental SaaS AI</h2>
              <p className="text-slate-500 text-sm">Batch-processed LLM extraction and Aspect-Based Sentiment Analysis for market gap detection.</p>
            </div>
          </Link>

          {/* Routing to the Rust HFT Backend */}
          <Link href="/global-quant" className="block group">
            <div className="p-8 border border-slate-800 rounded-xl bg-slate-900 hover:bg-slate-800 transition-all cursor-pointer h-full">
              <div className="w-4 h-4 rounded-full bg-emerald-500 mb-4 group-hover:animate-pulse" />
              <h2 className="text-2xl font-bold mb-2">Live Quant Execution</h2>
              <p className="text-slate-500 text-sm">Ultra-low latency ZMQ Inter-Process Communication and live broker API execution.</p>
            </div>
          </Link>
        </div>
      </div>
    </main>
  );
}