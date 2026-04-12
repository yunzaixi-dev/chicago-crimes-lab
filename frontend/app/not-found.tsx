import Link from 'next/link'

import { Shell } from '@/components/shell'

export default function NotFound() {
  return (
    <Shell>
      <main>
        <section className="content-card section">
          <span className="eyebrow">404</span>
          <h1 className="hero-title">页面未找到。</h1>
          <p className="hero-copy">你打开的路由不在当前课程交付前端中。建议返回首页、分析目录或搜索结果页继续查看。</p>
          <div className="hero-actions">
            <Link className="button" href="/">
              返回首页
            </Link>
            <Link className="button-secondary" href="/analyses">
              打开分析目录
            </Link>
            <Link className="button-secondary" href="/explore">
              打开搜索结果页
            </Link>
          </div>
        </section>
      </main>
    </Shell>
  )
}
