import type { EChartsOption } from 'echarts'
import { SERIES_COLORS } from '#shared/utils/compare'
import { formatDate } from '#shared/utils/format'
import type { TrendPoint } from '#shared/utils/historyStats'
import { labels } from './labels'
import { base, escape, valueAxis, type ChartInk, type Format } from './chartOptions'

const COLOR = SERIES_COLORS[0]
const OWN_COLOR = SERIES_COLORS[1]

// The hovered run: which one, its commit, when, how it ended, and the value.
function tooltip(ink: ChartInk, point: TrendPoint, metric: string, format: Format, color: string): string {
  const value = `${point.estimated ? '≈ ' : ''}${format(point.value ?? 0)}`
  return `<div style="font-weight:600">${escape(point.task)}</div><div>${escape(point.message)}</div>`
    + `<div style="color:${ink.muted};margin-bottom:6px">${formatDate(point.date)} · ${point.short} · ${escape(point.status)}</div>`
    + `<div style="display:flex;gap:10px;align-items:center"><span style="width:10px;height:10px;border-radius:50%;background:${color}"></span>`
    + `<span style="flex:1">${escape(metric)}</span><b>${value}</b></div>`
    + `<div style="color:${ink.muted};margin-top:6px;font-size:11px">${escape(labels.history.trendClick)}</div>`
}

const runTooltip = (ink: ChartInk, points: TrendPoint[], metric: string, format: Format, color: (p: TrendPoint) => string, pointer: 'line' | 'shadow'): EChartsOption['tooltip'] => ({
  ...base(ink).tooltip,
  trigger: 'axis',
  axisPointer: pointer === 'line' ? { type: 'line', lineStyle: { color: ink.axis } } : { type: 'shadow', shadowStyle: { color: ink.grid } },
  formatter: (params) => {
    const first = (Array.isArray(params) ? params[0] : params) as { dataIndex?: number } | undefined
    const point = points[first?.dataIndex ?? -1]
    return point ? tooltip(ink, point, metric, format, color(point)) : ''
  },
})

const runAxis = (ink: ChartInk, points: TrendPoint[], boundaryGap: boolean): EChartsOption['xAxis'] => ({
  type: 'category',
  data: points.map(p => p.label),
  boundaryGap,
  axisLabel: { color: ink.muted, hideOverlap: true },
  axisLine: { lineStyle: { color: ink.axis } },
  axisTick: { show: false },
})

/** Every run as a bar, oldest first; the color tells a benchmark from an own thesis, the tooltip names the run. */
export function runBars(ink: ChartInk, points: TrendPoint[], metric: string, format: Format): EChartsOption {
  const series = [
    { name: labels.history.series.benchmarks, own: false, color: COLOR },
    { name: labels.history.series.own, own: true, color: OWN_COLOR },
  ].filter(s => points.some(p => p.own === s.own))
  return {
    ...base(ink),
    legend: { ...base(ink).legend, show: series.length > 1 },
    grid: { top: 32, right: 24, bottom: 8, left: 8, containLabel: true },
    tooltip: runTooltip(ink, points, metric, format, p => (p.own ? OWN_COLOR : COLOR), 'shadow'),
    xAxis: runAxis(ink, points, true),
    yAxis: valueAxis(ink, format),
    series: series.map(s => ({
      type: 'bar',
      name: s.name,
      // One slot per run: the other series leaves it empty.
      data: points.map(p => (p.own === s.own ? p.value : null)),
      stack: 'runs',
      color: s.color,
      barMaxWidth: 24,
      barCategoryGap: '20%',
      itemStyle: { borderRadius: [4, 4, 0, 0] },
      cursor: 'pointer',
    })),
  }
}

/** One task's value across commits, oldest first: a 2px line with points, a crosshair and a tooltip per commit. */
export function trendLine(ink: ChartInk, points: TrendPoint[], metric: string, format: Format): EChartsOption {
  return {
    ...base(ink),
    legend: { show: false },
    grid: { top: 16, right: 24, bottom: 8, left: 8, containLabel: true },
    tooltip: runTooltip(ink, points, metric, format, () => COLOR, 'line'),
    xAxis: runAxis(ink, points, false),
    yAxis: valueAxis(ink, format),
    series: [{
      type: 'line',
      name: metric,
      data: points.map(p => p.value),
      color: COLOR,
      lineStyle: { width: 2 },
      symbol: 'circle',
      symbolSize: 8,
      showSymbol: points.length <= 30,
      itemStyle: { borderColor: ink.tooltip, borderWidth: 2 },
      emphasis: { scale: 1.6 },
      areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: `${COLOR}55` }, { offset: 1, color: `${COLOR}00` }] } },
      cursor: 'pointer',
    }],
  }
}
