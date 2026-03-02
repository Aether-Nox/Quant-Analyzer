'use client';

import { useEffect, useState, useRef } from 'react';
import dynamic from 'next/dynamic';
import type { GlobeMethods } from 'react-globe.gl';


// Dynamically import Globe to prevent Next.js Server-Side Rendering crashes
const Globe = dynamic(() => import('react-globe.gl'), { ssr: false });

export default function WebGLGlobe() {
  const [arcsData, setArcsData] = useState([]);
  const globeEl = useRef<GlobeMethods | undefined>(undefined);

  useEffect(() => {
    // Simulated live trade routes (e.g., India to US, US to Europe)
    // In production, this data streams from your Rust WebSocket (ws://localhost:8765)
    const routes = [
      { startLat: 20.5937, startLng: 78.9629, endLat: 40.7128, endLng: -74.0060, color: '#10b981' }, // NSE to NYSE
      { startLat: 40.7128, startLng: -74.0060, endLat: 51.5074, endLng: -0.1278, color: '#3b82f6' },  // NYSE to LSE
    ];
    setArcsData(routes as any);

    // Auto-rotate the globe to look like a live terminal
    if (globeEl.current) {
      (globeEl.current as any).controls().autoRotate = true;
      (globeEl.current as any).controls().autoRotateSpeed = 0.5;
    }
  }, []);

  return (
    <div className="w-full h-[400px] flex items-center justify-center bg-slate-950 overflow-hidden rounded-xl border border-slate-800">
      <Globe
        ref={globeEl}
        globeImageUrl="//unpkg.com/three-globe/example/img/earth-dark.jpg"
        arcsData={arcsData}
        arcStartLat={(d: any) => d.startLat}
        arcStartLng={(d: any) => d.startLng}
        arcEndLat={(d: any) => d.endLat}
        arcEndLng={(d: any) => d.endLng}
        arcColor={(d: any) => d.color}
        arcDashLength={0.4}
        arcDashGap={0.2}
        arcDashAnimateTime={1500}
        backgroundColor="#020617" // tailwind slate-950
        width={600}
        height={400}
      />
    </div>
  );
}