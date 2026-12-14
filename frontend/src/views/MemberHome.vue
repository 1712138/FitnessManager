<template>
  <main class="member-home">
    <header class="member-header">
      <div class="header-top"><span class="brand">KINETIC <em>CLUB</em></span><div class="header-actions"><a href="#training-plans">Training plans</a><button type="button" @click="finishSession">Finish session</button></div></div>
      <div class="greeting"><div class="welcome-copy"><h1>Welcome, {{ member?.name || 'athlete' }}.</h1><blockquote>“{{ member?.daily_quote || 'Every workout is a step toward a stronger you.' }}”</blockquote></div><div class="progress"><div><strong>{{ member?.workout_days ?? 1 }}</strong><span>workout days</span></div><div><strong>{{ member?.current_streak ?? 1 }}</strong><span>day streak</span></div></div></div>
    </header>

    <div class="content">
      <FloorPlan :counts="zoneCounts" />
      <p v-if="zoneError" class="error" role="alert">{{ zoneError }}</p>
      <section class="training" id="training-plans"><div class="section-head"><h2>Training plans</h2></div><div class="plan-tabs" role="group" aria-label="Select training plan"><button v-for="plan in plans" :key="plan.days" type="button" :class="{ active: selectedDays === plan.days }" @click="selectedDays = plan.days">{{ plan.days }} day{{ plan.days > 1 ? 's' : '' }}</button></div><div class="plan-panel" :aria-label="selectedPlan.audience"><div class="plan-intro"><span class="level">{{ selectedPlan.level }}</span><h3>{{ selectedPlan.title }}</h3></div><ol class="day-gallery"><li v-for="(day,index) in selectedPlan.schedule" :key="index" class="day-card"><img :src="planImage(selectedDays, index)" :alt="`${day} training equipment`" loading="lazy" /><div><span>DAY {{ index + 1 }}</span><strong>{{ day }}</strong></div></li></ol></div></section>
    </div>
  </main>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import FloorPlan from './FloorPlan.vue'
import { getMemberSession, clearMemberSession } from '../memberSession'

const router = useRouter()
const member = ref(readCheckin())
const zoneCounts = ref([])
const zoneError = ref('')
const selectedDays = ref(3)
let timer
const planImages = {
  1: ['dumbbells'],
  2: ['dumbbells', 'rowing-erg'],
  3: ['squat-rack', 'rowing-erg', 'dumbbells'],
  4: ['chest-press', 'leg-press', 'seated-row', 'barbell'],
  5: ['chest-press', 'lat-pulldown', 'leg-press', 'rowing-erg', 'dumbbells'],
  6: ['chest-press', 'lat-pulldown', 'squat-rack', 'shoulder-press', 'seated-row', 'leg-curl'],
}
function planImage(days, index) { return `/equipment/${planImages[days][index]}.png` }
const plans = [
  { days: 1, title: 'Full-body foundation', level: 'Beginner', audience: 'For first-time members and anyone returning after a break.', schedule: ['Full body'] },
  { days: 2, title: 'Full-body pair', level: 'Beginner', audience: 'For building a steady weekly habit.', schedule: ['Full body A', 'Full body B'] },
  { days: 3, title: 'Balanced routine', level: 'Beginner friendly', audience: 'For members ready to train three days a week.', schedule: ['Full body A', 'Cardio + core', 'Full body B'] },
  { days: 4, title: 'Upper / lower split', level: 'Intermediate', audience: 'For lifters confident with basic technique and recovery.', schedule: ['Upper A', 'Lower A', 'Upper B', 'Lower B'] },
  { days: 5, title: 'Strength + conditioning', level: 'Intermediate', audience: 'For regular members comfortable with five sessions.', schedule: ['Push', 'Pull', 'Legs', 'Cardio + core', 'Full body'] },
  { days: 6, title: 'Push / pull / legs', level: 'Advanced', audience: 'For experienced lifters who can manage workload and recovery.', schedule: ['Push A', 'Pull A', 'Legs A', 'Push B', 'Pull B', 'Legs B'] },
]
const selectedPlan = computed(() => plans.find(plan => plan.days === selectedDays.value))
function readCheckin() { return getMemberSession() }
function finishSession() { clearMemberSession(); router.push('/checkin') }
async function refreshZones() {
  try { zoneCounts.value = (await api.get('/zones')).data; zoneError.value = '' }
  catch { zoneError.value = 'Area counts are temporarily unavailable.' }
}
onMounted(() => { refreshZones(); timer = window.setInterval(() => { if (document.visibilityState === 'visible') refreshZones() }, 15000) })
onUnmounted(() => window.clearInterval(timer))
</script>

