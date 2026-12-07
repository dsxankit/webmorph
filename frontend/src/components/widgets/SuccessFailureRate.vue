<script setup>
import { computed } from 'vue'
const props = defineProps({ opsData: Object })
const sf = computed(() => props.opsData?.success_failure_rate ?? {})
</script>

<template>
  <div class="space-y-2.5">
    <div class="flex justify-between text-xs">
      <span class="text-emerald-400 font-bold">Success {{ sf.success_rate ?? 0 }}%</span>
      <span class="text-rose-400 font-bold">Failed {{ sf.failure_rate ?? 0 }}%</span>
    </div>
    <div class="h-3 w-full rounded-full bg-slate-800 overflow-hidden flex">
      <div class="bg-emerald-500 h-full" :style="{ width: `${sf.success_rate || 0}%` }" />
      <div class="bg-rose-500 h-full" :style="{ width: `${sf.failure_rate || 0}%` }" />
    </div>
    <div class="flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-400">
      <span class="flex items-center gap-1.5">
        <span class="w-2 h-2 rounded-full bg-emerald-500 inline-block" /> {{ sf.success_count ?? 0 }} Cleared
      </span>
      <span class="flex items-center gap-1.5">
        <span class="w-2 h-2 rounded-full bg-rose-500 inline-block" /> {{ sf.failed_count ?? 0 }} Failed
      </span>
      <span class="flex items-center gap-1.5">
        <span class="w-2 h-2 rounded-full bg-slate-500 inline-block" /> Pending / Refunded
      </span>
    </div>
  </div>
</template>