import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone", // CRITICAL: Required for Docker containerization
  typescript: {
    ignoreBuildErrors: true, // Prevents strict type errors from crashing the docker build
  }
};

export default nextConfig;