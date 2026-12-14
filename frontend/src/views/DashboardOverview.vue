<template>
  <div class="overview">
    <header class="hero">
      <div>
        <span class="eyebrow">FITNESS MANAGER · OVERVIEW</span>
        <h1>Gym operations overview</h1>
        <p>Members, face enrollment, and check-ins at a glance</p>
      </div>
      <button @click="loadStats" :disabled="loading">{{ loading ? 'Updating…' : 'Refresh data' }}</button>
    </header>

    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <template v-if="stats">
      <section class="cards" aria-label="Key metrics">
        <article v-for="card in cards" :key="card.label" class="card">
          <span class="card-icon" :style="{ background: card.tint, color: card.color }">{{ card.icon }}</span>
          <div class="card-copy">
            <p>{{ card.label }}</p>
            <strong>{{ card.value }}</strong>
            <small>{{ card.note }}</small>
          </div>
        </article>
      </section>

      <section class="panel">
        <div class="panel-heading">
          <div>
            <span class="eyebrow">CHECK-IN ACTIVITY</span>
            <h2>Check-in trend over the last 7 days</h2>
          </div>
          <span class="total">{{ weeklyTotal }} total check-ins</span>
        </div>
        <div class="chart" role="img" :aria-label="`${weeklyTotal} check-ins over the last 7 days`">
          <div v-for="day in stats.trend" :key="day.date" class="bar-column">
            <span class="bar-value">{{ day.count }}</span>
            <div class="bar-track">
              <div class="bar" :style="{ height: `${Math.max(8, day.count / maxCount * 100)}%` }"></div>
            </div>
            <span class="bar-label">{{ day.date.slice(5) }}</span>
          </div>
        </div>
      </section>

      <section class="note">
        <strong>Demo tip</strong>
        <p>Add a member with a face photo, complete a face check-in, then refresh this page to show the updated activity.</p>
      </section>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import api from '../api'

const stats = ref(null)
const loading = ref(false)
const error = ref('')
const maxCount = computed(() => Math.max(1, ...((stats.value?.trend || []).map(day => day.count))))
const weeklyTotal = computed(() => (stats.value?.trend || []).reduce((sum, day) => sum + day.count, 0))
const cards = computed(() => stats.value ? [
  { label: 'Total members', value: stats.value.total_members, note: 'Registered members', icon: '👥', tint: '#e7f1ff', color: '#2563eb' },
  { label: 'Faces enrolled', value: stats.value.face_enrolled, note: 'Ready for face check-in', icon: '◎', tint: '#e5f8f4', color: '#059669' },
  { label: 'Check-ins today', value: stats.value.today_checkins, note: 'Based on local date', icon: '✓', tint: '#fff0e6', color: '#ea580c' },
  { label: 'Expiring in 30 days', value: stats.value.expiring_soon, note: `${stats.value.active_members} active members`, icon: '◷', tint: '#f2ecff', color: '#7c3aed' }
] : [])

onMounted(loadStats)
async function loadStats() {
  loading.value = true
  error.value = ''
  try {
    stats.value = (await api.get('/admin/stats')).data
  } catch (err) {
    error.value = err.response?.data?.detail || 'Unable to load the overview. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.overview { max-width: 1180px; margin: 0 auto; }
.hero { display: flex; justify-content: space-between; align-items: end; gap: 24px; padding: 28px 32px; border-radius: 18px; color: white; background: linear-gradient(120deg, #1c3555, #3174ad); box-shadow: 0 12px 32px #1d456324; }
.eyebrow { font-size: 11px; letter-spacing: .17em; font-weight: 700; opacity: .78; }
h1 { font-size: clamp(24px, 3vw, 34px); margin: 10px 0 6px; }
.hero p { color: #d8e8f6; }
button { border: 0; background: white; color: #225381; padding: 10px 16px; border-radius: 8px; font-weight: 700; cursor: pointer; }
button:disabled { opacity: .65; cursor: wait; }
.cards { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; margin: 22px 0; }
.card, .panel, .note { background: white; border: 1px solid #e5eaf0; border-radius: 14px; box-shadow: 0 5px 18px #1e344a0b; }
.card { padding: 22px; display: flex; align-items: start; gap: 14px; }
.card-icon { width: 44px; height: 44px; flex: 0 0 44px; border-radius: 12px; display: grid; place-items: center; font-size: 24px; font-weight: 700; }
.card-copy p { color: #667587; font-size: 13px; margin: 0 0 8px; }
.card-copy strong { display: block; color: #182c40; font-size: 30px; line-height: 1.1; }
.card-copy small { display: block; margin-top: 7px; color: #8a96a4; }
.panel { padding: 26px 30px; }
.panel-heading { display: flex; justify-content: space-between; align-items: end; gap: 16px; }
.panel-heading .eyebrow { color: #3d7aa8; }
h2 { margin: 7px 0 0; font-size: 21px; color: #18334d; }
.total { color: #687b8e; font-size: 13px; }
.chart { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 16px; height: 240px; padding-top: 25px; }
.bar-column { display: flex; flex-direction: column; align-items: center; min-width: 0; }
.bar-value { color: #3a5a75; font-size: 12px; height: 22px; }
.bar-track { width: min(100%, 72px); height: 156px; background: #f2f6fa; border-radius: 8px; display: flex; align-items: end; overflow: hidden; }
.bar { width: 100%; border-radius: 8px 8px 0 0; background: linear-gradient(180deg, #5baded, #2e76b6); }
.bar-label { margin-top: 10px; color: #7b8996; font-size: 12px; }
.note { margin-top: 18px; padding: 18px 24px; border-left: 4px solid #4a99d8; }
.note strong { color: #255d88; }
.note p { color: #657588; margin: 6px 0 0; font-size: 13px; }
.error { margin-top: 20px; padding: 12px; background: #fff1f1; color: #bd3030; border-radius: 8px; }
@media (max-width: 1000px) { .cards { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 600px) { .hero { align-items: start; flex-direction: column; padding: 24px; } .cards { grid-template-columns: 1fr; } .panel { padding: 20px; } .chart { gap: 7px; } }
</style>
