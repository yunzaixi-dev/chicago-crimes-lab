'use client'

import { useEffect, useRef, useState, useDeferredValue, startTransition } from 'react'
import { useRouter } from 'next/navigation'

type SearchSuggestionItem = {
  type: 'category' | 'record'
  label: string
  query: string
  crimeId: number | null
  primaryType: string | null
  block: string | null
  locationDescription: string | null
}

type SearchSuggestionsResponse = {
  suggestions: SearchSuggestionItem[]
}

type SearchBoxProps = {
  initialQuery: string
}

export function SearchBox({ initialQuery }: SearchBoxProps) {
  const router = useRouter()
  const [query, setQuery] = useState(initialQuery)
  const [suggestions, setSuggestions] = useState<SearchSuggestionItem[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [isFocused, setIsFocused] = useState(false)
  const [hasFetchedSuggestions, setHasFetchedSuggestions] = useState(false)
  const deferredQuery = useDeferredValue(query)
  const rootRef = useRef<HTMLDivElement | null>(null)

  useEffect(() => {
    setQuery(initialQuery)
  }, [initialQuery])

  useEffect(() => {
    router.prefetch('/explore')
  }, [router])

  useEffect(() => {
    const handlePointerDown = (event: MouseEvent) => {
      if (!rootRef.current?.contains(event.target as Node)) {
        setIsFocused(false)
      }
    }

    document.addEventListener('mousedown', handlePointerDown)
    return () => document.removeEventListener('mousedown', handlePointerDown)
  }, [])

  useEffect(() => {
    const normalized = deferredQuery.trim()
    if (normalized.length < 2) {
      setSuggestions([])
      setIsLoading(false)
      setHasFetchedSuggestions(false)
      return
    }

    const controller = new AbortController()
    const timeoutId = window.setTimeout(async () => {
      try {
        setIsLoading(true)
        const params = new URLSearchParams({ q: normalized, limit: '8' })
        const response = await fetch(`/api/search/suggest?${params.toString()}`, {
          signal: controller.signal,
          cache: 'no-store',
          headers: { accept: 'application/json' }
        })

        if (!response.ok) {
          setSuggestions([])
          setHasFetchedSuggestions(true)
          return
        }

        const data = (await response.json()) as SearchSuggestionsResponse
        setSuggestions(data.suggestions || [])
        setHasFetchedSuggestions(true)
      } catch (error) {
        if ((error as Error).name !== 'AbortError') {
          setSuggestions([])
          setHasFetchedSuggestions(true)
        }
      } finally {
        setIsLoading(false)
      }
    }, 180)

    return () => {
      controller.abort()
      window.clearTimeout(timeoutId)
    }
  }, [deferredQuery])

  const submitQuery = (value: string) => {
    const normalized = value.trim()
    const target = normalized ? `/explore?query=${encodeURIComponent(normalized)}` : '/explore'
    setIsFocused(false)
    startTransition(() => {
      router.push(target)
    })
  }

  const openSuggestion = (item: SearchSuggestionItem) => {
    setIsFocused(false)
    if (item.type === 'record' && typeof item.crimeId === 'number') {
      startTransition(() => {
        router.push(`/records/${item.crimeId}`)
      })
      return
    }

    const nextQuery = item.query || item.label
    setQuery(nextQuery)
    submitQuery(nextQuery)
  }

  const normalizedQuery = query.trim()
  const showSuggestions = isFocused && normalizedQuery.length >= 2 && (isLoading || hasFetchedSuggestions)

  return (
    <div className="search-box" ref={rootRef}>
      <form
        className="search-form"
        onSubmit={(event) => {
          event.preventDefault()
          submitQuery(query)
        }}
      >
        <label className="search-label" htmlFor="search-query">
          搜索关键词
        </label>
        <div className="search-input-row">
          <input
            autoComplete="off"
            className="search-field"
            id="search-query"
            name="query"
            enterKeyHint="search"
            onChange={(event) => {
              setQuery(event.target.value)
              setHasFetchedSuggestions(false)
            }}
            onFocus={() => setIsFocused(true)}
            placeholder="输入中文关键词，例如 盗窃、住宅、家庭相关、手枪"
            spellCheck={false}
            type="search"
            value={query}
          />
          <button className="query-submit" type="submit">
            搜索
          </button>
        </div>
      </form>
      {showSuggestions ? (
        <div className="search-suggestions" role="listbox" aria-label="搜索建议">
          {isLoading ? <div className="search-suggestion muted">正在查找候选词...</div> : null}
          {suggestions.map((suggestion) => (
            <button
              className={`search-suggestion ${suggestion.type === 'record' ? 'search-suggestion-record' : 'search-suggestion-category'}`}
              key={`${suggestion.type}-${suggestion.crimeId ?? 'category'}-${suggestion.label}`}
              onClick={() => {
                openSuggestion(suggestion)
              }}
              type="button"
            >
              <span className="search-suggestion-topline">
                <span className="search-suggestion-kind">
                  {suggestion.type === 'category' ? '类别' : '记录'}
                </span>
                <span className="search-suggestion-title">{suggestion.label}</span>
              </span>
              {suggestion.type === 'record' ? (
                <span className="search-suggestion-meta">
                  {suggestion.primaryType || '未分类案件'}
                  {suggestion.block ? ` · ${suggestion.block}` : ''}
                  {!suggestion.block && suggestion.locationDescription ? ` · ${suggestion.locationDescription}` : ''}
                </span>
              ) : (
                <span className="search-suggestion-meta">点击后进入该类别的搜索结果</span>
              )}
            </button>
          ))}
          {!isLoading && !suggestions.length ? <div className="search-suggestion muted">没有更接近的候选词，按回车直接搜索。</div> : null}
        </div>
      ) : null}
    </div>
  )
}
