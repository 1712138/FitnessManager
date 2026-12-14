<template>
  <main class="equipment-page">
    <nav v-if="!manage" class="member-nav"><router-link to="/member">← Back to my training space</router-link><a href="/member#training-plans">Training plans</a></nav>
    <div v-if="!manage && checkedInMember" class="welcome-banner">
      <div><strong>Check-in complete. Welcome, {{ checkedInMember.name }}!</strong><span>Choose an available station and open its guide before you begin.</span></div>
      <router-link to="/checkin" @click="clearCheckin">Finish session</router-link>
    </div>
    <header class="equipment-hero">
      <div class="hero-shade">
        <span class="eyebrow">GYM FLOOR · EQUIPMENT GUIDE</span>
        <h1>{{ manage ? 'Equipment availability' : zoneInfo.title }}</h1>
        <p>{{ manage ? 'Set the inventory and update occupied units as members start or finish.' : zoneInfo.description }}</p>
        <div class="hero-stats" v-if="items.length && !zoneInfo.roomOnly">
          <span><strong>{{ zoneItems.length }}</strong> equipment types</span>
          <span><strong>{{ availableCount }}</strong> free units</span>
          <span><strong>{{ occupiedCount }}</strong> in use</span>
        </div>
      </div>
    </header>

    <div v-if="!zoneInfo.roomOnly" class="notice" role="note">
      <span class="notice-dot"></span>
      <span>Demo occupancy: 20 units per equipment type, 10 in use. Staff can update these figures; occupancy is not detected automatically.</span>
      <button type="button" @click="loadEquipment" :disabled="loading">{{ loading ? 'Refreshing…' : 'Refresh' }}</button>
    </div>

    <section v-if="!manage && zoneInfo.room" class="zone-room">
      <img :src="zoneInfo.room" :alt="zoneInfo.title" />
      <div><span class="eyebrow dark">ABOUT THIS SPACE</span><h2>{{ zoneInfo.title }}</h2><p>{{ zoneInfo.roomDescription }}</p></div>
    </section>

    <div v-if="!zoneInfo.roomOnly" class="toolbar">
      <div>
        <span class="eyebrow dark">EXPLORE THE FLOOR</span>
        <h2>Equipment in this zone</h2>
      </div>
      <div class="filters">
        <label class="search-wrap">
          <span class="sr-only">Search equipment</span>
          <input v-model="query" type="search" placeholder="Search equipment or muscle group" />
        </label>
        <select v-model="category" aria-label="Filter by category">
          <option value="All">All categories</option>
          <option v-for="item in categories" :key="item" :value="item">{{ item }}</option>
        </select>
        <select v-model="availability" aria-label="Filter by availability">
          <option value="All">Any availability</option>
          <option value="Available">Available now</option>
          <option value="Busy">All in use</option>
          <option value="Unconfigured">Awaiting setup</option>
        </select>
      </div>
    </div>

    <div v-if="zoneInfo.roomOnly" class="assessment-actions">
      <router-link to="/equipment?zone=cardio">Explore cardio →</router-link>
      <router-link to="/equipment?zone=strength">Explore strength →</router-link>
      <router-link to="/equipment?zone=recovery">Explore recovery →</router-link>
    </div>

    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <p v-if="!loading && !zoneInfo.roomOnly && filtered.length === 0" class="empty">No equipment matches these filters.</p>
    <div v-if="!zoneInfo.roomOnly" class="equipment-grid">
      <article v-for="item in filtered" :key="item.slug" class="equipment-card">
        <button type="button" class="card-open" @click="selectedSlug = item.slug" :aria-label="`View ${item.name} instructions`">
          <div class="image-wrap">
            <img :src="item.image" :alt="item.name" loading="lazy" />
            <span class="category-pill">{{ item.category }}</span>
          </div>
          <div class="card-body">
            <div class="card-top">
              <h3>{{ item.name }}</h3>
              <span :class="['status-pill', statusClass(item)]">{{ statusLabel(item) }}</span>
            </div>
            <p class="muscles">{{ item.muscles }}</p>
            <div class="card-bottom">
              <span>{{ countLabel(item) }}</span>
              <span class="view-link">View guide →</span>
            </div>
          </div>
        </button>
      </article>
    </div>

    <div v-if="selected" class="modal-backdrop" @click.self="selectedSlug = null">
      <section class="detail" role="dialog" aria-modal="true" :aria-label="`${selected.name} guide`">
        <button class="close" type="button" @click="selectedSlug = null" aria-label="Close guide">×</button>
        <div class="detail-image"><img :src="selected.image" :alt="selected.name" /></div>
        <div class="detail-content">
          <span class="eyebrow dark">{{ selected.category.toUpperCase() }} · EQUIPMENT GUIDE</span>
          <h2>{{ selected.name }}</h2>
          <p class="muscles">Primary focus: {{ selected.muscles }}</p>
          <div :class="['availability-panel', statusClass(selected)]">
            <strong>{{ statusLabel(selected) }}</strong>
            <span>{{ countLabel(selected) }}</span>
            <small>{{ selected.updated_at ? `Staff updated ${formatTime(selected.updated_at)}` : 'No staff update yet' }}</small>
          </div>
          <h3>How to use it</h3>
          <ol class="steps"><li v-for="step in selected.steps" :key="step">{{ step }}</li></ol>
          <figure class="tutorial"><img :src="selected.tutorial_image" :alt="`Illustrated instructions for ${selected.name}`" loading="lazy" /><figcaption>Illustrated movement guide</figcaption></figure>
          <div class="safety"><strong>Safety note</strong><p>{{ selected.safety }}</p></div>
          <p class="general-safety">Ask a staff member before using unfamiliar equipment. Stop and seek advice if an exercise causes pain or you feel unwell.</p>
          <div v-if="manage" class="manage-box">
            <h3>Staff availability update</h3>
            <p>Enter the number of units at this gym and the number currently in use.</p>
            <div class="manage-fields">
              <label>Total units <input v-model.number="draftTotal" type="number" min="0" step="1" /></label>
              <label>In use <input v-model.number="draftInUse" type="number" min="0" step="1" /></label>
              <button type="button" @click="saveAvailability" :disabled="saving">{{ saving ? 'Saving…' : 'Save status' }}</button>
            </div>
            <p v-if="saveMessage" role="status">{{ saveMessage }}</p>
          </div>
        </div>
      </section>
    </div>
  </main>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api'
