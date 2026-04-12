export type ChartRow = Record<string, string | number | boolean | null>

export type ChartDatum = {
  label: string
  value: number
  raw?: ChartRow
}

const timeKeyHints = ['year', 'month', 'day', 'weekday', 'week', 'hour', 'date', 'time', 'period']
const metricKeyHints = ['count', 'total', 'value', 'amount', 'rate', 'share', 'ratio', 'rows']
const labelKeyHints = ['type', 'name', 'category', 'label', 'slug', 'district', 'beat', 'location', 'area', 'code']

function toNumber(value: string | number | boolean | null | undefined) {
  if (typeof value === 'number') {
    return Number.isFinite(value) ? value : null
  }

  if (typeof value === 'boolean' || value == null) {
    return null
  }

  const normalized = String(value).replace(/,/g, '').trim()
  if (!normalized) {
    return null
  }

  const parsed = Number(normalized)
  return Number.isFinite(parsed) ? parsed : null
}

function scoreKey(key: string, hints: string[]) {
  return hints.some((hint) => key.includes(hint)) ? 1 : 0
}

function humanizeKey(key: string) {
  return key
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (char) => char.toUpperCase())
}

export function getPrimaryField(rows: ChartRow[], kind: string) {
  if (!rows.length) {
    return null
  }

  const keys = Object.keys(rows[0])
  if (!keys.length) {
    return null
  }

  const labeledKeys = keys.filter((key) => key !== 'chartUrl' && key !== 'chartKind')
  const byHints = labeledKeys.sort((left, right) => {
    const leftScore = scoreKey(left.toLowerCase(), labelKeyHints) + scoreKey(left.toLowerCase(), timeKeyHints) + scoreKey(left.toLowerCase(), metricKeyHints)
    const rightScore = scoreKey(right.toLowerCase(), labelKeyHints) + scoreKey(right.toLowerCase(), timeKeyHints) + scoreKey(right.toLowerCase(), metricKeyHints)
    return rightScore - leftScore
  })

  if (kind === 'metric') {
    return labeledKeys.find((key) => toNumber(rows[0][key]) !== null) || byHints[0] || null
  }

  return byHints[0] || null
}

export function chartRowsToDatums(rows: ChartRow[], kind: string) {
  if (!rows.length) {
    return [] as ChartDatum[]
  }

  const labelKey = getPrimaryField(rows, kind)
  const numericKeys = Object.keys(rows[0]).filter((key) => toNumber(rows[0][key]) !== null)

  if (kind === 'metric') {
    const metricKey = numericKeys[0]
    if (!metricKey) {
      return [] as ChartDatum[]
    }

    return rows
      .map((row) => ({
        label: humanizeKey(metricKey),
        value: toNumber(row[metricKey]) ?? 0,
        raw: row
      }))
      .filter((datum) => Number.isFinite(datum.value))
  }

  if (!labelKey) {
    return [] as ChartDatum[]
  }

  const valueKey = kind === 'metric'
    ? numericKeys[0] || labelKey
    : numericKeys.find((key) => key !== labelKey) || numericKeys[0] || labelKey

  return rows
    .map((row) => ({
      label: String(row[labelKey] ?? '—'),
      value: valueKey === labelKey ? 1 : (toNumber(row[valueKey]) ?? 0),
      raw: row
    }))
    .filter((datum) => datum.label !== '—' && Number.isFinite(datum.value))
}

export function chartSubtitle(kind: string, rows: ChartRow[]) {
  if (!rows.length) {
    return '服务端未返回可绘制数据。'
  }

  if (kind === 'line') {
    return '折线用来查看时间趋势与波峰变化。'
  }

  if (kind === 'pie') {
    return '饼图适合查看占比结构与总量分布。'
  }

  if (kind === 'metric') {
    return '指标卡保留最关键的单值总结。'
  }

  return '条形图适合比较不同类别之间的规模。'
}

export function formatDatumValue(value: number) {
  return new Intl.NumberFormat('zh-CN', { maximumFractionDigits: 2 }).format(value)
}
