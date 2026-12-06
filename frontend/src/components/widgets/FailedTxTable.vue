<script setup>
import { computed, ref } from 'vue'
import { RefreshCw } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'

const props = defineProps({
  opsData: Object,
  controls: Array,
  density: String,
})

const store = useMorphStore()
const selectedGateway = ref(props.opsData?.active_filter || 'all')
const gateways = ['all', 'UPI', 'Card', 'NetBanking', 'Wallet']

const rows = computed(() => props.opsData?.failed_tx_table ?? [])
const canFilter = computed(() => props.controls?.includes('gateway_filter'))
const canRetry = computed(() => props.controls?.includes('bulk_retry'))

function applyFilter(gw) {
  selectedGateway.value = gw
  store.fetchOpsData(gw === 'all' ? null : gw)
}

function retrySingle(txRef) {
  store.executeAction('retry', { tx_refs: [txRef] })
}
</script>

<template>
  <div class="space-y-2.5">
    <div v-if="canFilter" class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex flex-wrap gap-1">
        <button
          v-for="gw in gateways"
          :key="gw"
          type="button"
          @click="applyFilter(gw)"
          :class="[
            'px-2.5 py-1 rounded-md text-xs border transition cursor-pointer',
            (opsData.active_filter || 'all').toLowerCase() === gw.toLowerCase()
              ? 'bg-indigo-600 text-white border-indigo-400 font-semibold'
              : 'bg-slate-950 text-slate-400 border-slate-700 hover:text-white'
          ]"
        >
          {{ gw === 'all' ? 'All Gateways' : gw }}
        </button>
      </div>
      <span class="text-xs text-slate-400">{{ rows.length }} failed shown</span>
    </div>

    <div class="overflow-x-auto max-h-72 overflow-y-auto rounded-lg border border-slate-800">
      <table class="w-full text-left border-collapse text-xs">
        <thead class="bg-slate-950 text-slate-400 sticky top-0">
          <tr>
            <th class="p-2">Tx Ref</th>
            <th class="p-2">Merchant</th>
            <th class="p-2">Gateway</th>
            <th class="p-2">Amount</th>
            <th class="p-2">Failure Reason</th>
            <th v-if="canRetry" class="p-2 text-right">Action</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-800/80">
          <tr v-for="tx in rows" :key="tx.id" class="hover:bg-slate-800/40">
            <td class="p-2 font-mono text-indigo-300 whitespace-nowrap">{{ tx.tx_ref }}</td>
            <td class="p-2">{{ tx.merchant }}</td>
            <td class="p-2">
              <span class="px-1.5 py-0.5 rounded bg-slate-800 text-slate-200">{{ tx.gateway }}</span>
            </td>
            <td class="p-2 font-semibold whitespace-nowrap">₹{{ tx.amount.toLocaleString('en-IN') }}</td>
            <td class="p-2 text-rose-300">{{ tx.failure_reason || 'Unknown' }}</td>
            <td v-if="canRetry" class="p-2 text-right">
              <button
                type="button"
                :disabled="store.actionBusy"
                @click="retrySingle(tx.tx_ref)"
                class="inline-flex items-center gap-1 px-2 py-1 rounded bg-indigo-600/80 hover:bg-indigo-500 text-white text-[11px] cursor-pointer disabled:opacity-50"
              >
                <RefreshCw class="w-3 h-3" /> Retry
              </button>
            </td>
          </tr>
          <tr v-if="!rows.length">
            <td colspan="6" class="p-4 text-center text-emerald-400">No failed transactions for this filter.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>