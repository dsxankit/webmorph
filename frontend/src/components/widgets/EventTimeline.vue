<script setup>
import { computed } from 'vue'

const props = defineProps({ opsData: Object })
const events = computed(() => props.opsData?.event_timeline ?? [])

function severityColor(sev) {
  if (sev === 'critical') return 'bg-rose-500 text-rose-200 border-rose-500/40'
  if (sev === 'warning') return 'bg-amber-500 text-amber-200 border-amber-500/40'
  return 'bg-emerald-500 text-emerald-200 border-emerald-500/40'
}
</script>

<template>
  <ol class="space-y-2.5 max-h-64 overflow-y-auto pr-1">
    <li
      v-for="ev in events"
      :key="ev.id"
      class="flex gap-3 rounded-lg bg-slate-950/80 border border-slate-800 p-2.5 text-xs"
    >
      <span class="w-2 h-2 rounded-full mt-1.5 shrink-0" :class="severityColor(ev.severity).split(' ')[0]" />
      <div class="min-w-0 flex-1">
        <div class="flex items-center justify-between gap-2">
          <p class="font-semibold text-slate-100 truncate">{{ ev.title }}</p>
          <span class="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 shrink-0">{{ ev.gateway }}</span>
        </div>
        <p class="text-slate-400 mt-0.5 leading-snug">{{ ev.details }}</p>
      </div>
    </li>
  </ol>
</template>