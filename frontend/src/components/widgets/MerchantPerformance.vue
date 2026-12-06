<script setup>
import { computed } from 'vue'
const props = defineProps({ opsData: Object })
const rows = computed(() => props.opsData?.merchant_performance ?? [])
</script>

<template>
  <div class="overflow-x-auto text-xs">
    <table class="w-full text-left">
      <thead class="text-slate-500 border-b border-slate-800">
        <tr>
          <th class="pb-1.5">Merchant</th>
          <th class="pb-1.5">Volume</th>
          <th class="pb-1.5">Revenue</th>
          <th class="pb-1.5 text-right">Fail %</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-slate-800/70">
        <tr v-for="m in rows" :key="m.merchant">
          <td class="py-1.5 font-medium text-slate-200">{{ m.merchant }}</td>
          <td class="py-1.5 text-slate-400">{{ m.tx_count }}</td>
          <td class="py-1.5 text-emerald-400">₹{{ m.revenue.toLocaleString('en-IN') }}</td>
          <td class="py-1.5 text-right" :class="m.failure_rate > 12 ? 'text-rose-400 font-bold' : 'text-slate-300'">
            {{ m.failure_rate }}%
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>