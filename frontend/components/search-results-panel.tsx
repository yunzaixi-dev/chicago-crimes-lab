'use client'

import Link from 'next/link'
import { useEffect, useMemo, useRef, useState } from 'react'

import { formatRows, type SearchHit, type SearchResponse } from '@/lib/api'

type SearchResultsPanelProps = {
  query: string
}

type SearchState = {
  loading: boolean
  loadingMore: boolean
  error: string | null
  data: SearchResponse
}

const PAGE_SIZE = 20

const emptyResponse: SearchResponse = {
  query: '',
  limit: PAGE_SIZE,
  offset: 0,
  hasMore: false,
  hits: []
}

function SearchResultCard({ hit }: { hit: SearchHit }) {
  const matchedFields = Array.isArray(hit.matchedFields) ? hit.matchedFields : []
  const mapImageUrl = typeof hit.crimeId === 'number' ? `/api/records/${hit.crimeId}/map` : null

  const content = (
    <article className="analysis-card search-result-card">
      {mapImageUrl ? (
        <div className="search-result-visual">
          <div className="search-result-map-frame">
            <img
              alt={hit.block || hit.primaryType || '案件坐标地图'}
              className="search-result-map"
              loading="lazy"
              src={mapImageUrl}
            />
          </div>
          <div className="search-result-visual-overlay">
            <span className="pill" data-tone="blue">
              案件定位图
            </span>
            {hit.locationDescription ? <span className="pill">{hit.locationDescription}</span> : null}
          </div>
        </div>
      ) : null}
      <div className="analysis-header">
        <div>
          <h3 className="analysis-title">{hit.primaryType || '未分类案件'}</h3>
          <div className="analysis-meta">
            案件 #{hit.crimeId ?? '—'} · 案号 {hit.caseNumber ?? '—'}
          </div>
        </div>
        <span className="pill" data-tone="accent">
          {hit.arrest ? '已逮捕' : '未逮捕'}
        </span>
      </div>
      <p className="analysis-summary">{hit.formattedSummary || hit.summary}</p>
      {matchedFields.length ? (
        <div className="pill-row search-match-row">
          <span className="pill" data-tone="blue">
            命中字段
          </span>
          {matchedFields.map((field) => (
            <span className="pill" key={field}>
              {field}
            </span>
          ))}
        </div>
      ) : null}
      <div className="pill-row">
        {hit.incidentTimestamp ? <span className="pill">{hit.incidentTimestamp}</span> : null}
        {hit.locationDescription ? <span className="pill">{hit.locationDescription}</span> : null}
        {hit.domestic !== null ? (
          <span className="pill">{hit.domestic ? '家庭相关' : '非家庭相关'}</span>
        ) : null}
        {typeof hit.beat === 'number' ? <span className="pill">Beat {formatRows(hit.beat)}</span> : null}
        {typeof hit.district === 'number' ? (
          <span className="pill">District {formatRows(hit.district)}</span>
        ) : null}
      </div>
      <div className="analysis-chart-meta">
        <span className="chart-meta-note">{hit.block || '无街段信息'}</span>
        {typeof hit.communityArea === 'number' ? (
          <span className="chart-meta-note">社区 {formatRows(hit.communityArea)}</span>
        ) : null}
      </div>
    </article>
  )

  if (typeof hit.crimeId !== 'number') {
    return content
  }

  return (
    <Link className="analysis-card-link search-result-link" href={`/records/${hit.crimeId}`}>
      {content}
    </Link>
  )
}

