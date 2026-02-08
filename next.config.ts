import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: 'export',
  images: {
    unoptimized: true,
  },
  basePath: '/personal_portfolio',
  assetPrefix: '/personal_portfolio',
};

export default nextConfig;
