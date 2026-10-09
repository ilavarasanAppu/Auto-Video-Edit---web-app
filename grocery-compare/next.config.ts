import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  images: {
    remotePatterns: [
      {
        protocol: 'https',
        hostname: 'cdn.grofers.com',
      },
      {
        protocol: 'https',
        hostname: 'cdn.zepto.co.in',
      },
      {
        protocol: 'https',
        hostname: 'instamart-media-assets.swiggy.com',
      },
    ],
  },
};

export default nextConfig;
