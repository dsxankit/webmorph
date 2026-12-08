<script setup>
import { computed } from 'vue'
import { Info, Cpu, ThumbsUp, ThumbsDown, RotateCcw } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'

const store = useMorphStore()
const m = computed(() => store.manifest)
const hasUserOverrides = computed(() =>
  (m.value?.adaptation_applied || []).some((note) => note.includes('user_pinned') || note.includes('user_dismissed'))
)
const displayedCount = computed(() => store.displayedWidgets.length)
const isStaticFiltered = computed(
  () => m.value?.navigation?.type === 'categories' && store.activeStep && store.activeStep !== 'all'
)
const hiddenCount = computed(() =>
  isStaticFiltered.value
    ? Math.max(0, (m.value?.metrics?.default_widgets ?? 16) - displayedCount.value)
    : (m.value?.metrics?.hidden_irrelevant_widgets ?? 0)
)
const noiseReductionPct = computed(() =>
  isStaticFiltered.value
    ? Math.round((hiddenCount.value / (m.value?.metrics?.default_widgets || 16)) * 1000) / 10
    : (m.value?.metrics?.noise_reduction_pct ?? 0)
)
</script>

<template>
  <section v-if="m" class="wm-surface rounded-xl p-4 space-y-3">
    <div class="flex flex-wrap items-start justify-between gap-3">
      <div class="flex items-start gap-2.5 max-w-3xl">
        <Info class="w-4 h-4 wm-text-muted mt-0.5 shrink-0" />
        <div>
          <div class="flex flex-wrap items-center gap-2 mb-1">
            <span class="text-xs font-bold uppercase tracking-wider">Why this layout?</span>
            <span class="text-[11px] px-2 py-0.5 rounded wm-inset font-mono wm-text-secondary">
              intent: {{ m.intent }}
            </span>
            <span class="text-[11px] px-2 py-0.5 rounded wm-inset wm-text-secondary flex items-center gap-1">
              <Cpu class="w-3 h-3" /> {{ m.source }} ({{ Math.round(m.confidence * 100) }}%)
            </span>
            <span
              v-if="m.extracted_filters?.gateway"
              class="text-[11px] px-2 py-0.5 rounded bg-amber-500/15 border border-amber-500/30 text-amber-700 dark:text-amber-300 font-medium"
            >
              filter: {{ m.extracted_filters.gateway }}
            </span>
          </div>
          <p class="text-xs sm:text-sm wm-text-secondary leading-relaxed">{{ m.explanation }}</p>
        </div>
      </div>

      <!-- Layout Feedback & Learned Override Controls -->
      <div v-if="store.isMorphed" class="flex flex-col items-end gap-2">
        <div class="flex items-center gap-1.5 text-xs">
          <span class="wm-text-muted mr-1">Layout helpful?</span>
          <button
            type="button"
            @click="store.rateLayout('upvote')"
            class="inline-flex items-center gap-1 px-2.5 py-1 rounded-md wm-btn-ghost transition cursor-pointer"
          >
            <ThumbsUp class="w-3.5 h-3.5" /> Yes
          </button>
          <button
            type="button"
            @click="store.rateLayout('downvote')"
            class="inline-flex items-center gap-1 px-2.5 py-1 rounded-md wm-btn-ghost transition cursor-pointer"
          >
            <ThumbsDown class="w-3.5 h-3.5" /> Tune
          </button>
          <button
            v-if="hasUserOverrides"
            type="button"
            @click="store.resetIntentPreferences()"
            class="inline-flex items-center gap-1 px-2.5 py-1 rounded-md border border-amber-500/40 bg-amber-500/10 text-amber-700 dark:text-amber-300 font-medium transition cursor-pointer"
            title="Clear pinned/hidden widget overrides for this intent"
          >
            <RotateCcw class="w-3.5 h-3.5" /> Reset Learned
          </button>
        </div>

        <div v-if="m.adaptation_applied?.length" class="flex flex-wrap gap-1.5 max-w-md justify-end">
          <span
            v-for="(note, idx) in m.adaptation_applied"
            :key="idx"
            class="text-[11px] px-2 py-0.5 rounded-md wm-inset wm-text-secondary"
          >
            {{ note }}
          </span>
        </div>
      </div>
    </div>

    <!-- Live Calculated Transformation Metrics -->
    <div class="grid grid-cols-2 sm:grid-cols-4 gap-2.5 pt-3 border-t wm-divider">
      <div class="rounded-lg wm-inset px-3 py-2">
        <p class="text-[11px] wm-text-muted">Visible Widgets</p>
        <p class="text-base font-bold">
          {{ displayedCount }}
          <span class="text-xs font-normal wm-text-muted">/ {{ m.metrics.default_widgets }}</span>
        </p>
      </div>
      <div class="rounded-lg wm-inset px-3 py-2">
        <p class="text-[11px] wm-text-muted">
          {{ isStaticFiltered ? 'Filtered Out (Manual)' : 'Irrelevant Hidden' }}
        </p>
        <p class="text-base font-bold text-emerald-700 dark:text-emerald-400">
          {{ hiddenCount }}
          <span class="text-xs font-normal wm-text-muted">({{ noiseReductionPct }}% less noise)</span>
        </p>
      </div>
      <div class="rounded-lg wm-inset px-3 py-2">
        <p class="text-[11px] wm-text-muted">Navigation Steps</p>
        <p class="text-base font-bold">
          {{ m.metrics.navigation_steps }}
          <span class="text-xs font-normal wm-text-muted capitalize">({{ m.navigation.type }})</span>
        </p>
      </div>
      <div class="rounded-lg wm-inset px-3 py-2">
        <p class="text-[11px] wm-text-muted">Primary Task</p>
        <p
          :class="[
            'text-base font-bold',
            m.metrics.primary_task_status === 'Prioritized'
              ? 'text-emerald-700 dark:text-emerald-400'
              : 'text-amber-600 dark:text-amber-400'
          ]"
        >
          {{ m.metrics.primary_task_status }}
        </p>
      </div>
    </div>
  </section>
</template>