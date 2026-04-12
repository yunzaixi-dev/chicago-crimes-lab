import Link from 'next/link'

import { ChartCard } from '@/components/chart-card'
import { Shell } from '@/components/shell'
import { SectionCard } from '@/components/section-card'
import { getAnalysisDetail, getAnalyses, type AnalysisDetail } from '@/lib/api'

type DetailPageProps = {
  params: Promise<{ slug: string }>
}

export async function generateStaticParams() {
  const result = await getAnalyses()
  if (!result.ok) {
    return []
  }

  return result.data.map((item) => ({ slug: item.slug }))
}

export default async function AnalysisDetailPage({ params }: DetailPageProps) {
  const { slug } = await params
  const result = await getAnalysisDetail(slug)

  const analysis: AnalysisDetail = result.ok
    ? result.data
    : {
        slug,
        title: '分析暂不可用',
        summary: result.error.message,
        chartKind: 'fallback',
        rows: []
      }

  const rows = analysis.rows || []
  const previewFields = [
    { name: '标识', value: analysis.slug },
    { name: '图表类型', value: analysis.chartKind || '无' },
    { name: '返回行数', value: String(analysis.rowCount ?? rows.length) },
    { name: 'SQL 文件', value: analysis.sqlFile || '无' }
  ]

  const keyFindings = rows.slice(0, 5).map((row) =>
    Object.entries(row)
      .slice(0, 3)
      .map(([key, value]) => `${key}: ${value ?? '—'}`)
      .join(' · ')
  )

  return (
    <Shell>
      <main>
        <SectionCard description={analysis.summary} title={analysis.title}>
          <div className="layout-split">
            <div className="content-grid">
              <div className="detail-section">
                <div className="detail-header">
                  <div>
                    <h2 className="detail-title">{analysis.title}</h2>
                    <p className="detail-summary">{analysis.summary || '所选分析的详细结果。'}</p>
                  </div>
                </div>
                <div className="pill-row section compact-row">
                  <span className="pill">详情页</span>
                  {analysis.chartKind ? <span className="pill" data-tone="accent">{analysis.chartKind}</span> : null}
                </div>
                {previewFields.length ? (
                  <ul className="detail-list section compact-list">
                    {previewFields.map((field: { name: string; value: string }) => (
                      <li className="detail-item" key={field.name}>
                        <span className="label">{field.name}</span>
                        <span className="value">{field.value}</span>
                      </li>
                    ))}
                  </ul>
                ) : null}
                {keyFindings.length ? (
                  <ul className="timeline-list section compact-list">
                    {keyFindings.map((finding: string, index: number) => (
                      <li key={finding}>
                        <span className="timeline-label">发现 {index + 1}</span>
                        <span className="timeline-value">{finding}</span>
                      </li>
                    ))}
                  </ul>
                ) : null}
              </div>
              {analysis.sqlFile ? (
                <div className="content-section content-section-inline">
                  <h3 className="subsection-title">对应 SQL</h3>
                  <pre className="sql-code-block">
                    <code>{analysis.sqlFile}</code>
                  </pre>
                </div>
              ) : null}
            </div>
            <div className="content-grid">
              {analysis ? <ChartCard analysis={analysis} /> : null}
              <Link className="button-secondary" href="/analyses">
                返回分析目录
              </Link>
            </div>
          </div>
        </SectionCard>
      </main>
    </Shell>
  )
}
