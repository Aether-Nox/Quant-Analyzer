// src/components/saas/CompetitorMatrix.tsx
'use client';

import { Card, Title, Text, BarChart, BadgeDelta, Flex, Metric, Grid } from '@tremor/react';

// Mock data representing the LLM's automated output
const competitorData = [
  { name: 'SaaS Platform A', 'Price Premium': 120, 'Feature Density': 85, 'Sentiment': -10 },
  { name: 'SaaS Platform B', 'Price Premium': 90, 'Feature Density': 95, 'Sentiment': 45 },
  { name: 'SaaS Platform C', 'Price Premium': 150, 'Feature Density': 60, 'Sentiment': -30 },
];

export default function CompetitorMatrix() {
  return (
    <div className="space-y-6">
      <Card className="bg-slate-900 border-slate-800 ring-0">
        <Flex alignItems="start">
          <div>
            <Title className="text-white">Alpha Opportunity Detected</Title>
            <Text className="text-slate-400">Automated LLM Market Gap Synthesis</Text>
          </div>
          <BadgeDelta deltaType="moderateIncrease">High Conviction</BadgeDelta>
        </Flex>
        <Metric className="text-emerald-400 mt-4">Platform B is underpriced.</Metric>
        <p className="mt-4 text-slate-300 text-sm leading-relaxed">
          The AI analysis engine reveals that Platform B offers <strong>12% more features</strong> than the market average, 
          yet maintains a <strong>45% positive sentiment</strong> regarding their API rate limits. Platform C is engaging in 
          aggressive premium skimming but suffers from severe negative sentiment (-30) on customer support.
        </p>
      </Card>

      <Grid numItemsSm={1} numItemsLg={2} className="gap-6">
        <Card className="bg-slate-900 border-slate-800 ring-0">
          <Title className="text-white">Pricing vs. Feature Density</Title>
          <BarChart
            className="mt-6 h-72"
            data={competitorData}
            index="name"
            categories={['Price Premium', 'Feature Density']}
            colors={['rose', 'emerald']}
            yAxisWidth={48}
          />
        </Card>

        <Card className="bg-slate-900 border-slate-800 ring-0 flex items-center justify-center flex-col">
          <Title className="text-white w-full text-left mb-4">Live Radar Execution</Title>
          <div className="animate-pulse w-32 h-32 rounded-full border-4 border-blue-500/30 flex items-center justify-center relative">
            <div className="w-24 h-24 rounded-full border-4 border-blue-500/50" />
            <div className="absolute w-full h-[2px] bg-blue-500/50 rotate-45" />
            <div className="absolute w-[2px] h-full bg-blue-500/50" />
          </div>
          <Text className="text-slate-500 mt-6 font-mono text-xs text-center">
            Awaiting realtime telemetry from Python Web Scraper...
          </Text>
        </Card>
      </Grid>
    </div>
  );
}