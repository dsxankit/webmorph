<script setup>
import { onMounted, ref } from 'vue'
import { apiClient } from './api/client'

const health = ref(null)
const error = ref(null)

onMounted(async () => {
  try {
    const { data } = await apiClient.get('/health')
    health.value = data
  } catch (err) {
    error.value = err.message
  }
})
</script>

<template>
  <main class="min-h-screen bg-slate-950 text-slate-100 p-8">
    <div class="max-w-xl mx-auto rounded-xl border border-slate-800 bg-slate-900 p-6">
      <h1 class="text-2xl font-bold tracking-tight">WebMorph — Phase 0 Ready</h1>
      <p class="text-slate-400 text-sm mt-1">Payment & Incident Operations Command Center</p>

      <div v-if="health" class="mt-4 rounded-lg bg-emerald-950/60 border border-emerald-700/50 p-4 text-sm">
        <p class="font-semibold text-emerald-300">FastAPI Proxy Connected</p>
        <pre class="mt-2 text-xs text-slate-300">{{ JSON.stringify(health, null, 2) }}</pre>
      </div>

      <div v-else-if="error" class="mt-4 rounded-lg bg-rose-950/60 border border-rose-700/50 p-4 text-sm text-rose-300">
        Backend unreachable: {{ error }}
      </div>
    </div>
  </main>
</template>