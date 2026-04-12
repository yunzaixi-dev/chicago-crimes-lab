'use client'

import * as d3 from 'd3'
import { useEffect, useId, useMemo, useRef, useState } from 'react'

import type { ChartDatum } from './chart-utils'
import { formatDatumValue } from './chart-utils'

type D3ChartProps = {
  kind: 'bar' | 'line' | 'pie' | 'metric'
  title: string
  subtitle?: string
  datums: ChartDatum[]
  metricLabel?: string
}

type TooltipState = {
  visible: boolean
  label: string
  value: string
  x: number
  y: number
}

const baseMargin = { top: 18, right: 18, bottom: 24, left: 18 }
const axisLabelLineLimit = 2
const axisLabelWrapThreshold = 8

function isWideCharacter(char: string) {
  return (char.codePointAt(0) ?? 0) > 255
}

function measureLabelUnits(content: string) {
  return Array.from(content).reduce((total, char) => total + (isWideCharacter(char) ? 1.8 : 1), 0)
}

function splitLabelIntoLines(content: string, targetLength: number) {
  const trimmed = content.trim()
  if (!trimmed) {
    return []
  }

  const breakBySeparator = (() => {
    const separators = ['/', '-', ':', '（', '(', '，', '、', ' '] as const
    for (const separator of separators) {
      const index = trimmed.indexOf(separator)
      if (index > 0 && index < trimmed.length - 1) {
        const left = trimmed.slice(0, index + 1).trim()
        const right = trimmed.slice(index + 1).trim()
        if (left && right) {
          return [left, right]
        }
      }
    }
    return null
  })()

  if (breakBySeparator) {
    return breakBySeparator
  }

  const normalizedTarget = Math.max(4, targetLength)
  let accumulatedUnits = 0
  let breakIndex = -1

  for (let index = 0; index < trimmed.length; index += 1) {
    accumulatedUnits += isWideCharacter(trimmed[index] ?? '') ? 1.8 : 1
    if (accumulatedUnits >= normalizedTarget) {
      breakIndex = index + 1
      break
    }
  }

  if (breakIndex <= 0 || breakIndex >= trimmed.length) {
    breakIndex = Math.max(1, Math.ceil(trimmed.length / 2))
  }

  return [trimmed.slice(0, breakIndex).trim(), trimmed.slice(breakIndex).trim()].filter(Boolean)
}

function wrapAxisText(selection: d3.Selection<SVGTextElement, string, SVGGElement, unknown>, width: number) {
  selection.each(function wrapLabel() {
    const text = d3.select(this)
    const content = text.text()
    if (!content.trim()) {
      return
    }

    const visualLength = measureLabelUnits(content)
    const targetLength = Math.max(4, Math.min(axisLabelWrapThreshold, Math.floor(width / 14)))
    const lines = visualLength > axisLabelWrapThreshold ? splitLabelIntoLines(content, targetLength) : [content.trim()]

    text.text(null)
    text.attr('dy', null).attr('y', 14)
    const visibleLines = lines.slice(0, axisLabelLineLimit)
    visibleLines.forEach((line, index) => {
      text
        .append('tspan')
        .attr('x', 0)
        .attr('dy', index === 0 ? '0' : '1.1em')
        .text(index === axisLabelLineLimit - 1 && lines.length > axisLabelLineLimit ? `${line}…` : line)
    })
  })
}

