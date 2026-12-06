<script setup>
import { computed } from 'vue'

const props = defineProps({ opsData: Object })
const causes = computed(() => props.opsData?.root_cause_chart ?? [])
</script>

<template>
  <div class="space-y-3">
    <div v-for="item in causes" :key="item.reason" class="space-y-1">
      <div class="flex items-center justify-between text-xs gap-2">
        <span class="text-slate-200 truncate" :title="item.reason">{{ item.reason }}</span>
        <span class="font-mono text-rose-300 shrink-0">{{ item.count }} ({{ item.share_pct }}%)</span>
      </div>
      <div class="h-2.5 w-full rounded-full bg-slate-800 overflow-hidden">
        <div
          class="h-full rounded-full bg-gradient-to-r from-rose-500 to-amber-400 transition-all duration-500"
          :style="{ width: `${Math.max(item.share_pct, 4)}%` }"
        />
      </div>
    </div>
    <p v-if="!causes.length" class="text-xs text-emerald-400">Zero active failure clusters.</p>
  </div>
</template>