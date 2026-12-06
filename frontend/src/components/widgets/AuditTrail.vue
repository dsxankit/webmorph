<script setup>
import { computed } from 'vue'
const props = defineProps({ opsData: Object })
const logs = computed(() => props.opsData?.audit_trail ?? [])
</script>

<template>
  <div class="space-y-1.5 text-xs max-h-52 overflow-y-auto">
    <div v-for="a in logs" :key="a.id" class="rounded bg-slate-950/80 border border-slate-800 px-2.5 py-2">
      <div class="flex justify-between gap-2">
        <span class="font-mono text-indigo-300">{{ a.action_type }}</span>
        <span class="text-[10px] text-slate-500">{{ a.actor }}</span>
      </div>
      <p class="text-slate-300 mt-0.5">{{ a.summary }}</p>
    </div>
  </div>
</template>