<script setup>
import { computed, nextTick, ref, useId } from 'vue'
const props = defineProps({
  modelValue: String, label: String, options: Array, airports: Object,
  allLabel: String, disabled: Boolean
})
const emit = defineEmits(['update:modelValue'])
const id = useId(), open = ref(false), query = ref(''), cursor = ref(0)
const labelFor = code => code ? [code, props.airports?.[code]?.city].filter(Boolean).join(' · ') : props.allLabel
const matches = computed(() => {
  const term = query.value.trim().toLowerCase()
  const found = props.options.filter(code => {
    const airport = props.airports?.[code]
    return [code, airport?.city, airport?.name].some(text => text?.toLowerCase().includes(term))
  })
  return !term && props.allLabel ? ['', ...found] : found
})
function start() {
  if (open.value) return
  open.value = true
  query.value = ''
  cursor.value = Math.max(0, matches.value.indexOf(props.modelValue))
  scrollToCursor()
}
function scrollToCursor() {
  nextTick(() => document.getElementById(id + '-' + cursor.value)?.scrollIntoView({block:'nearest'}))
}
function choose(code) {
  if (code !== undefined) emit('update:modelValue', code)
  open.value = false
}
function move(step) {
  if (!open.value) return start()
  cursor.value = Math.max(0, Math.min(matches.value.length - 1, cursor.value + step))
  scrollToCursor()
}
</script>
<template>
  <div class="airport-picker">
    <label :for="id">{{label}}</label>
    <div class="picker-field">
      <input :id="id" role="combobox" autocomplete="off" aria-autocomplete="list" :aria-label="label"
        :aria-expanded="open" :aria-controls="id+'-list'" :aria-activedescendant="open && matches.length ? id+'-'+cursor : undefined"
        :disabled="disabled" :placeholder="open?'机场码 / 城市 / 机场名':allLabel || '选择机场'"
        :value="open ? query : labelFor(modelValue)" @focus="start" @click="start" @blur="open=false"
        @input="open=true;query=$event.target.value;cursor=0" @keydown.down.prevent="move(1)" @keydown.up.prevent="move(-1)"
        @keydown.enter.prevent="open ? choose(matches[cursor]) : start()" @keydown.esc.prevent="open=false">
      <span aria-hidden="true" class="picker-chevron"></span>
    </div>
    <ul v-show="open && !disabled" :id="id+'-list'" role="listbox" :aria-label="label" class="airport-options">
      <li v-for="(code,index) in matches" :key="code" :id="id+'-'+index" role="option" :aria-selected="modelValue===code"
        :class="{cursor:cursor===index}" @mousedown.prevent @click="choose(code)">
        <b>{{labelFor(code)}}</b><small v-if="airports?.[code]?.name">{{airports[code].name}}</small>
      </li>
      <li v-if="!matches.length" role="presentation">没有匹配的机场</li>
    </ul>
  </div>
</template>