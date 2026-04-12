'use client'

import Link from 'next/link'
import { useMemo } from 'react'

import type { AnalysisItem } from '@/lib/api'

import { D3Chart } from './d3-chart'
import { chartRowsToDatums, chartSubtitle } from './chart-utils'

type ChartCardProps = {
  analysis: AnalysisItem & { rows?: Array<Record<string, string | number | boolean | null>> }
  compact?: boolean
}

function chartKindLabel(kind?: string) {
  if (kind === 'metric') return '指标'
  if (kind === 'pie') return '占比'
  if (kind === 'line') return '趋势'
  if (kind === 'bar') return '对比'
  return '图表'
}

export function ChartCard({ analysis, compact = false }: ChartCardProps) {
  const rows = analysis.rows || []
  const chartKind = analysis.chartKind || 'bar'

  const datums = useMemo(() => chartRowsToDatums(rows, chartKind), [chartKind, rows])
  const subtitle = chartSubtitle(chartKind, rows)

  return (
    <Link aria-label={`查看 ${analysis.title} 详情`} className="chart-card-link" href={`/analyses/${analysis.slug}`}>
      <article className="chart-card" data-compact={compact ? 'true' : 'false'}>
        <div className="chart-card-head">
          <div>
            <h3 className="chart-title">{analysis.title}</h3>
          </div>
          <span className="pill" data-tone="blue">
            {chartKindLabel(analysis.chartKind)}
          </span>
        </div>
        {analysis.summary ? <p className="chart-caption">{analysis.summary}</p> : null}
        <D3Chart
          datums={datums}
          kind={chartKind === 'metric' ? 'metric' : chartKind === 'pie' ? 'pie' : chartKind === 'line' ? 'line' : 'bar'}
          metricLabel={analysis.title}
          subtitle={subtitle}
          title={analysis.title}
        />
      </article>
    </Link>
  )
}
