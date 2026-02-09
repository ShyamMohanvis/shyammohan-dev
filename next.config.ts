import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: 'export',
  images: {
    unoptimized: true,
  },
  basePath: '/shyammohan-dev',
  assetPrefix: '/shyammohan-dev',
};

export default nextConfig;
