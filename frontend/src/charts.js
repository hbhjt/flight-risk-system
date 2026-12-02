import * as echarts from 'echarts/core'
import {
  BarChart,
  LineChart,
  ScatterChart,
  EffectScatterChart,
  LinesChart,
  HeatmapChart
} from 'echarts/charts'
import {
  LegendComponent,
  GridComponent,
  TooltipComponent,
  GeoComponent,
  VisualMapComponent,
  AriaComponent,
  MarkLineComponent
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

echarts.use([
  BarChart,
  LineChart,
  ScatterChart,
  EffectScatterChart,
  LinesChart,
  HeatmapChart,
  LegendComponent,
  GridComponent,
  TooltipComponent,
  GeoComponent,
  VisualMapComponent,
  AriaComponent,
  MarkLineComponent,
  CanvasRenderer
])

export default echarts

// Chart and DOM colours share the CSS tokens loaded by the application shell.
const theme = getComputedStyle(document.documentElement)
const token = (key, fallback) => theme.getPropertyValue(key).trim() || fallback
export const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
export const palette = {
  axis: token('--text-muted', '#4f6480'),
  action: token('--accent', '#1d5bd6'),
  unknown: '#8494a7',
  low: token('--tone-low', '#0d8276'),
  mid: token('--tone-mid', '#b45309'),
  high: token('--tone-high', '#be123c'),
  mapLow: token('--map-low', '#34ebd2'),
  mapMid: token('--map-mid', '#fbbf24'),
  mapHigh: token('--map-high', '#fb7185')
}
export const chartBase = {
  animation: !reducedMotion,
  animationDuration: 240,
  animationDurationUpdate: 200,
  animationEasing: 'cubicOut',
  textStyle: { color: palette.axis, fontFamily: 'Inter, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif' },
  tooltip: {
    trigger: 'axis',
    confine: true,
    backgroundColor: 'rgba(10, 20, 38, 0.96)',
    borderColor: 'rgba(98, 203, 255, 0.32)',
    borderWidth: 1,
    padding: [10, 14],
    textStyle: { color: '#edf4ff', fontSize: 13, lineHeight: 20 },
    extraCssText: 'box-shadow: 0 16px 36px -8px rgba(4, 10, 24, 0.62); border-radius: 10px; backdrop-filter: blur(8px); font-variant-numeric: tabular-nums;'
  },
  grid: { left: 48, right: 20, top: 24, bottom: 28 }
}

export const chartAxis = {
  axisLine: { lineStyle: { color: '#cbd6e6' } },
  axisTick: { show: false },
  axisLabel: { color: palette.axis, fontSize: 12.5 },
  splitLine: { lineStyle: { color: '#e6edf6', type: 'dashed' } }
}
