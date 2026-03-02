'use client';

import { Card, Metric, Text, Flex, BadgeDelta, Grid } from '@tremor/react';

interface MetricsProps {
  balance: number;
  initialCapital: number;
  activeTrades: number;
}

export default function ProfitMetrics({ balance, initialCapital, activeTrades }: MetricsProps) {
  const pnl = balance - initialCapital;
  const pnlPercentage = (pnl / initialCapital) * 100;
  
  // Determine if we are up or down for the Tremor Badge
  const deltaType = pnl >= 0 ? "moderateIncrease" : "moderateDecrease";

  return (
    <Grid numItemsSm={1} numItemsLg={3} className="gap-6 mb-6">
      <Card className="bg-slate-900 border-slate-800 ring-0">
        <Text className="text-slate-400">Total Simulated Equity</Text>
        <Metric className="text-white">₹{balance.toFixed(2)}</Metric>
      </Card>
      
      <Card className="bg-slate-900 border-slate-800 ring-0">
        <Flex alignItems="start">
          <div>
            <Text className="text-slate-400">Net Profit / Loss</Text>
            <Metric className={pnl >= 0 ? "text-emerald-400" : "text-rose-500"}>
              {pnl >= 0 ? "+" : ""}₹{pnl.toFixed(2)}
            </Metric>
          </div>
          <BadgeDelta deltaType={deltaType}>{pnlPercentage.toFixed(2)}%</BadgeDelta>
        </Flex>
      </Card>

      <Card className="bg-slate-900 border-slate-800 ring-0 flex items-center justify-between">
        <div>
          <Text className="text-slate-400">Active ZMQ Trades</Text>
          <Metric className="text-blue-400">{activeTrades}</Metric>
        </div>
        <div className="h-10 w-10 rounded-full border-2 border-blue-500/30 flex items-center justify-center animate-pulse">
          <div className="h-4 w-4 bg-blue-500 rounded-full" />
        </div>
      </Card>
    </Grid>
  );
}