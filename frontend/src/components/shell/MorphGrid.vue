<script setup>
import { Pin, EyeOff } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'
import { useAdaptiveLayout } from '../../composables/useAdaptiveLayout'
import { widgetRegistry } from '../../registry/widgetRegistry'

const store = useMorphStore()
const { theme, gridClasses, widgetSpanClass } = useAdaptiveLayout(store)

function isHighlighted(widget) {
  if (!store.activeStep || store.activeStep === 'all') return false
  return widget.step === store.activeStep
}
</script>

<template>
  <div v-if="store.manifest && store.opsData">
    <TransitionGroup name="morph" tag="div" :class="gridClasses">
      <article
        v-for="widget in store.visibleWidgets"
        :key="widget.id"
        :class="[
          'wm-card rounded-xl flex flex-col transition-all duration-300',
          theme.cardClass,
          widgetSpanClass(widget.span),
          isHighlighted(widget) ? 'ring-2 ring-indigo-400/90' : ''
        ]"
      >
        <!-- Widget Card Header -->
        <header class="flex items-center justify-between gap-2 pb-2.5 mb-2.5 border-b border-slate-800/80">
          <div class="flex items-center gap-2 min-w-0">
            <span
              v-if="store.isMorphed"
              class="text-[10px] font-bold px-1.5 py-0.5 rounded bg-indigo-950 text-indigo-300 border border-indigo-700/50 shrink-0"
            >
              P{{ widget.priority }}
            </span>
            <h2 class="font-semibold truncate text-sm">{{ widget.title }}</h2>
          </div>

          <div class="flex items-center gap-1.5 shrink-0">
            <!-- Real-time Adaptation Controls (Pin / Hide) -->
            <template v-if="store.isMorphed">
              <button
                type="button"
                @click="store.sendWidgetFeedback(widget.id, 'pin')"
                class="p-1 rounded border border-slate-700/80 text-slate-400 hover:text-indigo-300 hover:border-indigo-500 transition cursor-pointer"
                title="Pin widget to Priority 1 for this task"
              >
                <Pin class="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                @click="store.sendWidgetFeedback(widget.id, 'hide')"
                class="p-1 rounded border border-slate-700/80 text-slate-400 hover:text-rose-300 hover:border-rose-500 transition cursor-pointer"
                title="Hide widget from this task workspace"
              >
                <EyeOff class="w-3.5 h-3.5" />
              </button>
            </template>

            <span class="text-[10px] uppercase tracking-wider px-2 py-0.5 rounded border shrink-0" :class="theme.badgeClass">
              {{ widget.category }}
            </span>
          </div>
        </header>

        <!-- Dynamic Registered Widget Component -->
        <div class="flex-1 min-h-0">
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