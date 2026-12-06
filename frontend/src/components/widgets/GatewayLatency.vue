<script setup>
import { computed } from 'vue'
const props = defineProps({ opsData: Object })
const items = computed(() => props.opsData?.gateway_latency ?? [])
</script>

<template>
  <div class="space-y-2 text-xs">
    <div v-for="g in items" :key="g.gateway" class="space-y-1">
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