export function SearchResultsPanel({ query }: SearchResultsPanelProps) {
  const normalizedQuery = query.trim()
  const sentinelRef = useRef<HTMLDivElement | null>(null)
  const requestRef = useRef(0)
  const [state, setState] = useState<SearchState>({
    loading: false,
    loadingMore: false,
    error: null,
    data: normalizedQuery ? emptyResponse : emptyResponse
  })

  const hits = state.data.hits
  const hasMore = state.data.hasMore

  useEffect(() => {
    requestRef.current += 1
    const requestId = requestRef.current

    if (!normalizedQuery) {
      setState({
        loading: false,
        loadingMore: false,
        error: null,
        data: emptyResponse
      })
      return
    }

    const controller = new AbortController()
    setState({
      loading: true,
      loadingMore: false,
      error: null,
      data: { ...emptyResponse, query: normalizedQuery }
    })

    const run = async () => {
      try {
        const params = new URLSearchParams({
          q: normalizedQuery,
          limit: String(PAGE_SIZE),
          offset: '0'
        })
        const response = await fetch(`/api/search?${params.toString()}`, {
          signal: controller.signal,
          cache: 'no-store',
          headers: { accept: 'application/json' }
        })

        if (!response.ok) {
          setState({
            loading: false,
            loadingMore: false,
            error: `搜索暂时不可用：${response.status} ${response.statusText}`,
            data: { ...emptyResponse, query: normalizedQuery }
          })
          return
        }

        const data = (await response.json()) as SearchResponse
        const normalizedData: SearchResponse = {
          ...data,
          hits: Array.isArray(data.hits)
            ? data.hits.map((hit) => ({
                ...hit,
                matchedFields: Array.isArray(hit.matchedFields) ? hit.matchedFields : []
              }))
            : []
        }
        if (requestRef.current !== requestId) {
          return
        }
        setState({ loading: false, loadingMore: false, error: null, data: normalizedData })
      } catch (error) {
        if ((error as Error).name === 'AbortError') {
          return
        }

        if (requestRef.current !== requestId) {
          return
        }

        setState({
          loading: false,
          loadingMore: false,
          error: `搜索暂时不可用：${error instanceof Error ? error.message : '未知错误'}`,
          data: { ...emptyResponse, query: normalizedQuery }
        })
      }
    }

    void run()

    return () => controller.abort()
  }, [normalizedQuery])

  useEffect(() => {
    if (!normalizedQuery || !hasMore || state.loading || state.loadingMore) {
      return
    }

    const node = sentinelRef.current
    if (!node) {
      return
    }

    const observer = new IntersectionObserver(
      (entries) => {
        const [entry] = entries
        if (!entry?.isIntersecting) {
          return
        }

        observer.unobserve(entry.target)
        const controller = new AbortController()
        setState((current) => ({ ...current, loadingMore: true, error: null }))

        const run = async () => {
          try {
            const params = new URLSearchParams({
              q: normalizedQuery,
              limit: String(PAGE_SIZE),
              offset: String(hits.length)
            })
            const response = await fetch(`/api/search?${params.toString()}`, {
              signal: controller.signal,
              cache: 'no-store',
              headers: { accept: 'application/json' }
            })

            if (!response.ok) {
              setState((current) => ({
                ...current,
                loadingMore: false,
                error: `加载下一页失败：${response.status} ${response.statusText}`
              }))
              return
            }

            const nextPage = (await response.json()) as SearchResponse
            const normalizedNextPage: SearchResponse = {
              ...nextPage,
              hits: Array.isArray(nextPage.hits)
                ? nextPage.hits.map((hit) => ({
                    ...hit,
                    matchedFields: Array.isArray(hit.matchedFields) ? hit.matchedFields : []
                  }))
                : []
            }
            setState((current) => ({
              ...current,
              loadingMore: false,
              data: {
                ...normalizedNextPage,
                hits: [...current.data.hits, ...normalizedNextPage.hits]
              }
            }))
          } catch (error) {
            if ((error as Error).name === 'AbortError') {
              return
            }

            setState((current) => ({
              ...current,
              loadingMore: false,
              error: `加载下一页失败：${error instanceof Error ? error.message : '未知错误'}`
            }))
          }
        }

        void run()
      },
      { rootMargin: '320px 0px' }
    )

    observer.observe(node)
    return () => observer.disconnect()
  }, [hasMore, hits.length, normalizedQuery, state.loading, state.loadingMore])

  const resultMeta = useMemo(() => {
    if (!normalizedQuery) {
      return null
    }

    if (state.loading && !hits.length) {
      return '正在搜索...'
    }

    return `已加载 ${formatRows(hits.length)} 条${hasMore ? '，继续下滑会自动加载更多' : ''}`
  }, [normalizedQuery, state.loading, hits.length, hasMore])

  return (
    <>
      {normalizedQuery ? (
        <div className="search-results-meta">
          <span className="pill">{normalizedQuery}</span>
          {resultMeta ? (
            <span className="pill" data-tone="blue">
              {resultMeta}
            </span>
          ) : null}
        </div>
      ) : null}

      {state.error ? <p className="section-copy">{state.error}</p> : null}

      {state.loading && !hits.length ? (
        <div className="empty-card">
          <h3 className="section-title">正在搜索</h3>
          <p className="section-copy">页面已经打开，先返回前 20 条结果，后续会继续按需加载。</p>
        </div>
      ) : null}

      {!state.loading && hits.length ? (
        <div className="analysis-list search-results-list">
          {hits.map((hit) => (
            <SearchResultCard hit={hit} key={hit.id} />
          ))}
        </div>
      ) : null}

      {!state.loading && !state.error && !hits.length && normalizedQuery ? (
        <div className="empty-card">
          <h3 className="section-title">没有找到直接匹配</h3>
          <p className="section-copy">试试更短或更直接的中文关键词，比如 `盗窃`、`住宅`、`家庭相关`、`手枪`、`北 STATE 街`。</p>
        </div>
      ) : null}

      {!normalizedQuery ? (
        <div className="empty-card">
          <h3 className="section-title">还没有搜索内容</h3>
          <p className="section-copy">回到首页输入关键词后，这里会只显示对应的结果卡片。</p>
        </div>
      ) : null}

      {normalizedQuery && hits.length ? <div className="search-load-sentinel" ref={sentinelRef} /> : null}

      {state.loadingMore ? (
        <div className="search-loading-more">
          <span className="pill" data-tone="blue">
            正在加载下一页...
          </span>
        </div>
      ) : null}

      {normalizedQuery && hits.length && !hasMore && !state.loadingMore ? (
        <p className="search-results-end">已经到底了，没有更多结果。</p>
      ) : null}
    </>
  )
}
