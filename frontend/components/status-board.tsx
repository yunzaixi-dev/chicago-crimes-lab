import { formatRange, formatRows, type DatasetStatus, type HealthzResponse } from '@/lib/api'

type StatusBoardProps = {
  health: HealthzResponse | null
  dataset: DatasetStatus | null
}

export function StatusBoard({ health, dataset }: StatusBoardProps) {
  return (
    <section className="status-board">
      <div className="status-header">
        <div>
          <h2 className="status-title">系统状态</h2>
        </div>
      </div>
      <div className="status-grid">
        <div className="status-chip">
          <span className="label">API</span>
          <span className="value">{health?.ok || health?.status === 'ok' ? '可用' : '不可用'}</span>
        </div>
        <div className="status-chip">
          <span className="label">数据行数</span>
          <span className="value">{formatRows(dataset?.rowCount)}</span>
        </div>
        <div className="status-chip">
          <span className="label">年份区间</span>
          <span className="value">{formatRange(dataset?.minYear, dataset?.maxYear)}</span>
        </div>
      </div>
      <div className="status-banner">
        {dataset ? `${dataset.tableName} 已接入。` : health?.service || '当前数据暂不可用。'}
      </div>
    </section>
  )
}