export function D3Chart({ kind, title, subtitle, datums, metricLabel }: D3ChartProps) {
  const svgRef = useRef<SVGSVGElement | null>(null)
  const wrapperRef = useRef<HTMLDivElement | null>(null)
  const tooltipId = useId()
  const [tooltip, setTooltip] = useState<TooltipState>({ visible: false, label: '', value: '', x: 0, y: 0 })
  const [size, setSize] = useState({ width: 0, height: 0 })

  const chartDatums = useMemo(() => datums.slice(0, 12), [datums])
  const dataMax = Math.max(1, d3.max(chartDatums, (datum: ChartDatum) => datum.value) ?? 1)

  useEffect(() => {
    if (!wrapperRef.current) {
      return
    }

    const element = wrapperRef.current
    const resizeObserver = new ResizeObserver((entries) => {
      const entry = entries[0]
      if (!entry) {
        return
      }

      const measuredWidth = entry.contentRect.width || element.getBoundingClientRect().width || element.clientWidth
      const nextWidth = Math.max(260, Math.round(measuredWidth))
      const nextHeight = kind === 'metric' ? 200 : Math.max(220, Math.round(nextWidth * 0.62))
      setSize({ width: nextWidth, height: nextHeight })
    })

    resizeObserver.observe(element)
    const initialWidth = element.getBoundingClientRect().width || element.clientWidth
    if (initialWidth > 0) {
      const nextWidth = Math.max(260, Math.round(initialWidth))
      const nextHeight = kind === 'metric' ? 200 : Math.max(220, Math.round(nextWidth * 0.62))
      setSize({ width: nextWidth, height: nextHeight })
    }
    return () => resizeObserver.disconnect()
  }, [kind])

  useEffect(() => {
    const svg = svgRef.current
    if (!svg || !size.width || !size.height) {
      return
    }

    const yTickValues = d3.scaleLinear().domain([0, dataMax]).nice().ticks(4)
    const longestYTick = Math.max(...yTickValues.map((value) => formatDatumValue(Number(value)).length), 1)
    const longestLabel = Math.max(...chartDatums.map((datum) => datum.label.length), 1)
    const xLabelLines = Math.min(axisLabelLineLimit, Math.max(1, Math.ceil(longestLabel / 12)))
    const margin = {
      top: baseMargin.top,
      right: baseMargin.right,
      left: Math.max(56, longestYTick * 9 + 18),
      bottom: kind === 'bar' || kind === 'line' ? Math.max(60, xLabelLines * 18 + 24) : baseMargin.bottom,
    }
    const innerWidth = size.width - margin.left - margin.right
    const innerHeight = size.height - margin.top - margin.bottom
    const root = d3.select(svg)
    root.selectAll('*').remove()
    root.attr('viewBox', `0 0 ${size.width} ${size.height}`)

    const frame = root.append('g').attr('transform', `translate(${margin.left},${margin.top})`)
    const background = frame.append('g').attr('class', 'chart-grid-layer')
    const plot = frame.append('g').attr('class', 'chart-plot-layer')

    if (!chartDatums.length) {
      frame
        .append('text')
        .attr('x', innerWidth / 2)
        .attr('y', innerHeight / 2)
        .attr('text-anchor', 'middle')
        .attr('class', 'chart-empty-text')
        .text('暂无可绘制数据')
      return
    }

    if (kind === 'metric') {
      const primary = chartDatums[0]
      frame
        .append('text')
        .attr('x', innerWidth / 2)
        .attr('y', innerHeight / 2 - 8)
        .attr('text-anchor', 'middle')
        .attr('class', 'chart-metric-value')
        .style('font-size', `${Math.max(28, Math.min(52, innerWidth / 5))}px`)
        .style('font-weight', 700)
        .text(formatDatumValue(primary.value))

      frame
        .append('text')
        .attr('x', innerWidth / 2)
        .attr('y', innerHeight / 2 + 24)
        .attr('text-anchor', 'middle')
        .attr('class', 'chart-metric-label')
        .text(metricLabel || primary.label)
      return
    }

    if (kind === 'pie') {
      const radius = Math.min(innerWidth, innerHeight) / 2 - 12
      const pieRoot = plot.attr('transform', `translate(${innerWidth / 2},${innerHeight / 2})`)
      const pie = d3.pie<ChartDatum>().sort(null).value((datum: ChartDatum) => Math.max(datum.value, 0))
      const arc = d3.arc<d3.PieArcDatum<ChartDatum>>().innerRadius(radius * 0.44).outerRadius(radius)
      const outerArc = d3.arc<d3.PieArcDatum<ChartDatum>>().innerRadius(radius * 1.08).outerRadius(radius * 1.08)
      const color = d3.scaleOrdinal<string, string>(d3.schemeTableau10)
      const arcs = pie(chartDatums)

      pieRoot
        .selectAll('path')
        .data(arcs)
        .enter()
        .append('path')
        .attr('d', arc)
        .attr('fill', (_: d3.PieArcDatum<ChartDatum>, index: number) => color(String(index)))
        .attr('class', 'chart-slice')
        .on('mousemove', (event: MouseEvent, datum: d3.PieArcDatum<ChartDatum>) => {
          setTooltip({
            visible: true,
            label: datum.data.label,
            value: formatDatumValue(datum.data.value),
            x: event.offsetX + 14,
            y: event.offsetY + 14
          })
        })
        .on('mouseleave', () => setTooltip((current) => ({ ...current, visible: false })))

      pieRoot
        .selectAll('polyline')
        .data(arcs)
        .enter()
        .append('polyline')
        .attr('points', (datum: d3.PieArcDatum<ChartDatum>) => {
          const centroid = arc.centroid(datum)
          const outer = outerArc.centroid(datum)
          return [centroid, outer].map((point) => point.join(',')).join(' ')
        })
        .attr('class', 'chart-guideline')

      pieRoot
        .selectAll('text')
        .data(arcs)
        .enter()
        .append('text')
        .attr('transform', (datum: d3.PieArcDatum<ChartDatum>) => `translate(${outerArc.centroid(datum)})`)
        .attr('dy', '0.35em')
        .attr('text-anchor', (datum: d3.PieArcDatum<ChartDatum>) => ((datum.startAngle + datum.endAngle) / 2 > Math.PI ? 'end' : 'start'))
        .attr('class', 'chart-slice-label')
        .text((datum: d3.PieArcDatum<ChartDatum>) => datum.data.label)
      return
    }

    const x = d3.scaleBand<string>().domain(chartDatums.map((datum) => datum.label)).range([0, innerWidth]).padding(kind === 'bar' ? 0.22 : 0.1)
    const y = d3.scaleLinear().domain([0, dataMax]).nice().range([innerHeight, 0])

    background
      .append('g')
      .attr('class', 'chart-y-grid')
      .call(d3.axisLeft(y).ticks(4).tickSize(-innerWidth).tickFormat(() => ''))

    const xAxis = plot.append('g').attr('transform', `translate(0,${innerHeight})`).call(d3.axisBottom(x).tickSizeOuter(0))
    xAxis.selectAll<SVGTextElement, string>('.tick text').call(wrapAxisText, Math.max(x.bandwidth() + 8, 56))

    plot
      .append('g')
      .call(d3.axisLeft(y).ticks(4).tickFormat((value: d3.NumberValue) => formatDatumValue(Number(value))))
      .selectAll('.tick text')
      .attr('dx', '-0.2em')

    if (kind === 'line') {
      const line = d3
        .line<ChartDatum>()
        .x((datum: ChartDatum) => (x(datum.label) ?? 0) + x.bandwidth() / 2)
        .y((datum: ChartDatum) => y(datum.value))
        .curve(d3.curveMonotoneX)

      plot
        .append('path')
        .datum(chartDatums)
        .attr('d', line)
        .attr('class', 'chart-line-path')

      plot
        .selectAll('circle')
        .data(chartDatums)
        .enter()
        .append('circle')
        .attr('cx', (datum: ChartDatum) => (x(datum.label) ?? 0) + x.bandwidth() / 2)
        .attr('cy', (datum: ChartDatum) => y(datum.value))
        .attr('r', 4)
        .attr('class', 'chart-point')
        .on('mousemove', (event: MouseEvent, datum: ChartDatum) => {
          setTooltip({
            visible: true,
            label: datum.label,
            value: formatDatumValue(datum.value),
            x: event.offsetX + 14,
            y: event.offsetY + 14
          })
        })
        .on('mouseleave', () => setTooltip((current) => ({ ...current, visible: false })))
      return
    }

    plot
      .selectAll('rect')
      .data(chartDatums)
      .enter()
      .append('rect')
      .attr('x', (datum: ChartDatum) => x(datum.label) ?? 0)
      .attr('y', (datum: ChartDatum) => y(datum.value))
      .attr('width', x.bandwidth())
      .attr('height', (datum: ChartDatum) => innerHeight - y(datum.value))
      .attr('class', 'chart-bar')
      .on('mousemove', (event: MouseEvent, datum: ChartDatum) => {
        setTooltip({
          visible: true,
          label: datum.label,
          value: formatDatumValue(datum.value),
          x: event.offsetX + 14,
          y: event.offsetY + 14
        })
      })
      .on('mouseleave', () => setTooltip((current) => ({ ...current, visible: false })))
  }, [chartDatums, dataMax, kind, metricLabel, size.height, size.width])

  return (
    <div className="chart-frame" ref={wrapperRef}>
      <div className="chart-frame-head">
        <div>
          <h3 className="chart-frame-title">{title}</h3>
          {subtitle ? <p className="chart-frame-copy">{subtitle}</p> : null}
        </div>
      </div>
      <div className="chart-stage">
        <svg aria-label={title} className="chart-svg" ref={svgRef} role="img" />
        {tooltip.visible ? (
          <div className="chart-tooltip" id={tooltipId} style={{ left: tooltip.x, top: tooltip.y }}>
            <span className="chart-tooltip-label">{tooltip.label}</span>
            <span className="chart-tooltip-value">{tooltip.value}</span>
          </div>
        ) : null}
      </div>
    </div>
  )
}
