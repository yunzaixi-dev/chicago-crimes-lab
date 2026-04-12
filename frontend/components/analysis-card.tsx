import Link from 'next/link'

import { formatRows, type AnalysisItem } from '@/lib/api'

type AnalysisCardProps = {
  analysis: AnalysisItem
}

export function AnalysisCard({ analysis }: AnalysisCardProps) {
  return (
    <article className="analysis-card">
      <div className="analysis-header">
        <div>
          <h3 className="analysis-title">{analysis.title}</h3>
          <div className="analysis-meta">{analysis.slug}</div>
        </div>
        <Link className="button-secondary" href={`/analyses/${analysis.slug}`}>
          查看详情
        </Link>
      </div>
      {analysis.summary ? <p className="analysis-summary">{analysis.summary}</p> : null}
      <div className="pill-row">
        {typeof analysis.rowCount === 'number' ? <span className="pill">{formatRows(analysis.rowCount)} 行</span> : null}
        {analysis.chartKind ? <span className="pill" data-tone="accent">{analysis.chartKind}</span> : null}
      </div>
      <div className="analysis-chart-meta">
        <span className="chart-meta-note">查看图表与结果明细</span>
      </div>
    </article>
  )
}
