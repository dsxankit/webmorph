<script setup>
import { computed } from 'vue'
const props = defineProps({ opsData: Object })
const items = computed(() => props.opsData?.fraud_alerts ?? [])
</script>

<template>
  <div class="space-y-2 text-xs">
    <div v-for="f in items" :key="f.id" class="rounded bg-rose-950/20 border border-rose-800/50 p-2.5">
      <div class="flex justify-between gap-2">
        <p class="font-semibold text-rose-300">{{ f.title }}</p>
        <span class="text-[10px] uppercase px-1.5 py-0.5 rounded bg-rose-950 text-rose-200">{{ f.severity }}</span>
      </div>
      <p class="text-slate-400 mt-0.5">{{ f.details }}</p>
    </div>
  </div>
</template>