import { getMemberSession, clearMemberSession } from '../memberSession'

const props = defineProps({ manage: { type: Boolean, default: false } })
const route = useRoute()
const checkedInMember = ref(readCheckin())
const items = ref([])
const loading = ref(false)
const error = ref('')
const query = ref('')
const category = ref('All')
const availability = ref('All')
const selectedSlug = ref(null)
const draftTotal = ref(0)
const draftInUse = ref(0)
const saving = ref(false)
const saveMessage = ref('')
let refreshTimer

function readCheckin() { return getMemberSession() }
function clearCheckin() { clearMemberSession() }

const categories = computed(() => [...new Set(items.value.map(item => item.category))])
const selected = computed(() => items.value.find(item => item.slug === selectedSlug.value))
const zoneInfo = computed(() => {
  if (props.manage) return { title: 'All equipment', description: '', categories: null }
  return {
    cardio: { title: 'Cardio Zone', description: 'Build endurance and find an open cardio station.', categories: ['Cardio'] },
    strength: { title: 'Strength Machines', description: 'Explore resistance machines.', categories: ['Strength'] },
    'free-weights': { title: 'Free Weights', description: 'Explore bars, benches and dumbbells.', categories: ['Free weights'] },
    functional: { title: 'Functional Training', description: 'Explore functional training tools.', categories: ['Functional'] },
    studio: { title: 'Group Studio', description: 'A space for instructor-led sessions.', categories: [], room: '/gym-interior.png', roomDescription: 'Ask staff about the current class schedule.', roomOnly: true },
    recovery: { title: 'Recovery Zone', description: 'Move, stretch and reset after training.', categories: [], room: '/zones/recovery.png', roomDescription: 'A dedicated space for recovery and stretching.', roomOnly: true },
    assessment: { title: 'Body Assessment', description: 'Track your progress.', categories: [], room: '/zones/assessment.png', roomDescription: 'Ask staff about a body composition or fitness assessment.', roomOnly: true },
    showers: { title: 'Showers', description: 'Refresh after your workout.', categories: [], room: '/zones/shower.png', roomDescription: 'Shower and freshen up after training.', roomOnly: true },
    changing: { title: 'Changing Room', description: 'Get ready for your session.', categories: [], room: '/zones/shower.png', roomDescription: 'The changing and vanity area.', roomOnly: true },
    cafe: { title: 'Island Café', description: 'Take a break.', categories: [], room: '/zones/cafe.png', roomDescription: 'A space to relax before or after your workout.', roomOnly: true },
    nutrition: { title: 'Light Food Bar', description: 'Refuel after training.', categories: [], room: '/zones/nutrition.png', roomDescription: 'Explore food options after your session.', roomOnly: true },
    reception: { title: 'Reception + Lounge', description: 'Welcome to the gym.', categories: [], room: '/gym-interior.png', roomDescription: 'Find help or meet other members at the front desk.', roomOnly: true },
  }[route.query.zone] || { title: 'Equipment Guide', description: 'Explore equipment, see staff-updated availability and learn how to use each station.', categories: null }
})
const zoneItems = computed(() => items.value.filter(item => !zoneInfo.value.categories || zoneInfo.value.categories.includes(item.category)))
const availableCount = computed(() => zoneItems.value.reduce((sum, item) => sum + (item.available_units || 0), 0))
const occupiedCount = computed(() => zoneItems.value.reduce((sum, item) => sum + (item.in_use_units || 0), 0))
const filtered = computed(() => zoneItems.value.filter(item => {
  const matchQuery = `${item.name} ${item.muscles}`.toLowerCase().includes(query.value.trim().toLowerCase())
  const matchCategory = category.value === 'All' || item.category === category.value
  const state = item.total_units === null ? 'Unconfigured' : item.available_units > 0 ? 'Available' : 'Busy'
  return matchQuery && matchCategory && (availability.value === 'All' || availability.value === state)
}))