<style scoped>
.member-home{background:#f5f7f6;min-height:100vh;color:#1d353a;padding-bottom:55px}.member-header{background:#1f363b;color:#fff;padding:22px max(4vw,25px) 35px}.header-top,.greeting,.header-actions,.progress,.section-head,.explore{display:flex;justify-content:space-between;align-items:center;gap:20px}.brand{letter-spacing:.18em;font-size:14px;font-weight:900}.brand em{color:#a4d0c7;font-style:normal;font-weight:400}.header-actions a,.header-actions button{color:#d5e5e1;background:transparent;border:0;font-size:12px;text-decoration:none;cursor:pointer}.header-actions button{border:1px solid #819b9c;border-radius:7px;padding:8px 12px}.greeting{align-items:end;max-width:1300px;margin:34px auto 0}.eyebrow{letter-spacing:.18em;font-size:10px;font-weight:800;color:#91c8be}.greeting h1{font-size:clamp(25px,3.5vw,42px);letter-spacing:-.035em;margin:9px 0}.greeting p{color:#c1d6d5;font-size:14px}.progress{justify-content:flex-end;gap:20px}.progress div{min-width:100px;padding-left:17px;border-left:1px solid #719094}.progress strong,.progress span{display:block}.progress strong{font-size:25px}.progress span{font-size:11px;color:#b7cdca}.content{max-width:1370px;margin:0 auto;padding:25px max(2vw,15px)}.explore{justify-content:flex-start;flex-wrap:wrap;background:#fff;border:1px solid #e3eae7;border-radius:13px;padding:14px 17px;margin-top:15px}.explore>span{color:#6f8986;font-size:10px;letter-spacing:.13em;font-weight:900;margin-right:auto}.explore a{color:#356c71;text-decoration:none;font-size:12px;font-weight:700;padding:7px 10px;background:#edf4f1;border-radius:7px}.explore b{font-weight:500;margin-left:5px}.training{margin-top:45px;scroll-margin-top:20px}.section-head h2{font-size:28px;letter-spacing:-.03em;margin:7px 0}.eyebrow.light{color:#448e91}.section-aside{font-size:12px;color:#78908e}.plan-tabs{display:flex;flex-wrap:wrap;gap:8px;margin:15px 0}.plan-tabs button{border:1px solid #d6e2dd;background:white;color:#48625c;border-radius:8px;padding:9px 15px;font-weight:700;cursor:pointer}.plan-tabs button.active{background:#285c5a;color:white;border-color:#285c5a}.plan-panel{display:grid;grid-template-columns:minmax(220px,.45fr) 1fr;gap:25px;background:white;border:1px solid #e1e9e5;border-radius:14px;padding:22px}.level{display:inline-block;background:#e3f3ea;color:#287656;border-radius:14px;padding:5px 9px;font-size:10px;font-weight:800}.plan-panel h3{margin:10px 0;font-size:20px}.plan-panel p{color:#6f8179;font-size:13px}.plan-panel ol{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.plan-panel li{background:#f1f6f3;border-radius:8px;padding:10px;font-size:12px;font-weight:700}.plan-panel li span{display:block;color:#4c8c73;font-size:10px;margin-bottom:4px}.safety{color:#7c8e87;font-size:12px;margin-top:10px}.error{font-size:12px;color:#af4d40;margin:10px 0}@media(max-width:700px){.greeting{align-items:start;flex-direction:column}.progress{justify-content:flex-start}.plan-panel{grid-template-columns:1fr}.section-aside{display:none}}@media(max-width:480px){.plan-panel ol{grid-template-columns:1fr}.header-actions a{display:none}}
.explore-section{margin-top:32px}.explore-gallery{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-top:17px}.explore-card{height:235px;position:relative;display:block;overflow:hidden;border-radius:15px;background:#dce8e3;box-shadow:0 8px 24px #163b3215;color:#fff;text-decoration:none;transition:transform .22s ease,box-shadow .22s ease}.explore-card:hover,.explore-card:focus-visible{transform:translateY(-5px);box-shadow:0 15px 30px #163b3230}.explore-card:focus-visible{outline:3px solid #3b9489;outline-offset:3px}.explore-card img{width:100%;height:100%;object-fit:cover;transition:transform .3s ease}.explore-card:hover img,.explore-card:focus-visible img{transform:scale(1.045)}.explore-shade{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:end;align-items:start;gap:5px;padding:20px;background:linear-gradient(180deg,#17303008 30%,#102b30d9 100%)}.explore-shade small{color:#bde5db;letter-spacing:.15em;font-size:10px;font-weight:800}.explore-shade strong{font-size:clamp(21px,2.2vw,29px);letter-spacing:-.025em}.explore-arrow{position:absolute;right:19px;bottom:19px;font-size:20px}.training{margin-top:55px}.plan-panel{grid-template-columns:minmax(185px,.27fr) 1fr;align-items:start}.plan-intro{padding:6px}.plan-panel .day-gallery{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.plan-panel .day-card{position:relative;min-height:175px;background:#dfe9e5;border-radius:11px;overflow:hidden;padding:0;color:#fff}.day-card img{display:block;width:100%;height:100%;min-height:175px;max-height:210px;object-fit:cover}.day-card div{position:absolute;inset:0;padding:14px;display:flex;flex-direction:column;justify-content:end;background:linear-gradient(180deg,transparent 25%,#10292edb 100%)}.plan-panel .day-card span{color:#bde7d9;font-size:10px;letter-spacing:.13em;margin-bottom:5px}.plan-panel .day-card strong{font-size:12px;line-height:1.35}.plan-tabs button:focus-visible{outline:3px solid #3b9489;outline-offset:2px}@media(max-width:1000px){.explore-gallery{grid-template-columns:repeat(2,minmax(0,1fr))}.plan-panel .day-gallery{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:700px){.plan-panel{grid-template-columns:1fr}.explore-card{height:190px}}@media(max-width:480px){.explore-gallery{gap:9px}.explore-card{height:155px}.explore-shade{padding:12px}.explore-shade small{font-size:8px}.explore-shade strong{font-size:18px}.explore-arrow{right:10px;bottom:10px}.plan-panel .day-gallery{grid-template-columns:1fr}.plan-panel .day-card,.day-card img{min-height:170px}}
.member-header{padding-bottom:42px}.greeting{margin-top:28px;align-items:center}.welcome-copy{max-width:830px}.greeting h1{font-size:clamp(20px,2vw,27px);font-weight:650;color:#d8ebe6;margin:0 0 17px}.greeting blockquote{font-size:clamp(27px,3.25vw,46px);font-weight:750;line-height:1.24;letter-spacing:-.035em;color:#fff;margin:0;padding:4px 0 4px 20px;border-left:4px solid #a9ddcb;text-wrap:balance}.progress{align-self:flex-end}.section-head h2{margin:0}.explore-section{margin-top:28px}.training{margin-top:42px}.plan-panel{padding:18px}.plan-panel .day-card{min-height:160px}.day-card img{min-height:160px}@media(max-width:700px){.greeting blockquote{font-size:clamp(25px,6vw,34px)}.progress{align-self:flex-start}}
</style>
