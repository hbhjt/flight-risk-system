const categories = {
  dep_hour: ['计划时刻','计划出发小时'], dep_sin: ['计划时刻','出发时刻正弦'], dep_cos: ['计划时刻','出发时刻余弦'],
  arr_sin: ['计划时刻','到达时刻正弦'], arr_cos: ['计划时刻','到达时刻余弦'],
  weekday_sin: ['日历','星期正弦'], weekday_cos: ['日历','星期余弦'], day_of_month: ['日历','月内日期'],
  Origin_idx: ['机场与航司','出发机场'], Dest_idx: ['机场与航司','到达机场'], Reporting_Airline_idx: ['机场与航司','航空公司'],
  Distance: ['航程与计划时长','航线距离'], CRSElapsedTime: ['航程与计划时长','计划耗时']
}
const historyKeys = { origin:'出发机场', dest:'到达机场', carrier:'航司', route:'航线' }
const historyValues = { rate:'历史延误率', log_count:'历史支持数对数', missing:'历史缺失标记' }
function describe(field) {
  if (Object.hasOwn(categories,field)) return categories[field]
  const history = /^hist_(origin|dest|carrier|route)_(rate|log_count|missing)$/.exec(field)
  return history ? ['历史统计',historyKeys[history[1]]+historyValues[history[2]]] : ['其他',field]
}
export function groupImportance(source) {
  const groups = new Map()
  for (const [field, value] of Object.entries(source || {})) {
    const [name, label] = describe(field)
    if (!groups.has(name)) groups.set(name, {name, sum:null, fields:[]})
    const group = groups.get(name)
    const observed = Number.isFinite(value) && value >= 0 ? value : null
    group.fields.push({field, label, value:observed})
    if (observed !== null) group.sum = (group.sum ?? 0) + observed
  }
  return [...groups.values()].sort((a,b)=>(b.sum ?? -1)-(a.sum ?? -1))
}