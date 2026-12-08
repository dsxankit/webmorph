<script setup>
import { computed } from 'vue'
import { Activity, ArrowRightLeft } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'

const props = defineProps({
  opsData: Object,
  controls: Array,
})

const store = useMorphStore()
const gateways = computed(() => props.opsData?.gateway_health ?? [])
const canFailover = computed(() => props.controls?.includes('gateway_failover'))

function failover(gw) {
  store.executeAction('failover', {
    gateway: gw,
    fallback_route: 'NPCI-Backup-IN-South',
  })
}
</script>

<template>
  <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
    <div
      v-for="gw in gateways"
      :key="gw.gateway"
      :class="[
        'min-w-0 overflow-hidden rounded-lg border p-2.5 text-xs space-y-1.5',
        gw.status === 'healthy'
          ? 'bg-slate-950/70 border-slate-800'
          : 'bg-rose-950/30 border-rose-500/60'
      ]"
    >
      <div class="space-y-1">
        <div class="font-bold flex items-center gap-1.5 min-w-0">
          <Activity
            class="w-3.5 h-3.5 shrink-0"
            :class="gw.status === 'healthy' ? 'text-emerald-400' : 'text-rose-400'"
          />
          <span class="truncate">{{ gw.gateway }}</span>
        </div>
        <div>
          <span
            :class="[
              'inline-block px-2 py-0.5 rounded-full text-[10px] font-bold uppercase leading-none',
              gw.status === 'healthy' ? 'bg-emerald-950 text-emerald-300' : 'bg-rose-600 text-white'
            ]"
          >
            {{ gw.status }}
          </span>
        </div>
      </div>

      <div class="flex justify-between gap-2 text-slate-400">
        <span>Uptime: <strong class="block text-slate-200">{{ gw.uptime_pct }}%</strong></span>
        <span>Error: <strong class="block" :class="gw.error_rate_pct > 5 ? 'text-rose-300' : 'text-emerald-300'">{{ gw.error_rate_pct }}%</strong></span>
      </div>
      <p class="text-[11px] text-slate-500 font-mono truncate">{{ gw.active_route }}</p>

      <button
        v-if="canFailover && gw.status !== 'healthy'"
        type="button"
        :disabled="store.actionBusy"
        @click="failover(gw.gateway)"
        class="w-full mt-1 inline-flex items-center justify-center gap-1.5 rounded-md bg-rose-600 hover:bg-rose-500 text-white font-semibold py-1.5 cursor-pointer disabled:opacity-50"
      >
        <ArrowRightLeft class="w-3.5 h-3.5 shrink-0" /> Failover {{ gw.gateway }} Now
      </button>
    </div>
  </div>
</template>