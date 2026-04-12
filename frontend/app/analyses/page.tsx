import Link from 'next/link'

import { AnalysisCard } from '@/components/analysis-card'
import { Shell } from '@/components/shell'
import { SectionCard } from '@/components/section-card'
import { getAnalyses, getSummary, markdownToParagraphs } from '@/lib/api'

export default async function AnalysesPage() {
  const [analysesResult, summaryResult] = await Promise.all([getAnalyses(), getSummary()])
  const analyses = analysesResult.ok ? analysesResult.data : []
  const summary = summaryResult.ok ? summaryResult.data : null
  const summaryParagraphs = markdownToParagraphs(summary?.summaryMarkdown)

  return (
    <Shell>
      <main>
        <SectionCard
          description={summaryParagraphs[0] || '分析目录仅保留课程交付真正需要的条目，避免页面滑向一般性仪表盘。'}
          title="分析目录"
        >
          <div className="content-grid">
            {analyses.length > 0 ? analyses.map((analysis) => <AnalysisCard analysis={analysis} key={analysis.slug} />) : null}
            {analyses.length === 0 ? (
              <div className="empty-card">
                <h3 className="section-title">分析元数据暂不可用</h3>
                <p className="section-copy">即使服务暂时离线，前端仍能保持稳定的课程交付结构。</p>
                <Link className="button-secondary" href="/">
                  返回首页
                </Link>
              </div>
            ) : null}
          </div>
        </SectionCard>
      </main>
    </Shell>
  )
}