watch(selectedSlug, () => {
  draftTotal.value = selected.value?.total_units ?? 0
  draftInUse.value = selected.value?.in_use_units ?? 0
  saveMessage.value = ''
})
watch(selectedSlug, value => { document.body.style.overflow = value ? 'hidden' : '' })
onMounted(() => {
  loadEquipment()
  refreshTimer = window.setInterval(() => {
    if (document.visibilityState === 'visible') loadEquipment(true)
  }, 30000)
})
onUnmounted(() => {
  window.clearInterval(refreshTimer)
  document.body.style.overflow = ''
})

function statusClass(item) {
  if (item.total_units === null) return 'unconfigured'
  return item.available_units > 0 ? 'available' : 'busy'
}
function statusLabel(item) {
  if (item.total_units === null) return 'Awaiting setup'
  return item.available_units > 0 ? 'Available' : item.total_units === 0 ? 'Not in service' : 'All in use'
}
function countLabel(item) {
  return item.total_units === null ? 'Inventory not configured' : `${item.available_units} of ${item.total_units} free`
}
function formatTime(value) {
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString()
}
async function loadEquipment(silent = false) {
  if (!silent) loading.value = true
  try {
    items.value = (await api.get('/equipment')).data
    error.value = ''
  } catch (err) {
    if (!silent) error.value = err.response?.data?.detail || 'Unable to load the equipment guide.'
  } finally {
    loading.value = false
  }
}
async function saveAvailability() {
  if (!selected.value) return
  if (!Number.isInteger(draftTotal.value) || !Number.isInteger(draftInUse.value) || draftTotal.value < 0 || draftInUse.value < 0 || draftInUse.value > draftTotal.value) {
    saveMessage.value = 'Enter whole numbers; in-use units cannot exceed total units.'
    return
  }
  saving.value = true
  saveMessage.value = ''
  try {
    await api.put(`/equipment/${selected.value.slug}/availability`, {
      total_units: draftTotal.value, in_use_units: draftInUse.value
    })
    await loadEquipment(true)
    saveMessage.value = 'Availability saved. Members will see the updated count.'
  } catch (err) {
    saveMessage.value = err.response?.data?.detail || 'Could not save availability.'
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.equipment-page { min-height: 100vh; background: #f6f8f8; padding-bottom: 80px; color: #18322f; }
.member-nav { display: flex; justify-content: space-between; gap: 16px; padding: 14px max(5vw,24px); background: white; }
.member-nav a { color: #176b51; font-weight: 700; text-decoration: none; font-size: 13px; }
.zone-room { max-width: 1240px; margin: 24px auto 0; background: white; border: 1px solid #dfeae4; border-radius: 14px; display: grid; grid-template-columns: minmax(250px,.8fr) 1fr; overflow: hidden; }
.zone-room img { width: 100%; height: 250px; object-fit: cover; }
.zone-room div { padding: 28px; align-self: center; }
.zone-room h2 { margin: 8px 0 10px; }
.zone-room p { color: #627b6d; line-height: 1.5; margin: 8px 0; }
.assessment-actions { max-width: 1240px; margin: 25px auto; display: flex; flex-wrap: wrap; gap: 10px; padding: 0 20px; }
.assessment-actions a { display: inline-block; padding: 11px 14px; background: white; border: 1px solid #dbe8e0; border-radius: 8px; color: #176b51; text-decoration: none; font-weight: 700; }
.welcome-banner { display: flex; justify-content: space-between; align-items: center; gap: 18px; padding: 18px max(5vw, 24px); background: #e1f4e9; color: #15543e; }
.welcome-banner strong, .welcome-banner span { display: block; }
.welcome-banner span { margin-top: 4px; font-size: 13px; }
.welcome-banner a { color: #15543e; white-space: nowrap; font-weight: 700; }
.equipment-hero { min-height: 300px; background: center/cover url('/gym-interior.png'); color: white; }
.hero-shade { min-height: 300px; padding: 52px max(5vw, 24px); background: linear-gradient(90deg, rgba(9,37,35,.92), rgba(9,37,35,.58) 60%, rgba(9,37,35,.2)); display: flex; flex-direction: column; justify-content: center; }
.eyebrow { font-size: 11px; letter-spacing: .18em; font-weight: 800; color: #a7e2cb; }
.eyebrow.dark { color: #2d8070; }
.equipment-hero h1 { font-size: clamp(32px, 4.5vw, 56px); letter-spacing: -.035em; margin: 14px 0 12px; }
.equipment-hero p { max-width: 660px; color: #e4eeeb; font-size: 16px; line-height: 1.55; }
.hero-stats { display: flex; flex-wrap: wrap; gap: 24px; margin-top: 28px; font-size: 13px; color: #d4e9e2; }
.hero-stats strong { color: white; font-size: 19px; margin-right: 5px; }
.notice, .toolbar, .equipment-grid, .error, .empty { max-width: 1240px; margin-left: auto; margin-right: auto; }
.notice { display: flex; align-items: center; gap: 10px; padding: 15px 20px; margin-top: 20px; background: #ecf5f1; border: 1px solid #d3e9df; border-radius: 12px; color: #416558; font-size: 13px; }
.notice-dot { width: 8px; height: 8px; background: #39a47d; border-radius: 50%; flex: 0 0 8px; }
.notice button { margin-left: auto; border: 0; background: none; color: #236f59; font-weight: 800; cursor: pointer; }
.toolbar { display: flex; justify-content: space-between; align-items: end; gap: 24px; padding: 44px 0 22px; }
.toolbar h2 { font-size: 29px; letter-spacing: -.025em; margin: 6px 0 0; }
.filters { display: flex; gap: 10px; flex-wrap: wrap; }
.filters input, .filters select { height: 42px; border: 1px solid #d9e1df; background: white; color: #203b36; border-radius: 9px; padding: 0 12px; font: inherit; }
.filters input { min-width: 250px; }
.equipment-grid { display: grid; grid-template-columns: repeat(3,minmax(0,1fr)); gap: 20px; }
.equipment-card { background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 6px 24px #14332c0d; border: 1px solid #e4ebe8; transition: transform .2s, box-shadow .2s; }
.equipment-card:hover { transform: translateY(-3px); box-shadow: 0 12px 32px #14332c1d; }
.card-open { text-align: left; background: none; border: 0; padding: 0; width: 100%; cursor: pointer; color: inherit; font: inherit; }
.image-wrap { height: 212px; position: relative; background: #e9eeeb; }
.image-wrap img, .detail-image img { width: 100%; height: 100%; object-fit: cover; }
.category-pill { position: absolute; top: 13px; left: 13px; padding: 7px 10px; border-radius: 7px; color: #23443a; background: #ffffffeb; font-size: 11px; font-weight: 800; }
.card-body { padding: 18px 20px; }
.card-top { display: flex; justify-content: space-between; align-items: start; gap: 8px; }
.card-top h3 { font-size: 18px; margin: 0; }
.status-pill { font-size: 11px; font-weight: 800; border-radius: 20px; padding: 6px 9px; white-space: nowrap; }
.status-pill.available, .availability-panel.available { background: #e6f6ec; color: #17784b; }
.status-pill.busy, .availability-panel.busy { background: #fff0e9; color: #ac5123; }
.status-pill.unconfigured, .availability-panel.unconfigured { background: #eef2f4; color: #64737a; }
.muscles { font-size: 13px; color: #71817d; margin: 10px 0 16px; }
.card-bottom { border-top: 1px solid #edf1ef; padding-top: 14px; display: flex; justify-content: space-between; gap: 8px; font-size: 12px; color: #74847d; }
.view-link { color: #187c61; font-weight: 800; }
.error { color: #a22d2d; padding: 12px 16px; background: #fff1f1; border-radius: 8px; }
.empty { padding: 50px 15px; color: #72847c; text-align: center; }
.modal-backdrop { position: fixed; inset: 0; z-index: 30; background: #09211ac2; padding: 4vh 20px; overflow: auto; display: grid; place-items: center; }
.detail { position: relative; display: grid; grid-template-columns: minmax(260px,.8fr) minmax(340px,1fr); width: min(950px,100%); max-height: 92vh; overflow: auto; border-radius: 18px; background: white; box-shadow: 0 25px 70px #0004; }
.close { position: absolute; right: 14px; top: 14px; z-index: 1; width: 34px; height: 34px; border: 0; border-radius: 50%; background: white; font-size: 27px; cursor: pointer; }
.detail-image { min-height: 560px; background: #e6ece8; }
.detail-content { padding: 35px; }
.detail-content h2 { font-size: 30px; margin: 9px 0 0; }
.detail-content h3 { font-size: 17px; margin: 25px 0 13px; }
.availability-panel { display: flex; flex-direction: column; gap: 5px; padding: 13px 16px; border-radius: 10px; font-size: 13px; }
.availability-panel strong { font-size: 15px; }
.availability-panel small { opacity: .75; }
.steps { padding-left: 22px; color: #4a6259; line-height: 1.55; }
.steps li { padding: 0 0 12px 4px; }
.steps li::marker { color: #208468; font-weight: 800; }
.tutorial { margin: 18px 0; background: #f5f8f5; border-radius: 10px; overflow: hidden; }
.tutorial img { display: block; width: 100%; height: auto; max-height: 620px; object-fit: contain; }
.tutorial figcaption { padding: 8px 12px; color: #688174; font-size: 12px; text-align: center; }
.safety { padding: 14px 16px; background: #f3f6f4; border-radius: 9px; color: #345148; font-size: 13px; line-height: 1.5; }
.safety p { margin: 5px 0 0; }
.general-safety { color: #78847f; font-size: 12px; line-height: 1.5; margin-top: 18px; }
.manage-box { margin-top: 25px; border-top: 1px solid #e5ebe7; }
.manage-box p { font-size: 13px; color: #667b70; }
.manage-fields { display: flex; flex-wrap: wrap; gap: 10px; align-items: end; }
.manage-fields label { font-size: 12px; color: #4e655b; }
.manage-fields input { display: block; width: 100px; height: 38px; margin-top: 5px; border: 1px solid #cbdad1; border-radius: 7px; padding: 5px 8px; }
.manage-fields button { height: 38px; border: 0; border-radius: 7px; padding: 0 15px; background: #177d5c; color: white; cursor: pointer; }
.sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0,0,0,0); white-space: nowrap; border: 0; }
@media (max-width: 1280px) { .notice, .toolbar, .equipment-grid, .error, .empty { margin-left: 22px; margin-right: 22px; } }
@media (max-width: 900px) { .equipment-grid { grid-template-columns: repeat(2,minmax(0,1fr)); } .toolbar { align-items: stretch; flex-direction: column; } .detail, .zone-room { grid-template-columns: 1fr; } .detail-image { height: 270px; min-height: 0; } }
@media (max-width: 600px) { .equipment-grid { grid-template-columns: 1fr; } .filters { flex-direction: column; } .filters input, .filters select { width: 100%; } .notice, .welcome-banner { flex-wrap: wrap; } .detail-content { padding: 25px; } }
</style>
