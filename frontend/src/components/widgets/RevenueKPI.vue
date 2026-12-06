<script setup>
import { computed } from 'vue'
const props = defineProps({ opsData: Object })
const kpi = computed(() => props.opsData?.revenue_kpi ?? {})
</script>

<template>
  <div class="space-y-2">
    <p class="text-2xl font-black text-emerald-400">₹{{ (kpi.gross_revenue || 0).toLocaleString('en-IN') }}</p>
    <div class="flex items-center justify-between text-xs text-slate-400">
      <span>At Risk: <strong class="text-rose-300">₹{{ (kpi.at_risk_value || 0).toLocaleString('en-IN') }}</strong></span>
      <span :class="(kpi.delta_pct || 0) >= 0 ? 'text-emerald-400' : 'text-rose-400'">
        {{ (kpi.delta_pct || 0) >= 0 ? '+' : '' }}{{ kpi.delta_pct }}%
      </span>
    </div>
    <p class="text-[11px] text-slate-500">Avg Ticket: ₹{{ (kpi.avg_ticket || 0).toLocaleString('en-IN') }}</p>
  </div>
</template>