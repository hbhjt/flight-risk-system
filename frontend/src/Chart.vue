<script setup>
import { onMounted, onBeforeUnmount, watch, ref } from 'vue'
import echarts from './charts.js'
const props = defineProps({ option: Object, label: String, preserveGeo: Boolean })
const emit = defineEmits(['select'])
const root = ref(null)
let chart, observer
onMounted(() => {
  chart = echarts.init(root.value, null, { renderer: 'canvas' })
  chart.setOption(props.option, true)
  chart.on('click', p => emit('select', p))
  observer = new ResizeObserver(() => chart?.resize())
  observer.observe(root.value)
})
function resetView() { chart?.setOption(props.option, true) }
defineExpose({ resetView })
watch(() => props.option, option => {
  if (!chart) return
  const view = props.preserveGeo && chart.getOption().geo?.[0]
  chart.setOption(view ? { ...option, geo: { ...option.geo, center: view.center, zoom: view.zoom } } : option, true)
})
onBeforeUnmount(() => { observer?.disconnect(); chart?.dispose() })
</script>
<template><div ref="root" class="chart" role="img" :aria-label="label"></div></template>
