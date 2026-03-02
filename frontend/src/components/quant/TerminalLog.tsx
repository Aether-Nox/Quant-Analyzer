'use client';

import { useEffect, useRef } from 'react';

interface LogEntry {
  timestamp: string;
  action: string;
  symbol: string;
  price: number;
  message?: string;
}

interface TerminalLogProps {
  logs: LogEntry[];
}

export default function TerminalLog({ logs }: TerminalLogProps) {
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new logs arrive
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [logs]);

  return (
    <div className="bg-slate-950 border border-slate-800 rounded-xl p-4 h-[400px] flex flex-col font-mono text-sm shadow-inner shadow-black/50">
      <div className="border-b border-slate-800 pb-2 mb-2 flex justify-between text-slate-500 text-xs uppercase tracking-widest">
        <span>Execution Stream</span>
        <span>ZeroMQ IPC</span>
      </div>
      
      <div ref={scrollRef} className="flex-1 overflow-y-auto space-y-1 pr-2 custom-scrollbar">
        {logs.length === 0 ? (
          <div className="text-slate-600 animate-pulse">Waiting for ML signals...</div>
        ) : (
          logs.map((log, i) => (
            <div key={i} className="flex items-start gap-3 hover:bg-slate-900/50 p-1 rounded transition-colors">
              <span className="text-slate-500 shrink-0">[{log.timestamp}]</span>
              <span className={log.action === 'BUY' ? 'text-emerald-400 font-bold' : log.action === 'SELL' ? 'text-rose-400 font-bold' : 'text-blue-400 font-bold'}>
                {log.action}
              </span>
              <span className="text-slate-300 shrink-0">{log.symbol}</span>
              <span className="text-slate-400">@ ₹{log.price.toFixed(2)}</span>
              {log.message && <span className="text-slate-500 italic ml-2">- {log.message}</span>}
            </div>
          ))
        )}
      </div>
    </div>
  );
}