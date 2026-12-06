<script setup>
import { Sparkles, ArrowRight, Loader2 } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'

const store = useMorphStore()

function onSubmit() {
  store.submitMorph()
}
</script>

<template>
  <section class="rounded-xl border border-slate-800 bg-slate-900/90 p-4 shadow-sm">
    <form @submit.prevent="onSubmit" class="flex flex-col sm:flex-row gap-2.5">
      <div class="relative flex-1">
        <Sparkles class="w-4 h-4 text-indigo-400 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
        <input
          v-model="store.prompt"
          type="text"
          placeholder="Describe your operational goal... e.g. 'Investigate today's failed UPI transactions'"
          class="w-full rounded-lg border border-slate-700 bg-slate-950 pl-10 pr-4 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
        />
      </div>
      <button
        type="submit"
        :disabled="store.isMorphing"
        class="inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 px-5 py-2.5 text-sm font-semibold text-white transition cursor-pointer"
      >
        <Loader2 v-if="store.isMorphing" class="w-4 h-4 animate-spin" />
        <template v-else>
          Morph Interface <ArrowRight class="w-4 h-4" />
        </template>
      </button>
    </form>

    <!-- One-click demo scenario chips -->
    <div class="mt-3 flex flex-wrap items-center gap-2">
      <span class="text-[11px] uppercase tracking-wider text-slate-500 font-semibold">Demo Scenarios:</span>
      <button
        v-for="scenario in store.scenarios"
        :key="scenario.id"
        type="button"
        @click="store.runScenario(scenario)"
        class="text-xs px-3 py-1 rounded-full border border-slate-700 bg-slate-950/90 text-slate-300 hover:border-indigo-500 hover:text-white transition cursor-pointer"
      >
        {{ scenario.label }}
      </button>
    </div>
  </section>
</template>