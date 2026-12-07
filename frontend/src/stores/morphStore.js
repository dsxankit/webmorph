import { defineStore } from 'pinia'
import { apiClient } from '../api/client'

export const useMorphStore = defineStore('morph', {
  state: () => ({
    colorMode: localStorage.getItem('wm_color_mode') || 'light',
    manifest: null,
    opsData: null,
    manifest: null,
    opsData: null,
    scenarios: [],
    prompt: '',
    context: {
      device: 'desktop',
      urgency: 'normal',
      accessibility: false,
    },
    activeStep: 'all',
    stepClickSeq: 0,
    isMorphing: false,
    isLoadingOps: false,
    actionBusy: false,
    toast: null,
    error: null,
    lastExport: null,
  }),

  getters: {
    isMorphed: (state) => state.manifest && state.manifest.intent !== 'default_dashboard',
    visibleWidgets: (state) => state.manifest?.widgets ?? [],
    displayedWidgets: (state) => {
      const all = state.manifest?.widgets ?? []
      if (
        state.manifest?.navigation?.type === 'categories' &&
        state.activeStep &&
        state.activeStep !== 'all'
      ) {
        return all.filter((w) => w.step === state.activeStep)
      }
      return all
    },
    allowedControls: (state) => state.manifest?.controls ?? [],
    hasControl: (state) => (controlId) => (state.manifest?.controls ?? []).includes(controlId),
  },

  actions: {
    showToast(message, type = 'success') {
      this.toast = { message, type, id: Date.now() }
      setTimeout(() => {
        if (this.toast && Date.now() - this.toast.id >= 3800) {
          this.toast = null
        }
      
      }, 4000)
    },

    toggleColorMode() {
      this.colorMode = this.colorMode === 'light' ? 'dark' : 'light'
      localStorage.setItem('wm_color_mode', this.colorMode)
    },

    async init() {
      this.error = null
      await Promise.all([this.fetchScenarios(), this.loadDefault(), this.fetchOpsData()])
    },

    async fetchScenarios() {
      try {
        const { data } = await apiClient.get('/morph/scenarios')
        this.scenarios = data
      } catch (err) {
        this.error = `Failed to load demo scenarios: ${err.message}`
      }
    },

    async fetchOpsData(gateway = null) {
      this.isLoadingOps = true
      try {
        const params = gateway && gateway !== 'all' ? { gateway } : {}
        const { data } = await apiClient.get('/ops/dashboard', { params })
        this.opsData = data
      } catch (err) {
        this.error = `Failed to load operational data: ${err.message}`
      } finally {
        this.isLoadingOps = false
      }
    },

    async loadDefault() {
      this.isMorphing = true
      this.error = null
      try {
        const { data } = await apiClient.get('/morph/default', { params: this.context })
        this.manifest = data
        this.activeStep = data.navigation.active_step
        this.prompt = ''
        await this.fetchOpsData(null)
      } catch (err) {
        this.error = `Failed to load default dashboard: ${err.message}`
      } finally {
        this.isMorphing = false
      }
    },

    async submitMorph(customPrompt = null) {
        const targetPrompt = (customPrompt ?? this.prompt).trim()
        if (!targetPrompt) {
            await this.loadDefault()
            return
        }
        this.prompt = targetPrompt
        this.isMorphing = true
        this.error = null
        try {
            const { data } = await apiClient.post('/morph', {
            prompt: targetPrompt,
            context: this.context,
            })
            this.manifest = data
            // Keep manual ContextBar toggles intact; effective overrides show in MorphExplainer
            this.activeStep = data.navigation.active_step
            await this.fetchOpsData(data.extracted_filters?.gateway || null)
        } catch (err) {
            this.error = `Morph failed: ${err.response?.data?.detail || err.message}`
        } finally {
            this.isMorphing = false
        }

    },

    async runScenario(scenario) {
      this.prompt = scenario.prompt
      this.context = { ...scenario.context }
      await this.submitMorph(scenario.prompt)
    },

    async updateContext(patch) {
      this.context = { ...this.context, ...patch }
      if (this.isMorphed && this.prompt.trim()) {
        await this.submitMorph(this.prompt)
      } else {
        await this.loadDefault()
      }
    },

    setActiveStep(step) {
      this.activeStep = step
      this.stepClickSeq += 1
    },

    async executeAction(actionEndpoint, payload) {
      this.actionBusy = true
      try {
        const { data } = await apiClient.post(`/ops/actions/${actionEndpoint}`, payload)
        if (actionEndpoint === 'export' && data.payload) {
          this.lastExport = data.payload
        }
        this.showToast(data.message, data.status === 'ok' ? 'success' : 'error')
        const activeGateway = this.manifest?.extracted_filters?.gateway || null
        await this.fetchOpsData(activeGateway)
        return data
      } catch (err) {
        this.showToast(`Action failed: ${err.message}`, 'error')
      } finally {
        this.actionBusy = false
      }
    },

    async resetDemoData() {
      this.actionBusy = true
      try {
        await apiClient.post('/ops/reset-seed')
        const activeGateway = this.manifest?.extracted_filters?.gateway || null
        await this.fetchOpsData(activeGateway)
        this.showToast('Reset synthetic payment database to active UPI incident state.', 'info')
      } catch (err) {
        this.showToast(`Reset failed: ${err.message}`, 'error')
      } finally {
        this.actionBusy = false
      }
    },
    async sendWidgetFeedback(widgetId, action) {
      if (!this.manifest || !this.isMorphed) return
      try {
        await apiClient.post('/feedback', {
          intent: this.manifest.intent,
          widget_id: widgetId,
          action,
        })
        const verb = action === 'pin' ? 'Pinned to P1' : 'Hidden from'
        this.showToast(`${verb} "${this.manifest.intent}" workspace. Re-morphing...`, 'info')
        await this.submitMorph(this.prompt)
      } catch (err) {
        this.showToast(`Feedback failed: ${err.message}`, 'error')
      }
    },

    async rateLayout(action) {
      if (!this.manifest || !this.isMorphed) return
      try {
        await apiClient.post('/feedback', {
          intent: this.manifest.intent,
          action,
          note: `Rated layout ${action} for prompt: ${this.prompt}`,
        })
        this.showToast(
          action === 'upvote'
            ? 'Thanks! Saved positive layout feedback to adaptation history.'
            : 'Feedback recorded — pin or hide any widget below to reshape this layout.',
          'success'
        )
      } catch (err) {
        this.showToast(`Rating failed: ${err.message}`, 'error')
      }
    },

    async resetIntentPreferences() {
      if (!this.manifest || !this.isMorphed) return
      try {
        await apiClient.delete(`/feedback/${this.manifest.intent}`)
        this.showToast(`Cleared learned pin/hide overrides for ${this.manifest.intent}.`, 'info')
        await this.submitMorph(this.prompt)
      } catch (err) {
        this.showToast(`Failed to clear preferences: ${err.message}`, 'error')
      }
    },
  },
})