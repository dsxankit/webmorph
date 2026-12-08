import axios from 'axios'

const rawBase = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')

export const API_BASE = rawBase ? `${rawBase}/api` : '/api'

export const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 60000, // Handles Render free-tier cold starts (30-50s) without timing out
  headers: { 'Content-Type': 'application/json' },
})