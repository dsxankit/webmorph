<script setup>
import { computed } from 'vue'
import { Info, Cpu, ThumbsUp, ThumbsDown, RotateCcw } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'

const store = useMorphStore()
const m = computed(() => store.manifest)
const hasUserOverrides = computed(() =>
  (m.value?.adaptation_applied || []).some((note) => note.includes('user_pinned') || note.includes('user_dismissed'))
)
</script>

<template>
  <section v-if="m" class="rounded-xl border border-slate-800 bg-slate-900/75 p-4 space-y-3">
    <div class="flex flex-wrap items-start justify-between gap-3">
      <div class="flex items-start gap-2.5 max-w-3xl">
        <Info class="w-4 h-4 text-indigo-400 mt-0.5 shrink-0" />
        <div>
          <div class="flex flex-wrap items-center gap-2 mb-1">
            <span class="text-xs font-bold uppercase tracking-wider text-indigo-300">Why this layout?</span>
            <span class="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-300 font-mono">
              intent: {{ m.intent }}
            </span>
            <span class="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-300 flex items-center gap-1">
              <Cpu class="w-3 h-3" /> {{ m.source }} ({{ Math.round(m.confidence * 100) }}%)
            </span>
            <span
              v-if="m.extracted_filters?.gateway"
              class="text-[11px] px-2 py-0.5 rounded bg-amber-950/80 border border-amber-600/40 text-amber-300"
            >
              filter: {{ m.extracted_filters.gateway }}
            </span>
          </div>
          <p class="text-xs sm:text-sm text-slate-300 leading-relaxed">{{ m.explanation }}</p>
        </div>
      </div>

      <!-- Layout Feedback & Learned Override Controls -->
      <div v-if="store.isMorphed" class="flex flex-col items-end gap-2">
        <div class="flex items-center gap-1.5 text-xs">
          <span class="text-slate-400 mr-1">Layout helpful?</span>
          <button
            type="button"
            @click="store.rateLayout('upvote')"
            class="inline-flex items-center gap-1 px-2.5 py-1 rounded-md border border-slate-700 bg-slate-950 text-slate-300 hover:border-emerald-500 hover:text-emerald-300 transition cursor-pointer"
          >
            <ThumbsUp class="w-3.5 h-3.5" /> Yes
          </button>
          <button
            type="button"
            @click="store.rateLayout('downvote')"
            class="inline-flex items-center gap-1 px-2.5 py-1 rounded-md border border-slate-700 bg-slate-950 text-slate-300 hover:border-rose-500 hover:text-rose-300 transition cursor-pointer"
          >
            <ThumbsDown class="w-3.5 h-3.5" /> Tune
          </button>
          <button
            v-if="hasUserOverrides"
            type="button"
            @click="store.resetIntentPreferences()"
            class="inline-flex items-center gap-1 px-2.5 py-1 rounded-md border border-amber-700/60 bg-amber-950/40 text-amber-300 hover:bg-amber-900/50 transition cursor-pointer"
            title="Clear pinned/hidden widget overrides for this intent"
          >
            <RotateCcw class="w-3.5 h-3.5" /> Reset Learned
          </button>
        </div>

        <div v-if="m.adaptation_applied?.length" class="flex flex-wrap gap-1.5 max-w-md justify-end">
          <span
            v-for="(note, idx) in m.adaptation_applied"
            :key="idx"
            class="text-[11px] px-2 py-0.5 rounded-md bg-indigo-950/70 border border-indigo-700/40 text-indigo-200"
          >
            {{ note }}
          </span>
        </div>
      </div>
    </div>

    <!-- Live Calculated Transformation Metrics -->
    <div class="grid grid-cols-2 sm:grid-cols-4 gap-2.5 pt-2 border-t border-slate-800/80">
      <div class="rounded-lg bg-slate-950/80 border border-slate-800 px-3 py-2">
        <p class="text-[11px] text-slate-400">Visible Widgets</p>
        <p class="text-base font-bold text-white">
          {{ m.metrics.visible_widgets }}
          <span class="text-xs font-normal text-slate-500">/ {{ m.metrics.default_widgets }}</span>
        </p>
      </div>
      <div class="rounded-lg bg-slate-950/80 border border-slate-800 px-3 py-2">
        <p class="text-[11px] text-slate-400">Irrelevant Hidden</p>
        <p class="text-base font-bold text-emerald-400">
          {{ m.metrics.hidden_irrelevant_widgets }}
          <span class="text-xs font-normal text-slate-500">({{ m.metrics.noise_reduction_pct }}% less noise)</span>
        </p>
      </div>
      <div class="rounded-lg bg-slate-950/80 border border-slate-800 px-3 py-2">
        <p class="text-[11px] text-slate-400">Navigation Steps</p>
        <p class="text-base font-bold text-white">
          {{ m.metrics.navigation_steps }}
          <span class="text-xs font-normal text-slate-500 capitalize">({{ m.navigation.type }})</span>
        </p>
      </div>
      <div class="rounded-lg bg-slate-950/80 border border-slate-800 px-3 py-2">
        <p class="text-[11px] text-slate-400">Primary Task</p>
        <p
          :class="[
            'text-base font-bold',
            m.metrics.primary_task_status === 'Prioritized' ? 'text-emerald-400' : 'text-amber-400'
          ]"
        >
          {{ m.metrics.primary_task_status }}
        </p>
      </div>
    </div>
  </section>
</template>