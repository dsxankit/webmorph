<script setup>
import { computed } from 'vue'
import { Download } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'

const props = defineProps({ opsData: Object })
const store = useMorphStore()
const center = computed(() => props.opsData?.export_center ?? {})

async function triggerExport(reportId, format) {
  const res = await store.executeAction('export', { report_type: reportId, format })
  if (!res?.payload) return

  const raw =
    typeof res.payload.content === 'string'
      ? res.payload.content
      : JSON.stringify(res.payload.content, null, 2)
  const blob = new Blob([raw], { type: format === 'csv' ? 'text/csv' : 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = res.payload.filename
  a.click()
  URL.revokeObjectURL(url)
}
</script>

<template>
  <div class="space-y-3 text-xs">
    <div class="grid grid-cols-3 gap-2">
      <div class="rounded-lg bg-slate-950 border border-slate-800 p-2.5">
        <p class="text-slate-400 text-[11px]">Net Settlement</p>
        <p class="text-sm font-bold text-emerald-400">₹{{ (center.settlement_total || 0).toLocaleString('en-IN') }}</p>
      </div>
      <div class="rounded-lg bg-slate-950 border border-slate-800 p-2.5">
        <p class="text-slate-400 text-[11px]">Pending Refunds</p>
        <p class="text-sm font-bold text-amber-300">{{ center.pending_refunds_count ?? 0 }}</p>
      </div>
      <div class="rounded-lg bg-slate-950 border border-slate-800 p-2.5">
        <p class="text-slate-400 text-[11px]">Failed Tx</p>
        <p class="text-sm font-bold text-rose-300">{{ center.failed_tx_count ?? 0 }}</p>
      </div>
    </div>

    <div class="flex flex-wrap gap-2">
      <button
        type="button"
        :disabled="store.actionBusy"
        @click="triggerExport('cfo_settlement', 'csv')"
        class="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-semibold px-3.5 py-2 cursor-pointer disabled:opacity-50"
      >
        <Download class="w-3.5 h-3.5" /> Export CFO Settlement (CSV)
      </button>
      <button
        type="button"
        :disabled="store.actionBusy"
        @click="triggerExport('failed_transactions', 'csv')"
        class="inline-flex items-center gap-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-100 font-medium px-3 py-2 cursor-pointer disabled:opacity-50"
      >
        <Download class="w-3.5 h-3.5" /> Failed Tx Dump (CSV)
      </button>
      <button
        type="button"
        :disabled="store.actionBusy"
        @click="triggerExport('audit_trail', 'json')"
        class="inline-flex items-center gap-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-100 font-medium px-3 py-2 cursor-pointer disabled:opacity-50"
      >
        <Download class="w-3.5 h-3.5" /> Audit Log (JSON)
      </button>
    </div>
  </div>
</template>