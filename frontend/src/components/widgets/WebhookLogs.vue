<script setup>
import { computed } from 'vue'
const props = defineProps({ opsData: Object })
const logs = computed(() => props.opsData?.webhook_logs ?? [])
</script>

<template>
  <div class="space-y-1.5 text-xs font-mono">
    <div v-for="w in logs" :key="w.id" class="rounded bg-slate-950 border border-slate-800 p-2">
      <p :class="w.severity === 'critical' ? 'text-rose-400' : w.severity === 'warning' ? 'text-amber-300' : 'text-emerald-400'">
        {{ w.title }}
      </p>
      <p class="text-[11px] text-slate-500 font-sans mt-0.5">{{ w.details }}</p>
    </div>
  </div>
</template>