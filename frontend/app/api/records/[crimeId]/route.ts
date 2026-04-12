import { NextRequest, NextResponse } from 'next/server'

const apiBaseUrl =
  process.env.CHICAGO_CRIMES_API_BASE_URL ||
  process.env.CHICAGO_CRIMES_API_PUBLIC_BASE_URL ||
  'http://127.0.0.1:8100'

type RouteContext = {
  params: Promise<{ crimeId: string }>
}

export async function GET(_request: NextRequest, context: RouteContext) {
  const { crimeId } = await context.params
  const response = await fetch(`${apiBaseUrl}/api/v1/records/${encodeURIComponent(crimeId)}`, {
    cache: 'no-store',
    headers: { accept: 'application/json' }
  })

  const body = await response.text()
  return new NextResponse(body, {
    status: response.status,
    headers: { 'content-type': 'application/json; charset=utf-8' }
  })
}
