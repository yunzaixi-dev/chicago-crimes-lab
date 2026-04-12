const browserApiBaseUrl = process.env.NEXT_PUBLIC_CHICAGO_CRIMES_API_BASE_URL || ''
const serverApiBaseUrl =
  process.env.CHICAGO_CRIMES_API_BASE_URL ||
  process.env.CHICAGO_CRIMES_API_PUBLIC_BASE_URL ||
  'http://127.0.0.1:8100'

function getApiBaseUrl() {
  if (typeof window !== 'undefined') {
    return browserApiBaseUrl
  }

  return serverApiBaseUrl
}

export type FetchError = {
  message: string
  status?: number
}

export type ApiResponse<T> =
  | { ok: true; data: T }
  | { ok: false; error: FetchError }

type ApiFetchOptions = RequestInit & {
  cache?: RequestCache
}

async function apiFetch<T>(path: string, options: ApiFetchOptions = {}): Promise<ApiResponse<T>> {
  try {
    const apiBaseUrl = getApiBaseUrl()
    const headers = new Headers(options.headers)
    headers.set('accept', 'application/json')

    const response = await fetch(`${apiBaseUrl}${path}`, {
      ...options,
      cache: options.cache ?? 'no-store',
      headers
    })

    if (!response.ok) {
      return {
        ok: false,
        error: {
          message: `请求失败：${response.status} ${response.statusText}`,
          status: response.status
        }
      }
    }

    const data = (await response.json()) as T
    return { ok: true, data }
  } catch (error) {
    const message = error instanceof Error ? error.message : '未知网络错误'
    return { ok: false, error: { message } }
  }
}

export type HealthzResponse = {
  status?: string
  ok?: boolean
  service?: string
  version?: string
}

export type DatasetStatus = {
  archiveExists: boolean
  tableName: string
  rowCount: number
  minYear: number | null
  maxYear: number | null
}

export type SummaryPayload = {
  summaryMarkdown: string
  analyses: AnalysisItem[]
}

export type AnalysisItem = {
  slug: string
  title: string
  summary?: string
  chartKind?: string
  rowCount?: number
  chartPath?: string | null
  chartUrl?: string | null
}

export type AnalysisDetail = AnalysisItem & {
  sqlFile?: string
  rows?: Array<Record<string, string | number | boolean | null>>
}

export type AnalysisPresentation = AnalysisItem & {
  sqlFile?: string
  rows?: Array<Record<string, string | number | boolean | null>>
}

export type SearchHit = {
  id: string
  crimeId: number | null
  caseNumber: string | null
  incidentTimestamp: string | null
  block: string | null
  primaryType: string | null
  crimeDescription: string | null
  locationDescription: string | null
  arrest: boolean | null
  domestic: boolean | null
  beat: number | null
  district: number | null
  ward: number | null
  communityArea: number | null
  summary: string
  formattedSummary?: string
  matchedFields: string[]
}

export type SearchResponse = {
  query: string
  limit: number
  offset: number
  hasMore: boolean
  hits: SearchHit[]
}

export type RecordDetail = SearchHit & {
  iucr: string | null
  fbiCode: string | null
  year: number | null
  updatedOn: string | null
  latitude: number | null
  longitude: number | null
  blockEn: string | null
  primaryTypeEn: string | null
  crimeDescriptionEn: string | null
  locationDescriptionEn: string | null
}

export type RecordImage = {
  imageUrl: string
  sourceUrl: string | null
  sourceName: string
  sourceType: string
  title: string
  caption: string
  fetchedAt: string
  isFallback: boolean
}

export type RecordImagesResponse = {
  crimeId: number
  status: string
  images: RecordImage[]
}

export type SearchSuggestionsResponse = {
  query: string
  suggestions: SearchSuggestionItem[]
}

export type SearchSuggestionItem = {
  type: 'category' | 'record'
  label: string
  query: string
  crimeId: number | null
  primaryType: string | null
  block: string | null
  locationDescription: string | null
}

function normalizeUrl(path?: string | null) {
  if (!path) {
    return undefined
  }

  const apiBaseUrl = getApiBaseUrl()

  if (/^https?:\/\//.test(path)) {
    return path
  }

  return `${apiBaseUrl}${path}`
}

function normalizeAnalysis(item: AnalysisItem): AnalysisItem {
  return {
    ...item,
    chartUrl: normalizeUrl(item.chartUrl) ?? null
  }
}

