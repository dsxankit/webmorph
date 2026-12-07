<script setup>
import { computed } from 'vue'
const props = defineProps({ opsData: Object })
const items = computed(() => props.opsData?.gateway_latency ?? [])
</script>

<template>
  <div class="space-y-2 text-xs">
    <div v-for="g in items" :key="g.gateway" class="space-y-1">
      <div class="flex items-center gap-4 pt-2 border-t border-slate-800/70 text-[10px] text-slate-400">
      <span class="flex items-center gap-1.5">
        <span class="w-2.5 h-2.5 rounded-full bg-emerald-500 inline-block" /> Healthy (≤ 1000 ms)
      </span>
      <span class="flex items-center gap-1.5">
        <span class="w-2.5 h-2.5 rounded-full bg-rose-500 inline-block" /> SLA Breached (&gt; 1000 ms)
      </span>
    </div>
      <div class="flex justify-between">
        <span class="text-slate-300">{{ g.gateway }}</span>
        <span :class="g.breached ? 'text-rose-400 font-bold' : 'text-emerald-400'">{{ g.avg_latency_ms }} ms</span>
      </div>
      <div class="h-2 rounded-full bg-slate-800 overflow-hidden">
        <div
          class="h-full rounded-full"
          :class="g.breached ? 'bg-rose-500' : 'bg-emerald-500'"
          :style="{ width: `${Math.min((g.avg_latency_ms / 3000) * 100, 100)}%` }"
        />
      </div>
    </div>
  </div>
</template>