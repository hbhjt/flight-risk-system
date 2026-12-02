<script setup>
import { computed, ref } from 'vue'

const props = defineProps({ data: { type: Object, required: true }, airports: Object })
defineEmits(['replay'])

const count = value => value.toLocaleString('zh-CN')
const pct = value => (100 * value).toFixed(1) + '%'
const filters = computed(() => props.data.scope.filters)
const slots = [
  { name: '凌晨', time: '00–05' }, { name: '上午', time: '06–11' },
  { name: '下午', time: '12–17' }, { name: '晚间', time: '18–23' }
]
const first = ref(1), second = ref(3)
const bands = computed(() => {
  const rows = slots.map(slot => ({ ...slot, eligible: 0, delayed: 0, rate: null }))
  for (const row of props.data.comparison_hours) {
    if (!Number.isInteger(row.dep_hour) || row.dep_hour < 0 || row.dep_hour > 23) continue
    const band = rows[Math.floor(row.dep_hour / 6)]
    band.eligible += row.eligible
    band.delayed += row.delayed
  }
  for (const band of rows) band.rate = band.eligible ? band.delayed / band.eligible : null
  return rows
})
const gap = computed(() => {
  const a = bands.value[first.value].rate, b = bands.value[second.value].rate
  return a === null || b === null ? null : Number(((b - a) * 100).toFixed(1))
})
const selectedBands = computed(() => [bands.value[first.value], bands.value[second.value]])
const routeCityCaption = computed(() => {
  const originText = filters.value.origin ? props.airports[filters.value.origin]?.name || filters.value.origin : '全美出发机场'
  const destText = filters.value.dest ? props.airports[filters.value.dest]?.name || filters.value.dest : '全部到达目的地'
  return `${originText} → ${destText}`
})

function setBand(side, value) {
  if (side === 0) first.value = Number(value)
  else second.value = Number(value)
}
</script>

<template>
  <section class="panel route-brief" aria-label="全天时段对照">
    <div class="route-title">
      <p>{{filters.month || '2024 年上半年'}} · {{filters.carrier || '全部航司'}}</p>
      <h2>{{filters.origin || '全部机场'}} <span>→</span> {{filters.dest || '全部目的地'}}</h2>
      <p>{{routeCityCaption}}</p>
      <button v-if="filters.origin && filters.dest" class="primary-action" @click="$emit('replay')">查看六月已评分航班 →</button>
    </div>
    <div class="pair-analysis"><div class="pair-heading"><h3>全天时段对照</h3><span>当地计划出发时刻 · 独立于小时回放</span></div>
      <div class="band-pair"><div v-for="(band,side) in selectedBands" :key="side" class="band">
        <select :aria-label="side===0?'基准时段':'对照时段'" :value="side===0?first:second" @change="setBand(side,$event.target.value)">
          <option v-for="(slot,i) in slots" :key="i" :value="i" :disabled="i===(side===0?second:first)">{{slot.name}} {{slot.time}} 时</option>
        </select>
        <strong>{{band.rate===null?'—':pct(band.rate)}}</strong>
        <div class="band-meter" aria-hidden="true"><i :class="band.rate > 0.35 ? 'fill-high' : band.rate > 0.2 ? 'fill-mid' : 'fill-low'" :style="{ width: band.rate === null ? '0%' : Math.min(100, band.rate * 100).toFixed(1) + '%' }"></i></div>
        <p>延误 {{count(band.delayed)}} / 有效到达 {{count(band.eligible)}}</p>
      </div></div>
      <p class="route-gap-line" v-if="gap!==null">{{slots[second].name}}较{{slots[first].name}} <strong>{{gap>0?'+':''}}{{gap.toFixed(1)}}</strong> 个百分点</p>
      <p v-else>至少一个时段没有有效到达，无法计算差值。</p>
    </div>
  </section>
</template>
