import { computed } from 'vue'
import defaultLayout from '../layouts/default'
import investigationLayout from '../layouts/investigation'
import emergencyLayout from '../layouts/emergency'
import executiveLayout from '../layouts/executive'
import accessibleLayout from '../layouts/accessible'

const LAYOUT_THEMES = {
  default: defaultLayout,
  investigation: investigationLayout,
  emergency: emergencyLayout,
  executive: executiveLayout,
  accessible: accessibleLayout,
}

const SPAN_CLASS_MAP = {
  1: 'lg:col-span-1',
  2: 'lg:col-span-2',
  3: 'lg:col-span-3',
  4: 'lg:col-span-4',
  5: 'lg:col-span-5',
  6: 'lg:col-span-6',
  7: 'lg:col-span-7',
  8: 'lg:col-span-8',
  9: 'lg:col-span-9',
  10: 'lg:col-span-10',
  11: 'lg:col-span-11',
  12: 'lg:col-span-12',
}

export function useAdaptiveLayout(store) {
  const theme = computed(() => {
    const template = store.manifest?.layout?.template || 'default'
    return LAYOUT_THEMES[template] || defaultLayout
  })

  const rootThemeClass = computed(() => {
    if (store.manifest?.layout?.high_contrast) return 'theme-accessible'
    return store.colorMode === 'light' ? 'theme-light' : 'theme-dark'
  })

  const densityClass = computed(() => {
    const density = store.manifest?.layout?.density || 'compact'
    return `density-${density}`
  })

  const isSingleColumn = computed(() => (store.manifest?.layout?.columns ?? 12) === 1)

  const gridClasses = computed(() =>
    isSingleColumn.value ? 'wm-grid grid grid-cols-1' : 'wm-grid grid grid-cols-1 lg:grid-cols-12'
  )

  const viewportFrameClass = computed(() => {
    if (store.context.device === 'mobile') {
      return 'max-w-md mx-auto rounded-3xl wm-surface p-3.5 shadow-xl'
    }
    return 'max-w-7xl mx-auto'
  })

  function widgetSpanClass(span) {
    if (isSingleColumn.value) return 'col-span-1'
    return `col-span-1 ${SPAN_CLASS_MAP[span] || 'lg:col-span-6'}`
  }

  return {
    theme,
    rootThemeClass,
    densityClass,
    isSingleColumn,
    gridClasses,
    viewportFrameClass,
    widgetSpanClass,
  }
}