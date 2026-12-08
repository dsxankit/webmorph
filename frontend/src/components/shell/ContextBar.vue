<script setup>
import { ref } from 'vue'
import { Monitor, Smartphone, AlertTriangle, Eye, RotateCcw, Database, Sun, Moon, HelpCircle } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'
import GuideModal from './GuideModal.vue'

const store = useMorphStore()
const showGuide = ref(false)
</script>

<template>
  <div class="sticky top-0 z-30">
    <header class="wm-header backdrop-blur-md sticky top-0 z-30 transition-colors">
      <div class="max-w-7xl mx-auto px-4 py-2.5 flex flex-wrap items-center justify-between gap-3">
        <!-- Brand -->
        <div class="flex items-center gap-2.5">
          <div class="h-8 w-8 rounded-lg wm-btn-primary flex items-center justify-center font-black text-xs tracking-tight">
            WM
          </div>
          <div>
            <h1 class="text-sm font-bold tracking-tight leading-none">WebMorph</h1>
            <p class="text-[11px] wm-text-muted mt-0.5">Payment & Incident Command Center</p>
          </div>
        </div>

        <!-- Context Simulator + Theme + Guide -->
        <div class="flex flex-wrap items-center gap-2 text-xs">
          <!-- Device Simulator -->
          <div class="inline-flex rounded-lg wm-inset p-0.5">
            <button
              type="button"
              @click="store.updateContext({ device: 'desktop' })"
              :class="[
                'flex items-center gap-1 px-2.5 py-1 rounded-md transition cursor-pointer',
                store.context.device === 'desktop' ? 'wm-btn-primary font-semibold' : 'wm-text-muted hover:opacity-100'
              ]"
            >
              <Monitor class="w-3.5 h-3.5" /> Desktop
            </button>
            <button
              type="button"
              @click="store.updateContext({ device: 'mobile' })"
              :class="[
                'flex items-center gap-1 px-2.5 py-1 rounded-md transition cursor-pointer',
                store.context.device === 'mobile' ? 'wm-btn-primary font-semibold' : 'wm-text-muted hover:opacity-100'
              ]"
            >
              <Smartphone class="w-3.5 h-3.5" /> Mobile
            </button>
          </div>

          <!-- Urgency Simulator -->
          <div class="inline-flex items-center rounded-lg wm-inset p-0.5">
            <span class="px-2 text-[10px] font-semibold uppercase tracking-wider wm-text-muted">Urgency</span>
            <button
              v-for="level in ['low', 'normal', 'high']"
              :key="level"
              type="button"
              @click="store.updateContext({ urgency: level })"
              :class="[
                'flex items-center gap-1 px-2.5 py-1 rounded-md capitalize transition cursor-pointer',
                store.context.urgency === level
                  ? level === 'high'
                    ? 'bg-rose-600 text-white font-semibold'
                    : 'wm-btn-primary font-semibold'
                  : 'wm-text-muted'
              ]"
            >
              <AlertTriangle v-if="level === 'high'" class="w-3.5 h-3.5" />
              {{ level }}
            </button>
          </div>

          <!-- Accessibility Toggle -->
          <button
            type="button"
            @click="store.updateContext({ accessibility: !store.context.accessibility })"
            :class="[
              'flex items-center gap-1.5 px-3 py-1.5 rounded-lg border font-medium transition cursor-pointer',
              store.context.accessibility
                ? 'bg-yellow-400 text-black border-yellow-300 font-bold'
                : 'wm-btn-ghost'
            ]"
          >
            <Eye class="w-3.5 h-3.5" />
            {{ store.context.accessibility ? 'Accessibility: ON' : 'Accessibility' }}
          </button>

          <!-- Light / Dark Mode Toggle -->
          <button
            type="button"
            @click="store.toggleColorMode()"
            class="flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg wm-btn-ghost transition cursor-pointer"
            :title="store.context.accessibility ? 'Theme saved (Accessibility High-Contrast is currently overriding)' : 'Switch between Light and Dark mode'"
          >
            <Sun v-if="store.colorMode === 'dark'" class="w-3.5 h-3.5 text-amber-400" />
            <Moon v-else class="w-3.5 h-3.5" />
            <span>{{ store.colorMode === 'dark' ? 'Light' : 'Dark' }}</span>
          </button>

          <!-- Reset Synthetic Seed Data -->
          <button
            type="button"
            @click="store.resetDemoData()"
            :disabled="store.actionBusy"
            class="flex items-center gap-1 px-2.5 py-1.5 rounded-lg wm-btn-ghost transition cursor-pointer disabled:opacity-50"
            title="Reset SQLite synthetic payment incident data"
          >
            <Database class="w-3.5 h-3.5" /> Reset Data
          </button>

          <!-- Reset Default 16-Widget Dashboard -->
          <button
            type="button"
            @click="store.loadDefault()"
            class="flex items-center justify-center p-1.5 rounded-lg wm-btn-ghost transition cursor-pointer"
            title="Restore all 16 default dashboard widgets"
            aria-label="Restore all 16 default dashboard widgets"
          >
            <RotateCcw class="w-3.5 h-3.5" />
          </button>

          <!-- Quick Guide Modal Trigger -->
          <button
            type="button"
            @click="showGuide = true"
            class="flex items-center gap-1 px-2.5 py-1.5 rounded-lg wm-btn-ghost transition cursor-pointer"
            title="Open WebMorph Quick Guide & Terminology"
          >
            <HelpCircle class="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </header>
    <GuideModal :open="showGuide" @close="showGuide = false" />
  </div>
  
</template>