'use client';

import { useEffect, useState, useRef } from 'react';

export default function GlobalQuantTerminal() {
  const [status, setStatus] = useState('DISCONNECTED');
  const [balance, setBalance] = useState(500.00); // Your initial ₹500
  const logRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // Connects to the Rust WebSocket server (You will need to add a WS server to your Rust code to broadcast ZMQ signals)
    const ws = new WebSocket('ws://localhost:8765');
    
    ws.onopen = () => setStatus('LIVE: LISTENING FOR IPC SIGNALS');
    ws.onclose = () => setStatus('DISCONNECTED');

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      // Update UI instantaneously 
      if (data.type === 'EXECUTION') {
        setBalance(prev => prev + data.profit);
        
        if (logRef.current) {
          const entry = document.createElement('div');
          entry.className = 'py-1 border-b border-slate-800 text-emerald-400 font-mono text-sm';
          entry.innerText = `[${new Date().toISOString()}] EXEC: ${data.action} | TICKER ID: ${data.symbol_id} | PNL: ₹${data.profit.toFixed(2)}`;
          logRef.current.prepend(entry);
        }
      }
    };

    return () => ws.close();
  }, []);

  return (
    <main className="min-h-screen bg-slate-950 text-white p-8">
      <header className="flex justify-between items-center mb-8 border-b border-slate-800 pb-4">
        <div>
          <h1 className="text-3xl font-bold text-emerald-400">ZeroMQ Execution Terminal</h1>
          <p className="text-xs text-slate-500 mt-1 font-mono uppercase tracking-widest">{status}</p>
        </div>
        <div className="text-right">
          <p className="text-slate-400 text-sm">Live Capital Wallet (INR)</p>
          <p className="text-4xl font-mono font-bold text-white">₹{balance.toFixed(2)}</p>
        </div>
      </header>

      <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 h-[600px] overflow-hidden flex flex-col">
        <h3 className="text-slate-400 text-sm mb-4 border-b border-slate-800 pb-2">High-Frequency Execution Log</h3>
        <div ref={logRef} className="flex-1 overflow-y-auto" />
      </div>
    </main>
  );
}