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
  <nav v-if="nav" class="rounded-xl border border-slate-800 bg-slate-900/80 p-3">
    <!-- 1. Default Static Category Tabs (Cluttered Nav) -->
    <div v-if="nav.type === 'categories'" class="flex flex-wrap items-center gap-1.5">
      <span class="text-xs text-slate-400 flex items-center gap-1 mr-2">
        <Layers class="w-3.5 h-3.5" /> Static Menus:
      </span>
      <button
        type="button"
        @click="store.setActiveStep('all')"
        :class="[
          'px-2.5 py-1 rounded-md text-xs transition',
          store.activeStep === 'all' ? 'bg-slate-700 text-white font-semibold' : 'text-slate-400 hover:text-white'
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
          'px-2.5 py-1 rounded-md text-xs transition',
          store.activeStep === step.toLowerCase().replace(/ /g, '_')
            ? 'bg-slate-700 text-white font-semibold'
            : 'text-slate-400 hover:text-white'
        ]"
      >
        {{ step }}
      </button>
    </div>

    <!-- 2. Workflow Stepper (Investigation / Risk) -->
    <div v-else-if="nav.type === 'workflow'" class="flex flex-wrap items-center gap-2">
      <span class="text-[11px] uppercase tracking-wider font-semibold text-indigo-400 mr-1">Task Sequence:</span>
      <template v-for="(step, idx) in nav.steps" :key="step">
        <button
          type="button"
          @click="store.setActiveStep(step)"
          :class="[
            'flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium border transition cursor-pointer',
            store.activeStep === step
              ? 'bg-indigo-600 text-white border-indigo-400'
              : 'bg-slate-950 text-slate-300 border-slate-700 hover:border-indigo-500'
          ]"
        >
          <span class="w-4 h-4 rounded-full bg-black/30 flex items-center justify-center text-[10px]">
            {{ idx + 1 }}
          </span>
          {{ formatLabel(step) }}
        </button>
        <span v-if="idx < nav.steps.length - 1" class="text-slate-600 text-xs">→</span>
      </template>
    </div>

    <!-- 3. Emergency Strip (High Urgency) -->
    <div v-else-if="nav.type === 'emergency'" class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex items-center gap-2 text-rose-400 text-xs font-bold uppercase tracking-wider">
        <AlertOctagon class="w-4 h-4 animate-pulse" /> Emergency Response Strip
      </div>
      <div class="flex flex-wrap items-center gap-2">
        <button
          v-for="(step, idx) in nav.steps"
          :key="step"
          type="button"
          @click="store.setActiveStep(step)"
          :class="[
            'px-3 py-1 rounded-md text-xs font-bold uppercase border transition',
            store.activeStep === step
              ? 'bg-rose-600 text-white border-rose-400'
              : 'bg-rose-950/60 text-rose-300 border-rose-800 hover:border-rose-500'
          ]"
        >
          {{ idx + 1 }}. {{ formatLabel(step) }}
        </button>
      </div>
    </div>

    <!-- 4. Executive Outline -->
    <div v-else-if="nav.type === 'outline'" class="flex flex-wrap items-center gap-3">
      <span class="text-xs font-semibold text-emerald-400 uppercase tracking-wider">Executive Outline:</span>
      <button
        v-for="step in nav.steps"
        :key="step"
        type="button"
        @click="store.setActiveStep(step)"
        :class="[
          'px-3 py-1 rounded-full text-xs font-medium border transition',
          store.activeStep === step
            ? 'bg-emerald-600 text-white border-emerald-400'
            : 'bg-slate-950 text-slate-300 border-slate-700 hover:border-emerald-500'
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
          class="inline-flex items-center gap-1 px-4 py-2 rounded-lg border-2 border-yellow-400 text-yellow-300 font-bold disabled:opacity-40"
        >
          <ChevronLeft class="w-4 h-4" /> Previous
        </button>
        <button
          type="button"
          :disabled="currentStepIndex >= nav.steps.length - 1"
          @click="goWizard(1)"
          class="inline-flex items-center gap-1 px-4 py-2 rounded-lg bg-yellow-400 text-black font-bold disabled:opacity-40"
        >
          Next Step <ChevronRight class="w-4 h-4" />
        </button>
      </div>
    </div>
  </nav>
</template>