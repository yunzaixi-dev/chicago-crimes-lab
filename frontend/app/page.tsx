import { Shell } from '@/components/shell'
import { ChartCard } from '@/components/chart-card'
import { SearchBox } from '@/components/search-box'
import { getAnalyses, getAnalysisDetail } from '@/lib/api'

export default async function HomePage() {
  const analysesResult = await getAnalyses()
  const analyses = analysesResult.ok ? analysesResult.data : []
  const detailedAnalyses = await Promise.all(
    analyses.map(async (analysis) => {
      const detailResult = await getAnalysisDetail(analysis.slug)
      return detailResult.ok ? detailResult.data : analysis
    })
  )

  return (
    <Shell>
      <main>
        <section className="home-search-panel home-search-panel-dotted">
          <div className="home-search-shell">
            <h1 className="home-search-title">搜索芝加哥犯罪数据</h1>
            <div className="home-search-copy">
              <p>前端基于 Next.js (Node.js/TypeScript/React/D3.js), 后端基于 Python FastAPI , 数据库为 PostgreSQL , 模糊搜索功能基于 Meilisearch , 为了方便测试模糊搜索功能, 特别将原表中英文字段作翻译处理. 为简化运维加强可复现性, 本项目使用 Docker Compose 部署, Nextjs/MeiliSearch WebUI/PGAdmin 均使用 Caddy 统一入口路径 ,使用 uv 管理 Python 虚拟环境, CDN 使用 Cloudflare.</p>
              <p className="home-search-tools">
                调试入口:
                {' '}
                <a className="home-search-tool-link" href="/tools/meilisearch" target="_blank" rel="noreferrer">
                  Meilisearch WebUI
                </a>
                {' '}
                与
                {' '}
                <a className="home-search-tool-link" href="/tools/pgadmin/login" target="_blank" rel="noreferrer">
                  pgAdmin WebUI
                </a>
                。
              </p>
            </div>
            <div className="home-search-box">
              <SearchBox initialQuery="" />
            </div>
          </div>
        </section>

        <section className="home-gallery section">
          <div className="waterfall-grid">
            {detailedAnalyses.map((analysis) => (
              <div className="waterfall-item" key={analysis.slug}>
                <ChartCard analysis={analysis} />
              </div>
            ))}
          </div>
          {!detailedAnalyses.length ? (
            <div className="empty-card">
              <h3 className="section-title">图表暂不可用</h3>
              <p className="section-copy">当前无法加载分析图表。</p>
            </div>
          ) : null}
        </section>
      </main>
    </Shell>
  )
}
