import { NextRequest, NextResponse } from 'next/server'

const apiBaseUrl =
  process.env.CHICAGO_CRIMES_API_BASE_URL ||
  process.env.CHICAGO_CRIMES_API_PUBLIC_BASE_URL ||
  'http://127.0.0.1:8100'

export async function GET(request: NextRequest) {
  const searchParams = request.nextUrl.searchParams
  const q = searchParams.get('q') || ''
  const limit = searchParams.get('limit') || '20'
  const offset = searchParams.get('offset') || '0'

  const response = await fetch(
    `${apiBaseUrl}/api/v1/search?${new URLSearchParams({ q, limit, offset }).toString()}`,
    {
      cache: 'no-store',
      headers: { accept: 'application/json' }
    }
  )

  const body = await response.text()
  return new NextResponse(body, {
    status: response.status,
    headers: { 'content-type': 'application/json; charset=utf-8' }
  })
}
