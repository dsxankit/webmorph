<script setup>
import { computed } from 'vue'
import { CheckCircle2, SkipForward } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'

const props = defineProps({
  opsData: Object,
  controls: Array,
  density: String,
  highContrast: Boolean,
})

const store = useMorphStore()
const refunds = computed(() => props.opsData?.refund_queue ?? [])
const pendingRefunds = computed(() => refunds.value.filter((r) => r.status === 'pending'))
const currentRefund = computed(() => pendingRefunds.value[0] || null)
const isAccessibleMode = computed(() => props.highContrast || props.density === 'accessible')

function decide(refundId, decision) {
  store.executeAction('refund', { refund_id: refundId, decision })
}
</script>

<template>
  <!-- ACCESSIBLE GUIDED CARD MODE -->
  <div v-if="isAccessibleMode" class="space-y-4">
    <div class="flex items-center justify-between text-sm text-yellow-300 font-bold">
      <span>Pending Customer Refunds Remaining: {{ pendingRefunds.length }}</span>
      <span>Simple Card View</span>
    </div>

    <div v-if="currentRefund" class="rounded-xl border-2 border-yellow-400 bg-black p-5 space-y-4">
      <div class="flex flex-wrap justify-between gap-2">
        <div>
          <p class="text-xs uppercase tracking-wider text-yellow-300 font-bold">{{ currentRefund.refund_ref }}</p>
          <h3 class="text-2xl font-black text-white mt-0.5">{{ currentRefund.customer_name }}</h3>
          <p class="text-base text-slate-200">{{ currentRefund.merchant }}</p>
        </div>
        <div class="text-right">
          <p class="text-xs uppercase text-yellow-300 font-bold">Refund Amount</p>
          <p class="text-3xl font-black text-yellow-400">₹{{ currentRefund.amount.toLocaleString('en-IN') }}</p>
        </div>
      </div>

      <div class="rounded-lg bg-neutral-900 border border-yellow-400/50 p-3">
        <p class="text-xs uppercase text-yellow-300 font-bold">Reason for Refund</p>
        <p class="text-lg text-white mt-1">{{ currentRefund.reason }}</p>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
        <button
          type="button"
          :disabled="store.actionBusy"
          @click="decide(currentRefund.id, 'approved')"
          class="flex items-center justify-center gap-2 rounded-xl bg-yellow-400 hover:bg-yellow-300 text-black font-black py-3.5 text-lg cursor-pointer disabled:opacity-50"
        >
          <CheckCircle2 class="w-5 h-5" /> Approve Refund
        </button>
        <button
          type="button"
          :disabled="store.actionBusy"
          @click="decide(currentRefund.id, 'skipped')"
          class="flex items-center justify-center gap-2 rounded-xl border-2 border-yellow-400 text-yellow-300 hover:bg-neutral-900 font-bold py-3.5 text-lg cursor-pointer disabled:opacity-50"
        >
          <SkipForward class="w-5 h-5" /> Skip for Review
        </button>
      </div>
    </div>

    <div v-else class="rounded-xl border-2 border-emerald-400 bg-black p-6 text-center">
      <p class="text-xl font-bold text-emerald-300">All pending customer refunds have been processed.</p>
    </div>
  </div>

  <!-- STANDARD COMPACT TABLE MODE -->
  <div v-else class="space-y-2 max-h-56 overflow-y-auto">
    <div
      v-for="r in refunds.slice(0, 8)"
      :key="r.id"
      class="flex items-center justify-between gap-2 rounded-lg bg-slate-950/80 border border-slate-800 px-3 py-2 text-xs"
    >
      <div class="min-w-0">
        <p class="font-semibold text-slate-200 truncate">
          {{ r.customer_name }} <span class="text-slate-500 font-mono">({{ r.refund_ref }})</span>
        </p>
        <p class="text-[11px] text-slate-400 truncate">{{ r.reason }}</p>
      </div>
      <div class="flex items-center gap-2 shrink-0">
        <span class="font-bold text-slate-100">₹{{ r.amount.toLocaleString('en-IN') }}</span>
        <span
          :class="[
            'px-2 py-0.5 rounded text-[10px] uppercase font-semibold',
            r.status === 'pending'
              ? 'bg-amber-950 text-amber-300'
              : r.status === 'approved'
                ? 'bg-emerald-950 text-emerald-300'
                : 'bg-slate-800 text-slate-400'
          ]"
        >
          {{ r.status }}
        </span>
      </div>
    </div>
  </div>
</template>