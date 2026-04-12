import { Shell } from '@/components/shell'
import { SearchResultsPanel } from '@/components/search-results-panel'
import { SectionCard } from '@/components/section-card'

type SearchParams = Promise<{ query?: string }>

type ExplorePageProps = {
  searchParams: SearchParams
}

export default async function ExplorePage({ searchParams }: ExplorePageProps) {
  const params = await searchParams
  const query = params.query?.trim() || ''

  return (
    <Shell>
      <main>
        <section className="search-stage section">
          <div className="search-results">
            <SectionCard title="搜索结果" description={query ? '这里显示与当前中文关键词匹配的案件记录卡片。' : '请先从首页输入关键词开始搜索。'}>
              <SearchResultsPanel query={query} />
            </SectionCard>
          </div>
        </section>
      </main>
    </Shell>
  )
}
