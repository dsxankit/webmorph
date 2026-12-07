<script setup>
import { onMounted, onUnmounted } from 'vue'
import { X, Cpu, Sliders, Layers, ShieldCheck, BookOpen } from 'lucide-vue-next'

const props = defineProps({
  open: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['close'])

function onKeydown(e) {
  if (e.key === 'Escape' && props.open) {
    emit('close')
  }
}

onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <div
    v-if="open"
    class="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-xs p-4"
    role="dialog"
    aria-modal="true"
    aria-labelledby="wm-guide-title"
    @click.self="emit('close')"
  >
    <div class="wm-surface w-full max-w-3xl max-h-[85vh] rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <!-- Modal Header -->
      <div class="flex items-center justify-between gap-3 px-5 py-4 border-b wm-divider shrink-0">
        <div class="flex items-center gap-2.5">
          <BookOpen class="w-5 h-5 wm-text-secondary" />
          <div>
            <h2 id="wm-guide-title" class="text-base font-bold leading-tight">WebMorph Quick Guide & Terminology</h2>
            <p class="text-xs wm-text-muted">How intent-driven interface morphing, controls, and FinTech metrics work</p>
          </div>
        </div>
        <button
          type="button"
          @click="emit('close')"
          class="p-1.5 rounded-lg wm-btn-ghost transition cursor-pointer"
          aria-label="Close guide"
        >
          <X class="w-4 h-4" />
        </button>
      </div>

      <!-- Scrollable Modal Body -->
      <div class="p-5 overflow-y-auto space-y-5 text-xs sm:text-sm">
        <!-- 1. How It Works -->
        <section class="space-y-2">
          <h3 class="text-xs font-bold uppercase tracking-wider wm-text-muted flex items-center gap-1.5">
            <Cpu class="w-3.5 h-3.5" /> How WebMorph Works
          </h3>
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
            <div class="rounded-xl wm-inset p-3 space-y-1">
              <p class="font-bold text-xs">1. Intent Classification</p>
              <p class="text-xs wm-text-secondary leading-relaxed">
                Local Ollama (<code>qwen3:4b-instruct</code>) classifies your prompt into 1 of 5 operational workflows. If offline, a Python keyword fallback takes over automatically.
              </p>
            </div>
            <div class="rounded-xl wm-inset p-3 space-y-1">
              <p class="font-bold text-xs">2. Policy & UI Manifest</p>
              <p class="text-xs wm-text-secondary leading-relaxed">
                FastAPI enforces deterministic rules (<strong>Accessibility &gt; Urgency &gt; Device</strong>) and returns a validated JSON <code>UIManifest</code>. The LLM never generates raw HTML or JS.
              </p>
            </div>
            <div class="rounded-xl wm-inset p-3 space-y-1">
              <p class="font-bold text-xs">3. Live Morph & Learning</p>
              <p class="text-xs wm-text-secondary leading-relaxed">
                Vue renders only task-relevant widgets, swaps navigation structure, and persists your <strong>Pin</strong> / <strong>Hide</strong> preferences in SQLite for future morphs.
              </p>
            </div>
          </div>
        </section>

        <!-- 2. Top Bar Controls -->
        <section class="space-y-2">
          <h3 class="text-xs font-bold uppercase tracking-wider wm-text-muted flex items-center gap-1.5">
            <Sliders class="w-3.5 h-3.5" /> Top Bar Controls
          </h3>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
            <div class="rounded-xl wm-inset p-3">
              <p class="font-bold">Desktop / Mobile</p>
              <p class="wm-text-secondary mt-0.5">Simulates device context. Mobile collapses the grid to a focused single-column phone viewport and trims secondary panels.</p>
            </div>
            <div class="rounded-xl wm-inset p-3">
              <p class="font-bold">Urgency (Low / Normal / High)</p>
              <p class="wm-text-secondary mt-0.5"><strong>Low</strong> gives spacious executive views; <strong>Normal</strong> uses step-by-step workflows; <strong>High</strong> injects the red Alert Banner and emergency failover strip.</p>
            </div>
            <div class="rounded-xl wm-inset p-3">
              <p class="font-bold">Accessibility Toggle</p>
              <p class="wm-text-secondary mt-0.5">Highest-priority override. Switches to a high-contrast black/yellow theme, guided 1-step wizard, and large action cards instead of dense tables.</p>
            </div>
            <div class="rounded-xl wm-inset p-3">
              <p class="font-bold">16-Widget Default & Reset Data</p>
              <p class="wm-text-secondary mt-0.5">Restores the cluttered 16-widget baseline or resets the 520 synthetic SQLite transactions back to the active UPI outage state.</p>
            </div>
          </div>
        </section>

        <!-- 3. Interface Badges & Adaptation -->
        <section class="space-y-2">
          <h3 class="text-xs font-bold uppercase tracking-wider wm-text-muted flex items-center gap-1.5">
            <Layers class="w-3.5 h-3.5" /> Explainer Badges & Feedback Loop
          </h3>
          <ul class="space-y-2 text-xs wm-text-secondary">
            <li class="rounded-lg wm-inset px-3 py-2">
              <strong class="text-[var(--wm-text)]">Engine Badge (<code>default</code> / <code>llm</code> / <code>deterministic</code>):</strong>
              Shows whether the layout came from the static baseline, live local Ollama, or the Python fallback engine, along with its confidence score.
            </li>
            <li class="rounded-lg wm-inset px-3 py-2">
              <strong class="text-[var(--wm-text)]">Noise Reduction % & Priority (<code>P1</code>–<code>P5</code>):</strong>
              Measures how many irrelevant widgets were removed from the 16-widget baseline and ranks remaining cards by task relevance.
            </li>
            <li class="rounded-lg wm-inset px-3 py-2">
              <strong class="text-[var(--wm-text)]">Pin / Hide & Reset Learned:</strong>
              Clicking Pin promotes a widget to <strong>P1</strong>; clicking Hide removes it from that intent. Preferences save to SQLite until you click <strong>Reset Learned</strong>.
            </li>
          </ul>
        </section>

        <!-- 4. FinTech Operations Glossary -->
        <section class="space-y-2">
          <h3 class="text-xs font-bold uppercase tracking-wider wm-text-muted flex items-center gap-1.5">
            <ShieldCheck class="w-3.5 h-3.5" /> FinTech Operations Glossary
          </h3>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
            <div class="rounded-lg wm-inset px-3 py-2">
              <p class="font-bold">UPI 504 Timeout</p>
              <p class="wm-text-secondary">Simulated payment gateway outage in the seeded dataset causing elevated failure rates and &gt;1000 ms SLA latency breaches.</p>
            </div>
            <div class="rounded-lg wm-inset px-3 py-2">
              <p class="font-bold">Gateway Failover</p>
              <p class="wm-text-secondary">Switches degraded traffic to a backup route (<code>NPCI-Backup-IN-South</code>), restoring gateway health in SQLite.</p>
            </div>
            <div class="rounded-lg wm-inset px-3 py-2">
              <p class="font-bold">Bulk Retry</p>
              <p class="wm-text-secondary">Reprocesses failed transactions in batches and records every state change in the <code>Compliance Audit Trail</code>.</p>
            </div>
            <div class="rounded-lg wm-inset px-3 py-2">
              <p class="font-bold">T+0 Settlement & Export</p>
              <p class="wm-text-secondary">Same-day merchant payout totals available as real downloadable CSV/JSON reports from the Export Center.</p>
            </div>
          </div>
        </section>
      </div>

      <!-- Modal Footer -->
      <div class="flex items-center justify-between gap-2 px-5 py-3 border-t wm-divider shrink-0 text-xs">
        <span class="wm-text-muted">Press <kbd class="px-1.5 py-0.5 rounded wm-inset font-mono">Esc</kbd> to close</span>
        <button
          type="button"
          @click="emit('close')"
          class="wm-btn-primary px-4 py-1.5 rounded-lg font-semibold transition cursor-pointer"
        >
          Got it
        </button>
      </div>
    </div>
  </div>
</template>