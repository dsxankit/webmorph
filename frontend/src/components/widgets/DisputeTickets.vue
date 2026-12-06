<script setup>
import { computed } from 'vue'
const props = defineProps({ opsData: Object })
const items = computed(() => props.opsData?.dispute_tickets ?? [])
</script>

<template>
  <div class="space-y-2 text-xs">
    <div v-for="d in items" :key="d.id" class="rounded bg-slate-950/80 border border-slate-800 p-2.5">
      <div class="flex justify-between gap-2">
        <p class="font-semibold text-amber-300 truncate">{{ d.title }}</p>
        <span class="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-300">{{ d.gateway }}</span>
      </div>
      <p class="text-slate-400 mt-0.5">{{ d.details }}</p>
    </div>
  </div>
</template>