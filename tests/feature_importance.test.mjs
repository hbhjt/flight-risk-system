import assert from 'node:assert/strict'
import test from 'node:test'
import {readFileSync} from 'node:fs'
import {groupImportance} from '../frontend/src/importance.js'
const metrics = JSON.parse(readFileSync(new URL('../results/m3/metrics.json',import.meta.url)))
for (const model of ['B2','B3']) {
  test(model+' preserves every exported feature and weight', () => {
    const source=metrics.selection.selected[model].feature_importance
    const groups=groupImportance(source)
    assert.deepEqual(groups.flatMap(g=>g.fields.map(r=>r.field)).sort(),Object.keys(source).sort())
    const expected=Object.values(source).reduce((sum,v)=>sum+v,0)
    assert.ok(Math.abs(groups.reduce((sum,g)=>sum+g.sum,0)-expected)<1e-12)
  })
}
test('unknown features retain their weight and missing differs from zero', () => {
  const groups=groupImportance({dep_sin:null,hist_route_missing:0,future_feature:.2})
  assert.equal(groups.find(g=>g.name==='计划时刻').sum,null)
  assert.equal(groups.find(g=>g.name==='历史统计').sum,0)
  assert.equal(groups.find(g=>g.name==='其他').sum,.2)
  assert.deepEqual(groupImportance(undefined),[])
})