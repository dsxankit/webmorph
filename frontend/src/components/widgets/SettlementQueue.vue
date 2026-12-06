<script setup>
import { computed } from 'vue'
const props = defineProps({ opsData: Object })
const rows = computed(() => props.opsData?.settlement_queue ?? [])
</script>

<template>
  <div class="space-y-1.5 text-xs max-h-52 overflow-y-auto">
    <div v-for="r in rows" :key="r.merchant" class="flex items-center justify-between rounded bg-slate-950/80 border border-slate-800 px-2.5 py-2">
      <div>
        <p class="font-semibold text-slate-200">{{ r.merchant }}</p>
        <p class="text-[11px] text-slate-500">{{ r.tx_count }} tx · Fee ₹{{ r.fee.toLocaleString('en-IN') }}</p>
      </div>
      <div class="text-right">
        <p class="font-bold text-emerald-400">₹{{ r.amount.toLocaleString('en-IN') }}</p>
        <p class="text-[10px] text-slate-400">{{ r.status }}</p>
      </div>
    </div>
  </div>
</template>