export function markdownToHighlights(markdown?: string) {
  if (!markdown) {
    return [] as string[]
  }

  return markdown
    .split('\n')
    .map((line) => line.trim())
    .filter((line) => line.startsWith('- ') || /^\d+\.\s/.test(line))
    .map((line) => line.replace(/^[-*]\s+/, '').replace(/^\d+\.\s+/, '').trim())
    .filter(Boolean)
}

export function primaryMetricForAnalysis(slug: string) {
  const metrics: Record<string, string> = {
    '01_overall_crime_count': '总体规模',
    '02_top_primary_types': 'Top 10',
    '03_yearly_trends': '2001–2023',
    '04_monthly_trends': '月度波峰',
    '05_weekday_distribution': '周内节律',
    '06_hourly_distribution': '昼夜差异',
    '07_arrest_rate_by_primary_type': '逮捕率',
    '08_domestic_share': '家庭相关',
    '09_top_community_areas': '社区热区',
    '10_top_beats': 'Beat 维度',
    '11_top_location_descriptions': '场景分布',
    '12_fbi_code_summary': '分类汇总'
  }

  return metrics[slug] || '课程图表'
}

export function markdownToParagraphs(markdown?: string) {
  if (!markdown) {
    return [] as string[]
  }

  return markdown
    .split('\n\n')
    .map((block) => block.replace(/^#+\s+/gm, '').trim())
    .filter(Boolean)
}

export async function getHealthz() {
  return apiFetch<HealthzResponse>('/api/v1/healthz')
}

export async function getDatasetStatus() {
  return apiFetch<DatasetStatus>('/api/v1/dataset/status')
}

export async function getSummary() {
  return apiFetch<SummaryPayload>('/api/v1/summary')
}

export async function getAnalyses(): Promise<ApiResponse<AnalysisItem[]>> {
  const result = await apiFetch<AnalysisItem[]>('/api/v1/analyses')
  if (!result.ok) {
    return result
  }

  return {
    ok: true as const,
    data: result.data.map(normalizeAnalysis)
  }
}

export async function getAnalysisDetail(slug: string): Promise<ApiResponse<AnalysisDetail>> {
  const result = await apiFetch<AnalysisDetail>(`/api/v1/analyses/${encodeURIComponent(slug)}`)
  if (!result.ok) {
    return result
  }

  return {
    ok: true as const,
    data: normalizeAnalysis(result.data) as AnalysisDetail
  }
}

export async function getAnalysisPresentation(items: AnalysisItem[]): Promise<AnalysisPresentation[]> {
  if (!items.length) {
    return []
  }

  const results = await Promise.allSettled(items.map((item) => getAnalysisDetail(item.slug)))
  return items.map((item, index) => {
    const result = results[index]
    if (result.status === 'fulfilled' && result.value.ok) {
      return {
        ...item,
        ...result.value.data,
        chartUrl: result.value.data.chartUrl ?? item.chartUrl ?? null
      }
    }

    return item
  })
}

export async function getSearchResults(query: string, limit = 20, offset = 0): Promise<ApiResponse<SearchResponse>> {
  const params = new URLSearchParams({ q: query, limit: String(limit), offset: String(offset) })
  return apiFetch<SearchResponse>(`/api/v1/search?${params.toString()}`)
}

export async function getSearchSuggestions(query: string, limit = 8): Promise<ApiResponse<SearchSuggestionsResponse>> {
  const params = new URLSearchParams({ q: query, limit: String(limit) })
  return apiFetch<SearchSuggestionsResponse>(`/api/v1/search/suggest?${params.toString()}`)
}

export async function getRecordDetail(crimeId: number): Promise<ApiResponse<RecordDetail>> {
  return apiFetch<RecordDetail>(`/api/v1/records/${crimeId}`)
}

export async function getRecordImages(crimeId: number): Promise<ApiResponse<RecordImagesResponse>> {
  return apiFetch<RecordImagesResponse>(`/api/v1/records/${crimeId}/images`)
}

export function formatRows(value?: number) {
  if (typeof value !== 'number' || Number.isNaN(value)) {
    return '—'
  }

  return new Intl.NumberFormat('zh-CN').format(value)
}

export function formatRange(minYear?: number | null, maxYear?: number | null) {
  if (typeof minYear !== 'number' || typeof maxYear !== 'number') {
    return '—'
  }

  return `${minYear}–${maxYear}`
}
