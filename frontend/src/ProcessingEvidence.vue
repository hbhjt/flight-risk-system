<script setup>
import {computed, onMounted, ref} from 'vue'
const props=defineProps({manifests:Array})
const etl=ref(null), busy=ref(false), error=ref('')
async function load() {
  busy.value=true; error.value=''
  try {
    const r=await fetch('/api/metadata')
    if(!r.ok) throw Error(r.status===503?'尚无处理记录。':'无法加载处理记录（'+r.status+'）。')
    const payload=await r.json()
    etl.value=payload.etl && Object.keys(payload.etl).length ? payload.etl : null
  } catch(e) { error.value=e.message } finally { busy.value=false }
}
onMounted(load)
const count=v=>v==null?'—':v.toLocaleString('zh-CN')
const utc=value=>value ? value.slice(0,19).replace('T',' ')+' UTC' : '—'
const months=computed(()=>etl.value?.months || [])
const runs=computed(()=>(etl.value?.runs || []).map((r,i)=>({...r,month:r.month || months.value[i]})))
const reconciled=computed(()=>runs.value.length>0 && runs.value.length===months.value.length &&
  runs.value.every(r=>Number.isFinite(r.raw_rows) && props.manifests?.some(m=>m.month===r.month && m.rows===r.raw_rows)) &&
  runs.value.reduce((sum,r)=>sum+r.raw_rows,0)===etl.value.raw_rows)
const names={arrival_valid:'有效到达',cancelled:'取消',diverted:'备降',arrival_label_missing:'到达标签缺失',invalid_key_or_status:'无效键或状态'}
</script>
<template>
  <section class="panel process-panel" id="processing-evidence">
    <div class="panel-heading"><div><h2>最近一次离线处理记录</h2><p>BTS Reporting Carrier · 单机伪分布式 HDFS 与 Spark Standalone</p></div></div>
    <div class="process-body">
      <p v-if="busy" role="status">正在读取已发布的处理记录…</p>
      <div v-else-if="error || !etl" role="status">{{error || '尚无处理记录。'}} <button class="back-link" @click="load">重新读取</button></div>
      <template v-else>
        <div class="process-totals"><div><span>原始记录</span><strong>{{count(etl.raw_rows)}}</strong></div><div><span>处理月份</span><b>{{months[0] || '—'}} 至 {{months.at(-1) || '—'}}</b></div><div><span>最近月度产物时间</span><b>{{utc(etl.generated_at_utc)}}</b></div></div>
        <p v-if="reconciled" class="reconciled">{{runs.length}} 个月的处理行数逐月与来源清单一致，合计与原始记录数一致。</p>
        <p v-else>来源清单与处理记录的逐月行数尚未完整核实。</p>
        <ol class="process-flow"><li>采集 BTS 月度 CSV</li><li>HDFS 保存原始文件</li><li>Spark 清洗与聚合</li></ol>
        <p>Spark 将清洗明细与聚合分别写为 Parquet，同时把聚合写入月度 SQLite。服务读取合并后的 SQLite。</p>
        <details><summary>逐月作业、质量统计与来源校验</summary>
          <p>{{Object.entries(etl.dispositions || {}).map(([k,v])=>(names[k]||k)+' '+count(v)).join(' · ')}}</p>
          <div class="table-scroll"><table><thead><tr><th>月份</th><th>原始行</th><th>完全重复</th><th>去重后</th><th>冲突组</th><th>产物时间</th><th>Spark application_id</th></tr></thead><tbody>
            <tr v-for="r in runs" :key="r.month"><td>{{r.month}}</td><td>{{count(r.raw_rows)}}</td><td>{{count(r.exact_duplicate_rows)}}</td><td>{{count(r.distinct_rows)}}</td><td>{{count(r.business_key_conflict_groups)}}</td><td>{{utc(r.generated_at_utc)}}</td><td>{{r.application_id || '—'}}</td></tr>
          </tbody></table></div>
          <div v-for="m in manifests" :key="m.month" class="manifest"><a :href="m.source_url" target="_blank" rel="noreferrer">{{m.month}} · BTS 来源文件 ↗</a><code>ZIP SHA256 {{m.archive_sha256}}</code><code>CSV SHA256 {{m.csv_sha256}}</code></div>
          <p v-if="!manifests?.length">当前没有可读的来源清单。</p>
        </details>
      </template>
    </div>
  </section>
</template>