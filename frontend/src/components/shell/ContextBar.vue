<script setup>
import { Monitor, Smartphone, AlertTriangle, Eye, RotateCcw, Database } from 'lucide-vue-next'
import { useMorphStore } from '../../stores/morphStore'

const store = useMorphStore()
</script>

<template>
  <header class="border-b border-slate-800/90 bg-slate-900/80 backdrop-blur sticky top-0 z-30">
    <div class="max-w-7xl mx-auto px-4 py-2.5 flex flex-wrap items-center justify-between gap-3">
      <!-- Brand -->
      <div class="flex items-center gap-2.5">
        <div class="h-8 w-8 rounded-lg bg-indigo-600 flex items-center justify-center font-black text-white text-sm">
          WM
        </div>
        <div>
          <h1 class="text-sm font-bold tracking-tight leading-none">WebMorph</h1>
          <p class="text-[11px] text-slate-400">Payment & Incident Command Center</p>
        </div>
      </div>

      <!-- Context Simulator Toggles -->
      <div class="flex flex-wrap items-center gap-2 text-xs">
        <!-- Device Simulator -->
        <div class="inline-flex rounded-lg border border-slate-700 bg-slate-950 p-0.5">
          <button
            type="button"
            @click="store.updateContext({ device: 'desktop' })"
            :class="[
              'flex items-center gap-1 px-2.5 py-1 rounded-md transition',
              store.context.device === 'desktop' ? 'bg-indigo-600 text-white font-semibold' : 'text-slate-400 hover:text-white'
            ]"
          >
            <Monitor class="w-3.5 h-3.5" /> Desktop
          </button>
          <button
            type="button"
            @click="store.updateContext({ device: 'mobile' })"
            :class="[
              'flex items-center gap-1 px-2.5 py-1 rounded-md transition',
              store.context.device === 'mobile' ? 'bg-indigo-600 text-white font-semibold' : 'text-slate-400 hover:text-white'
            ]"
          >
            <Smartphone class="w-3.5 h-3.5" /> Mobile
          </button>
        </div>

        <!-- Urgency Simulator -->
        <div class="inline-flex rounded-lg border border-slate-700 bg-slate-950 p-0.5">
          <button
            v-for="level in ['low', 'normal', 'high']"
            :key="level"
            type="button"
            @click="store.updateContext({ urgency: level })"
            :class="[
              'flex items-center gap-1 px-2.5 py-1 rounded-md capitalize transition',
              store.context.urgency === level
                ? level === 'high'
                  ? 'bg-rose-600 text-white font-semibold'
                  : 'bg-slate-700 text-white font-semibold'
                : 'text-slate-400 hover:text-white'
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
            'flex items-center gap-1.5 px-3 py-1.5 rounded-lg border font-medium transition',
            store.context.accessibility
              ? 'bg-yellow-400 text-black border-yellow-300 font-bold'
              : 'bg-slate-950 text-slate-300 border-slate-700 hover:border-slate-500'
          ]"
        >
          <Eye class="w-3.5 h-3.5" />
          {{ store.context.accessibility ? 'Accessibility: ON' : 'Accessibility' }}
        </button>

        <!-- Reset Default 16-Widget Dashboard -->
        <button
          type="button"
          @click="store.loadDefault()"
          class="flex items-center gap-1 px-2.5 py-1.5 rounded-lg border border-slate-700 bg-slate-950 text-slate-300 hover:text-white hover:border-slate-500 transition"
          title="Restore all 16 default dashboard widgets"
        >
          <RotateCcw class="w-3.5 h-3.5" /> 16-Widget Default
        </button>

        <!-- Reset Synthetic Seed Data -->
        <button
          type="button"
          @click="store.resetDemoData()"
          :disabled="store.actionBusy"
          class="flex items-center gap-1 px-2.5 py-1.5 rounded-lg border border-slate-700 bg-slate-950 text-slate-400 hover:text-emerald-300 hover:border-emerald-700 transition"
          title="Reset SQLite synthetic payment incident data"
        >
          <Database class="w-3.5 h-3.5" /> Reset Data
        </button>
      </div>
    </div>
  </header>
</template>