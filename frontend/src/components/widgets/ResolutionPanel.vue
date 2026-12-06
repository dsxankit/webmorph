<script setup>
import { computed } from 'vue'
import { RefreshCw, ArrowRightLeft, Megaphone } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'

const props = defineProps({
  opsData: Object,
  controls: Array,
})

const store = useMorphStore()
const res = computed(() => props.opsData?.resolution_panel ?? {})
const activeGateway = computed(() => props.opsData?.active_filter !== 'all' ? props.opsData.active_filter : 'UPI')
</script>

<template>
  <div class="space-y-3 text-xs">
    <div class="rounded-lg bg-slate-950 border border-slate-800 p-3 space-y-1">
      <p class="text-slate-400">Retryable Failed Transactions: <strong class="text-white">{{ res.retryable_failed_count ?? 0 }}</strong></p>
      <p class="text-slate-400">
        Degraded Gateways:
        <strong :class="res.degraded_gateways?.length ? 'text-rose-400' : 'text-emerald-400'">
          {{ res.degraded_gateways?.length ? res.degraded_gateways.join(', ') : 'None' }}
        </strong>
      </p>
    </div>

    <div class="flex flex-col gap-2">
      <button
        v-if="controls?.includes('gateway_failover')"
        type="button"
        :disabled="store.actionBusy"
        @click="store.executeAction('failover', { gateway: activeGateway, fallback_route: res.fallback_route_suggestion || 'NPCI-Backup-IN-South' })"
        class="w-full inline-flex items-center justify-center gap-2 rounded-lg bg-rose-600 hover:bg-rose-500 text-white font-semibold py-2.5 px-3 cursor-pointer disabled:opacity-50"
      >
        <ArrowRightLeft class="w-4 h-4" /> Switch {{ activeGateway }} to Backup Route
      </button>

      <button
        v-if="controls?.includes('bulk_retry')"
        type="button"
        :disabled="store.actionBusy"
        @click="store.executeAction('retry', { gateway: activeGateway })"
        class="w-full inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-semibold py-2.5 px-3 cursor-pointer disabled:opacity-50"
      >
        <RefreshCw class="w-4 h-4" /> Bulk Retry Top 10 Failed ({{ activeGateway }})
      </button>

      <button
        v-if="controls?.includes('escalate_incident')"
        type="button"
        :disabled="store.actionBusy"
        @click="store.executeAction('escalate', { gateway: activeGateway, severity: 'critical', note: 'Escalated from WebMorph command center.' })"
        class="w-full inline-flex items-center justify-center gap-2 rounded-lg border border-amber-500/60 bg-amber-950/40 hover:bg-amber-900/50 text-amber-200 font-semibold py-2.5 px-3 cursor-pointer disabled:opacity-50"
      >
        <Megaphone class="w-4 h-4" /> Escalate Incident to On-Call SRE
      </button>
    </div>
  </div>
</template>