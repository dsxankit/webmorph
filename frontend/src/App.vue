<script setup>
import { onMounted } from 'vue'
import { useMorphStore } from './stores/morphStore'
import { useAdaptiveLayout } from './composables/useAdaptiveLayout'

import ContextBar from './components/shell/ContextBar.vue'
import IntentBar from './components/shell/IntentBar.vue'
import DynamicNav from './components/shell/DynamicNav.vue'
import MorphExplainer from './components/shell/MorphExplainer.vue'
import MorphGrid from './components/shell/MorphGrid.vue'

const store = useMorphStore()
const { rootThemeClass, densityClass, viewportFrameClass } = useAdaptiveLayout(store)

onMounted(() => {
  store.init()
})
</script>

<template>
  <div class="wm-shell min-h-screen transition-colors duration-200" :class="[rootThemeClass, densityClass]">
    <ContextBar />

    <!-- Toast feedback banner -->
    <div
      v-if="store.toast"
      class="fixed bottom-5 right-5 z-50 max-w-sm rounded-xl border px-4 py-3 text-xs font-semibold shadow-lg"
      :class="
        store.toast.type === 'error'
          ? 'bg-rose-600 border-rose-700 text-white'
          : 'wm-btn-primary border-transparent'
      "
    >
      {{ store.toast.message }}
    </div>

    <main class="px-4 py-5">
      <div class="space-y-4 transition-all duration-300" :class="viewportFrameClass">
        <IntentBar />

        <div
          v-if="store.error"
          class="rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-600 dark:text-rose-300"
        >
          {{ store.error }}
        </div>

        <DynamicNav />
        <MorphExplainer />
        <MorphGrid />
      </div>
    </main>
  </div>
</template>