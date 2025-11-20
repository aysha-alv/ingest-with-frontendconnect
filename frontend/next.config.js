/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  output: 'standalone',
  env: {
    API_URL: process.env.API_URL || 'https://exueed-api-794803318556.us-central1.run.app',
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || process.env.API_URL || 'https://exueed-api-794803318556.us-central1.run.app',
  },
  // Ensure environment variables are available at build time
  publicRuntimeConfig: {
    API_URL: process.env.NEXT_PUBLIC_API_URL || process.env.API_URL || 'https://exueed-api-794803318556.us-central1.run.app',
  },
}

module.exports = nextConfig

