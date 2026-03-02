'use client';

import { useState } from 'react';
import { Title, TextInput, Button, Card } from '@tremor/react';
import CompetitorMatrix from '@/components/saas/CompetitorMatrix';

export default function SaasTerminal() {
  const [url, setUrl] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const runAnalysis = async () => {
    setIsAnalyzing(true);
    try {
      // Calls the Python FastAPI server to trigger the Playwright scraper
      const res = await fetch('http://localhost:8000/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target_url: url })
      });
      const data = await res.json();
      console.log("LLM Output:", data);
    } catch (error) {
      console.error("Analysis Failed:", error);
    }
    setIsAnalyzing(false);
  };

  return (
    <main className="min-h-screen bg-slate-950 p-8 text-white">
      <header className="mb-10">
        <h1 className="text-4xl font-extrabold text-blue-400 mb-2">Fundamental SaaS Analyzer</h1>
        <p className="text-slate-400">Automated Playwright ingestion and Gemini 2.5 Pro Matrix Extraction.</p>
      </header>

      <Card className="bg-slate-900 border-slate-800 ring-0 mb-8 flex gap-4">
        <TextInput 
          placeholder="https://competitor-saas.com/pricing" 
          className="flex-1"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
        />
        <Button 
          onClick={runAnalysis} 
          loading={isAnalyzing}
          className="bg-blue-600 hover:bg-blue-500 border-0"
        >
          Execute Analysis
        </Button>
      </Card>

      {/* The Tremor Matrix we built earlier */}
      <CompetitorMatrix />
    </main>
  );
}