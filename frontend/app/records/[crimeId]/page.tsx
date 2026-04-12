import Link from 'next/link'
import { notFound } from 'next/navigation'

import { Shell } from '@/components/shell'
import { SectionCard } from '@/components/section-card'
import { formatRows, getRecordDetail, getRecordImages } from '@/lib/api'

type RecordDetailPageProps = {
  params: Promise<{ crimeId: string }>
}

export default async function RecordDetailPage({ params }: RecordDetailPageProps) {
  const { crimeId } = await params
  const numericCrimeId = Number(crimeId)

  if (!Number.isInteger(numericCrimeId) || numericCrimeId <= 0) {
    notFound()
  }

  const result = await getRecordDetail(numericCrimeId)
  if (!result.ok) {
    notFound()
  }

  const record = result.data
  const imagesResult = await getRecordImages(numericCrimeId)
  const images = imagesResult.ok ? imagesResult.data.images : []
  const imageStatus = imagesResult.ok ? imagesResult.data.status : 'empty'
  const detailItems = [
    { label: '案件编号', value: record.crimeId ? formatRows(record.crimeId) : '—' },
    { label: '案号', value: record.caseNumber || '—' },
    { label: '发生时间', value: record.incidentTimestamp || '—' },
    { label: 'IUCR', value: record.iucr || '—' },
    { label: 'FBI Code', value: record.fbiCode || '—' },
    { label: '年份', value: typeof record.year === 'number' ? formatRows(record.year) : '—' },
    { label: 'Beat', value: typeof record.beat === 'number' ? formatRows(record.beat) : '—' },
    { label: 'District', value: typeof record.district === 'number' ? formatRows(record.district) : '—' },
    { label: 'Ward', value: typeof record.ward === 'number' ? formatRows(record.ward) : '—' },
    { label: '社区区域', value: typeof record.communityArea === 'number' ? formatRows(record.communityArea) : '—' },
    { label: '是否逮捕', value: record.arrest === null ? '—' : record.arrest ? '已逮捕' : '未逮捕' },
    { label: '家庭相关', value: record.domestic === null ? '—' : record.domestic ? '是' : '否' },
    { label: '更新时间', value: record.updatedOn || '—' },
    {
      label: '经纬度',
      value:
        typeof record.latitude === 'number' && typeof record.longitude === 'number'
          ? `${record.latitude}, ${record.longitude}`
          : '—'
    }
  ]

  const originalItems = [
    { label: '英文类型', value: record.primaryTypeEn || '—' },
    { label: '英文描述', value: record.crimeDescriptionEn || '—' },
    { label: '英文地点', value: record.locationDescriptionEn || '—' },
    { label: '英文街段', value: record.blockEn || '—' }
  ]

  return (
    <Shell>
      <main>
        <SectionCard title={record.primaryType || '案件详情'} description={record.formattedSummary || record.summary}>
          <div className="detail-page-stack">
            <div className="detail-section">
              <div className="detail-header">
                <div>
                  <h2 className="detail-title">{record.primaryType || '未分类案件'}</h2>
                  <p className="detail-summary">{record.formattedSummary || record.summary}</p>
                </div>
                <div className="pill-row">
                  <span className="pill" data-tone="accent">
                    {record.arrest ? '已逮捕' : '未逮捕'}
                  </span>
                  <span className="pill">{record.domestic ? '家庭相关' : '非家庭相关'}</span>
                </div>
              </div>

              <div className="pill-row section compact-row">
                {record.locationDescription ? <span className="pill">{record.locationDescription}</span> : null}
                {record.block ? <span className="pill">{record.block}</span> : null}
              </div>

              <ul className="detail-list section compact-list">
                {detailItems.map((field) => (
                  <li className="detail-item" key={field.label}>
                    <span className="label">{field.label}</span>
                    <span className="value">{field.value}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="detail-section">
              <div className="detail-header">
                <div>
                  <h3 className="subsection-title">补充图片</h3>
                  <p className="detail-summary">
                    {imageStatus === 'ok'
                      ? '当前展示的是根据案件坐标生成的芝加哥定位地图。'
                      : imageStatus === 'fallback'
                        ? '该案件缺少坐标，当前展示芝加哥中心区域地图作为近似回退。'
                        : '当前还没有可展示的补充图片。'}
                  </p>
                </div>
              </div>
              {images.length ? (
                <div className="record-image-grid section compact-row">
                  {images.map((image) => (
                    <article className="record-image-card" key={`${image.sourceType}-${image.imageUrl}`}>
                      <div className="record-image-frame">
                        <img alt={image.title || record.primaryType || '案件补充图片'} className="record-image" src={image.imageUrl} />
                      </div>
                      <div className="record-image-copy">
                        <h4 className="record-image-title">{image.title || '补充图片'}</h4>
                        <p className="record-image-caption">{image.caption}</p>
                        <div className="pill-row">
                          <span className="pill">{image.sourceName}</span>
                          <span className="pill">{image.sourceType}</span>
                          {image.isFallback ? <span className="pill">中心回退</span> : <span className="pill">坐标定位</span>}
                        </div>
                        {image.sourceUrl ? (
                          <a className="button-ghost record-image-link" href={image.sourceUrl} rel="noreferrer" target="_blank">
                            打开来源
                          </a>
                        ) : null}
                      </div>
                    </article>
                  ))}
                </div>
              ) : (
                <div className="empty-card section compact-row">
                  <p className="section-copy">还没有为这条案件抓到可展示图片。</p>
                </div>
              )}
            </div>

            <div className="detail-section">
              <h3 className="subsection-title">原始英文字段</h3>
              <ul className="detail-list section compact-list">
                {originalItems.map((field) => (
                  <li className="detail-item" key={field.label}>
                    <span className="label">{field.label}</span>
                    <span className="value">{field.value}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="detail-actions-row">
              <Link className="button-secondary" href="/explore">
                返回搜索结果
              </Link>
              <Link className="button-ghost" href="/">
                回到首页
              </Link>
            </div>
          </div>
        </SectionCard>
      </main>
    </Shell>
  )
}
