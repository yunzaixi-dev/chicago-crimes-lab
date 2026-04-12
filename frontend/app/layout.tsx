import type { Metadata } from 'next'
import type { ReactNode } from 'react'

import { InteractiveDotField } from '@/components/interactive-dot-field'

import './globals.css'

export const metadata: Metadata = {
  title: '芝加哥犯罪数据实验 | 数据库应用实践课程交付',
  description: '面向《数据库应用实践》课程实验的芝加哥犯罪数据交付前端，提供暖白风格的搜索入口与核心分析图表。'
}

export const dynamic = 'force-dynamic'

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="zh-CN" suppressHydrationWarning>
      <body>
        <InteractiveDotField />
        {children}
      </body>
    </html>
  )
}
