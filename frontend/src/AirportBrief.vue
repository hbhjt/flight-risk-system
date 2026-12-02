<script setup>
import { computed, ref } from 'vue'
const props = defineProps({ data: Object, airports: Object })
defineEmits(['explore'])
const sort = ref('delayed')
const orders = { delayed: '延误班次', planned: '计划航班量', delay_rate: '延误率' }
const count = v => v.toLocaleString('zh-CN')
const pct = v => v == null ? '—' : (v * 100).toFixed(1) + '%'
const rows = computed(() => props.data.airports.filter(r => sort.value !== 'delay_rate' || r.eligible >= 100)
  .sort((a,b) => b[sort.value] - a[sort.value] || b.eligible - a.eligible || a.origin.localeCompare(b.origin)).slice(0,3))
const lead = computed(() => rows.value[0])
const value = r => sort.value === 'delay_rate' ? pct(r.delay_rate) : count(r[sort.value])
const barWidth = r => {
  const top = lead.value?.[sort.value]
  const cur = r?.[sort.value]
  if (!top || cur == null || top <= 0) return '0%'
  return Math.max(8, Math.min(100, (cur / top) * 100)).toFixed(1) + '%'
}
</script>
<template>
  <section class="panel airport-ranking">
    <div class="panel-heading"><h2>机场运行简报</h2><select v-model="sort" aria-label="机场排名指标"><option v-for="(label,key) in orders" :key="key" :value="key">{{label}}</option></select></div>
    <template v-if="lead">
      <div class="airport-lead"><h3><span>{{lead.origin}}</span> {{airports[lead.origin]?.city || '出发机场'}}</h3>
        <p>当前范围{{orders[sort]}}居首。<strong>{{count(lead.eligible)}}</strong> 个有效到达中，<strong>{{count(lead.delayed)}}</strong> 班延误。</p>
        <button class="drill-link" @click="$emit('explore',lead.origin)">探索 {{lead.origin}} 航线与时段 <span aria-hidden="true">→</span></button>
      </div>
      <div class="airport-ranks"><div class="ranks-caption"><span>重点出发机场</span><span>{{orders[sort]}} / 有效到达</span></div>
        <button v-for="(row,i) in rows" :key="row.origin" :style="{ '--rank-pct': barWidth(row) }" @click="$emit('explore',row.origin)" :aria-label="'探索 '+row.origin+' 的航线'">
          <small>{{i+1}}</small><b>{{row.origin}}</b><strong>{{value(row)}}</strong><span>{{count(row.eligible)}}</span></button>
      </div>
    </template>
    <p v-else class="ranking-empty">{{sort==='delay_rate'?'没有达到样本门槛的机场。':'当前范围没有机场记录。'}}</p>
    <p class="rank-note">{{sort==='delay_rate'?'按延误率排序，限至少 100 个有效到达。':'按'+orders[sort]+'排序，列出当前范围前三个机场。'}}</p>
  </section>
</template>