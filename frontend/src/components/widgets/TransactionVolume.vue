<script setup>
import { computed } from 'vue'
const props = defineProps({ opsData: Object })
const vol = computed(() => props.opsData?.transaction_volume ?? { series: [] })
const maxTotal = computed(() => Math.max(...(vol.value.series || []).map((s) => s.total), 1))
</script>

<template>
  <div class="space-y-2.5">
    <div class="flex items-baseline justify-between">
      <span class="text-2xl font-black text-white">{{ vol.total_24h ?? 0 }}</span>
      <span class="text-xs text-slate-400">{{ vol.pending_count ?? 0 }} pending</span>
    </div>

    <div class="flex items-end gap-1.5 h-20 pt-2">
      <div v-for="pt in vol.series" :key="pt.label" class="flex-1 flex flex-col items-center gap-1 min-w-0">
        <div
          class="w-full rounded-t bg-indigo-500/80 relative overflow-hidden"
          :style="{ height: `${Math.max((pt.total / maxTotal) * 56, 6)}px` }"
          :title="`${pt.label}: ${pt.total} total (${pt.failed} failed)`"
        >
          <div
            v-if="pt.failed"
            class="absolute bottom-0 inset-x-0 bg-rose-500"
            :style="{ height: `${Math.min((pt.failed / Math.max(pt.total, 1)) * 100, 100)}%` }"
          />
        </div>
        <span class="text-[9px] text-slate-500">{{ pt.label.slice(0, 2) }}h</span>
      </div>
    </div>

    <div class="flex items-center gap-4 pt-1 text-[10px] text-slate-400">
      <span class="flex items-center gap-1.5 whitespace-nowrap">
        <span class="w-2.5 h-2.5 rounded-sm bg-indigo-500/80 inline-block" /> Total Volume
      </span>
      <span class="flex items-center gap-1.5 whitespace-nowrap">
        <span class="w-2.5 h-2.5 rounded-sm bg-rose-500 inline-block" /> Failed Share
      </span>
    </div>
  </div>
</template>