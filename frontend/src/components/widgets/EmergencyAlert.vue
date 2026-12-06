<script setup>
import { computed } from 'vue'
import { AlertTriangle, ShieldCheck, ArrowRightLeft } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'

const props = defineProps({
  opsData: Object,
  controls: Array,
})

const store = useMorphStore()
const alert = computed(() => props.opsData?.emergency_alert ?? {})
const canFailover = computed(() => props.controls?.includes('gateway_failover'))

function quickFailover() {
  store.executeAction('failover', {
    gateway: alert.value.affected_gateway || 'UPI',
    fallback_route: 'NPCI-Backup-IN-South',
  })
}
</script>

<template>
  <div
    :class="[
      'rounded-xl border p-4 flex flex-wrap items-center justify-between gap-3',
      alert.active
        ? 'bg-rose-950/60 border-rose-500 text-rose-100'
        : 'bg-emerald-950/50 border-emerald-500/60 text-emerald-100'
    ]"
  >
    <div class="flex items-start gap-3">
      <AlertTriangle v-if="alert.active" class="w-6 h-6 text-rose-400 shrink-0 mt-0.5 animate-pulse" />
      <ShieldCheck v-else class="w-6 h-6 text-emerald-400 shrink-0 mt-0.5" />
      <div>
        <p class="font-bold text-sm sm:text-base">{{ alert.headline }}</p>
        <p class="text-xs opacity-90 mt-0.5">{{ alert.details }}</p>
      </div>
    </div>

    <button
      v-if="alert.active && canFailover"
      type="button"
      :disabled="store.actionBusy"
      @click="quickFailover"
      class="inline-flex items-center gap-2 rounded-lg bg-rose-600 hover:bg-rose-500 px-4 py-2 text-xs font-bold text-white cursor-pointer disabled:opacity-50"
    >
      <ArrowRightLeft class="w-4 h-4" /> Trigger Immediate Failover
    </button>
  </div>
</template>