<script setup>
import {computed} from 'vue'
import {groupImportance} from './importance.js'
const props=defineProps({model:String, values:Object})
const groups=computed(()=>groupImportance(props.values))
const pct=v=>v==null?'未提供':(100*v).toFixed(2)+'%'
</script>
<template>
  <section id="feature-importance" class="panel feature-panel">
    <div class="panel-heading"><div><h2>模型主要使用哪些信息</h2><p>全局随机森林 Gini 重要性，衡量分裂时各特征累计带来的不纯度下降。</p></div><span class="pill">{{model}}</span></div>
    <div v-if="groups.length" class="feature-body">
      <div class="feature-bars" role="img" :aria-label="groups.map(g=>g.name+' '+pct(g.sum)).join('，')">
        <div class="feature-bar" v-for="g in groups" :key="g.name"><span>{{g.name}}</span><i><b :style="{width:(g.sum??0)*100+'%'}"></b></i><strong>{{pct(g.sum)}}</strong></div>
      </div>
      <p>每个原字段只计入一组，条长为组内已记录权重之和，满刻度为 100%。这张图描述整片森林，单班判断见风险复盘。</p>
      <details :key="model"><summary>查看原始字段与权重（{{groups.reduce((n,g)=>n+g.fields.length,0)}} 项）</summary>
        <div class="table-scroll"><table><thead><tr><th>分组</th><th>含义</th><th>原字段</th><th>权重</th></tr></thead><tbody v-for="g in groups" :key="g.name">
          <tr v-for="r in g.fields" :key="r.field"><td>{{g.name}}</td><td>{{r.label}}</td><td>{{r.field}}</td><td>{{r.value??'未提供'}}</td></tr></tbody></table></div>
      </details>
    </div>
    <p v-else class="feature-empty">{{['B0','B1'].includes(model) ? model+' 未使用随机森林，无同口径 Gini 重要性。选择 B2 或 B3 可查看。' : '该模型产物尚无全局重要性记录。'}}</p>
  </section>
</template>