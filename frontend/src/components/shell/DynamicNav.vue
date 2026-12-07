<script setup>
import { computed } from 'vue'
import { AlertOctagon, ChevronLeft, ChevronRight, Layers } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'

const store = useMorphStore()

const nav = computed(() => store.manifest?.navigation)
const currentStepIndex = computed(() => {
  if (!nav.value) return 0
  const idx = nav.value.steps.indexOf(store.activeStep)
  return idx >= 0 ? idx : 0
})

function formatLabel(step) {
  return step.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
}

function goWizard(delta) {
  if (!nav.value) return
  const nextIdx = currentStepIndex.value + delta
  if (nextIdx >= 0 && nextIdx < nav.value.steps.length) {
    store.setActiveStep(nav.value.steps[nextIdx])
  }
}
</script>

<template>
  <nav v-if="nav" class="wm-surface rounded-xl p-3">
    <!-- 1. Default Static Category Tabs -->
    <div v-if="nav.type === 'categories'" class="flex flex-wrap items-center gap-1.5">
      <span class="text-xs wm-text-muted flex items-center gap-1 mr-2 font-medium">
        <Layers class="w-3.5 h-3.5" /> Static Menus:
      </span>
      <button
        type="button"
        @click="store.setActiveStep('all')"
        :class="[
          'px-2.5 py-1 rounded-md text-xs transition cursor-pointer',
          store.activeStep === 'all' ? 'wm-btn-primary font-semibold' : 'wm-text-muted hover:opacity-100'
        ]"
      >
        All (16)
      </button>
      <button
        v-for="step in nav.steps"
        :key="step"
        type="button"
        @click="store.setActiveStep(step.toLowerCase().replace(/ /g, '_'))"
        :class="[
          'px-2.5 py-1 rounded-md text-xs transition cursor-pointer',
          store.activeStep === step.toLowerCase().replace(/ /g, '_')
            ? 'wm-btn-primary font-semibold'
            : 'wm-text-muted hover:opacity-100'
        ]"
      >
        {{ step }}
      </button>
    </div>

    <!-- 2. Workflow Stepper -->
    <div v-else-if="nav.type === 'workflow'" class="flex flex-wrap items-center gap-2">
      <span class="text-[11px] uppercase tracking-wider font-semibold text-blue-600 dark:text-blue-400 mr-1">
        Task Sequence:
      </span>
      <template v-for="(step, idx) in nav.steps" :key="step">
        <button
          type="button"
          @click="store.setActiveStep(step)"
          :class="[
            'flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer',
            store.activeStep === step ? 'wm-btn-primary' : 'wm-btn-ghost'
          ]"
        >
          <span class="w-4 h-4 rounded-full bg-current/15 flex items-center justify-center text-[10px] font-bold">
            {{ idx + 1 }}
          </span>
          {{ formatLabel(step) }}
        </button>
        <span v-if="idx < nav.steps.length - 1" class="wm-text-muted text-xs">→</span>
      </template>
    </div>

    <!-- 3. Emergency Strip -->
    <div v-else-if="nav.type === 'emergency'" class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex items-center gap-2 text-rose-600 dark:text-rose-400 text-xs font-bold uppercase tracking-wider">
        <AlertOctagon class="w-4 h-4 animate-pulse" /> Emergency Response Strip
      </div>
      <div class="flex flex-wrap items-center gap-2">
        <button
          v-for="(step, idx) in nav.steps"
          :key="step"
          type="button"
          @click="store.setActiveStep(step)"
          :class="[
            'px-3 py-1 rounded-md text-xs font-bold uppercase border transition cursor-pointer',
            store.activeStep === step
              ? 'bg-rose-600 text-white border-rose-600'
              : 'bg-rose-500/10 text-rose-600 dark:text-rose-300 border-rose-500/30 hover:border-rose-500'
          ]"
        >
          {{ idx + 1 }}. {{ formatLabel(step) }}
        </button>
      </div>
    </div>

    <!-- 4. Executive Outline -->
    <div v-else-if="nav.type === 'outline'" class="flex flex-wrap items-center gap-2.5">
      <span class="text-xs font-semibold text-emerald-700 dark:text-emerald-400 uppercase tracking-wider">
        Executive Outline:
      </span>
      <button
        v-for="step in nav.steps"
        :key="step"
        type="button"
        @click="store.setActiveStep(step)"
        :class="[
          'px-3 py-1 rounded-full text-xs font-medium transition cursor-pointer',
          store.activeStep === step
            ? 'bg-emerald-600 text-white'
            : 'wm-btn-ghost'
        ]"
      >
        {{ formatLabel(step) }}
      </button>
    </div>

    <!-- 5. Accessible Guided Wizard -->
    <div v-else-if="nav.type === 'wizard'" class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <p class="text-xs uppercase tracking-wider text-yellow-300 font-bold">
          Guided Step {{ currentStepIndex + 1 }} of {{ nav.steps.length }}
        </p>
        <p class="text-lg font-bold text-white">{{ formatLabel(store.activeStep) }}</p>
      </div>
      <div class="flex items-center gap-2">
        <button
          type="button"
          :disabled="currentStepIndex === 0"
          @click="goWizard(-1)"
          class="inline-flex items-center gap-1 px-4 py-2 rounded-lg border-2 border-yellow-400 text-yellow-300 font-bold disabled:opacity-40 cursor-pointer"
        >
          <ChevronLeft class="w-4 h-4" /> Previous
        </button>
        <button
          type="button"
          :disabled="currentStepIndex >= nav.steps.length - 1"
          @click="goWizard(1)"
          class="inline-flex items-center gap-1 px-4 py-2 rounded-lg bg-yellow-400 text-black font-bold disabled:opacity-40 cursor-pointer"
        >
          Next Step <ChevronRight class="w-4 h-4" />
        </button>
      </div>
    </div>
  </nav>
</template>