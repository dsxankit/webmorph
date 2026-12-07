<script setup>
import { computed, watch, nextTick } from 'vue'
import { Pin, EyeOff } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'
import { useAdaptiveLayout } from '../../composables/useAdaptiveLayout'
import { widgetRegistry } from '../../registry/widgetRegistry'

const store = useMorphStore()
const { theme, gridClasses, widgetSpanClass } = useAdaptiveLayout(store)

// Static Menus (default dashboard) filter widgets by selected category
const displayedWidgets = computed(() => {
  const all = store.visibleWidgets
  if (
    store.manifest?.navigation?.type === 'categories' &&
    store.activeStep &&
    store.activeStep !== 'all'
  ) {
    return all.filter((w) => w.step === store.activeStep)
  }
  return all
})

function isHighlighted(widget) {
  if (!store.isMorphed || !store.activeStep || store.activeStep === 'all') return false
  return widget.step === store.activeStep
}

// Morphed Task Sequence / Emergency / Outline / Wizard smoothly scrolls to matching widget
watch(
  () => store.stepClickSeq,
  async () => {
    if (!store.isMorphed || !store.activeStep) return
    await nextTick()
    const target = document.querySelector(`[data-wm-step="${store.activeStep}"]`)
    if (target) {
      target.scrollIntoView({ behavior: 'smooth', block: 'center' })
    }
  }
)
</script>

<template>
  <div v-if="store.manifest && store.opsData">
    <TransitionGroup name="morph" tag="div" :class="gridClasses">
      <article
        v-for="widget in store.displayedWidgets"
        :key="widget.id"
        :data-wm-step="widget.step"
        :class="[
          'wm-card rounded-xl flex flex-col transition-all duration-300',
          theme.cardAccent,
          widgetSpanClass(widget.span),
          isHighlighted(widget) ? 'wm-card-active' : ''
        ]"
      >
        <!-- Widget Card Header -->
        <header class="flex items-center justify-between gap-2 pb-2.5 mb-3 border-b wm-divider">
          <div class="flex items-center gap-2 min-w-0">
            <span
              v-if="store.isMorphed"
              class="text-[10px] font-bold px-1.5 py-0.5 rounded wm-btn-primary shrink-0"
            >
              P{{ widget.priority }}
            </span>
            <h2 class="font-semibold truncate text-sm tracking-tight">{{ widget.title }}</h2>
          </div>

          <div class="flex items-center gap-1.5 shrink-0">
            <template v-if="store.isMorphed">
              <button
                type="button"
                @click="store.sendWidgetFeedback(widget.id, 'pin')"
                class="p-1 rounded wm-btn-ghost transition cursor-pointer"
                title="Pin widget to Priority 1 for this task"
              >
                <Pin class="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                @click="store.sendWidgetFeedback(widget.id, 'hide')"
                class="p-1 rounded wm-btn-ghost hover:text-rose-600 transition cursor-pointer"
                title="Hide widget from this task workspace"
              >
                <EyeOff class="w-3.5 h-3.5" />
              </button>
            </template>

            <span class="text-[10px] uppercase tracking-wider px-2 py-0.5 rounded border shrink-0 font-medium" :class="theme.badgeClass">
              {{ widget.category }}
            </span>
          </div>
        </header>

        <!-- Dynamic Registered Widget Component -->
        <div class="wm-widget-body flex-1 min-h-0">
          <component
            :is="widgetRegistry[widget.id]"
            :ops-data="store.opsData"
            :widget-props="widget.props"
            :controls="store.allowedControls"
            :density="store.manifest.layout.density"
            :high-contrast="store.manifest.layout.high_contrast"
          />
        </div>
      </article>
    </TransitionGroup>
  </div>
</template>