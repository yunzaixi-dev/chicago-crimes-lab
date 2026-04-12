import { fileURLToPath } from 'node:url'

const rootDir = fileURLToPath(new URL('.', import.meta.url))

/** @type {import('next').NextConfig} */
const nextConfig = {
  allowedDevOrigins: ['http://127.0.0.1:3001', 'http://localhost:3001'],
  distDir: '.next-build',
  output: 'standalone',
  turbopack: {
    root: rootDir
  }
}

export default nextConfig
