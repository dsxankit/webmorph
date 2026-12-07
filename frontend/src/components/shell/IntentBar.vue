<script setup>
import { Sparkles, ArrowRight, Loader2 } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'

const store = useMorphStore()

function onSubmit() {
  store.submitMorph()
}
</script>

<template>
  <section class="wm-surface rounded-xl p-4">
    <form @submit.prevent="onSubmit" class="flex flex-col sm:flex-row gap-2.5">
      <div class="relative flex-1">
        <Sparkles class="w-4 h-4 wm-text-muted absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
        <input
          v-model="store.prompt"
          type="text"
          placeholder="Describe your operational goal... e.g. 'Investigate today's failed UPI transactions'"
          class="w-full rounded-lg wm-inset pl-10 pr-4 py-2.5 text-sm placeholder:opacity-60 focus:outline-none focus:ring-2 focus:ring-zinc-400/50"
        />
      </div>
      <button
        type="submit"
        :disabled="store.isMorphing"
        class="wm-btn-primary inline-flex items-center justify-center gap-2 rounded-lg disabled:opacity-50 px-5 py-2.5 text-sm font-semibold transition cursor-pointer"
      >
        <Loader2 v-if="store.isMorphing" class="w-4 h-4 animate-spin" />
        <template v-else>
          Morph Interface <ArrowRight class="w-4 h-4" />
        </template>
      </button>
    </form>

    <div class="mt-3 flex flex-wrap items-center gap-2">
      <span class="text-[11px] uppercase tracking-wider wm-text-muted font-semibold">Demo Scenarios:</span>
      <button
        v-for="scenario in store.scenarios"
        :key="scenario.id"
        type="button"
        @click="store.runScenario(scenario)"
        class="text-xs px-3 py-1 rounded-full wm-btn-ghost transition cursor-pointer"
      >
        {{ scenario.label }}
      </button>
    </div>
  </section>
</template>