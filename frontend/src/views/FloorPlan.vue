<template>
  <section class="floor-card" aria-labelledby="floor-heading">
    <div class="floor-heading">
      <div><h2 id="floor-heading">GYM MAP</h2></div>
      <span class="map-caption"><i></i> Hover or select a zone</span>
    </div>
    <div class="plan-shell">
      <div class="floor-grid" aria-label="Interactive gym floor plan">
        <router-link v-for="area in areas" :key="area.slug" :to="{ path: '/equipment', query: { zone: area.slug } }" :class="['area',area.slug,`tone-${area.tone}`]" :aria-label="`${area.name}: ${occupancy(area).people === null ? 'count unavailable' : `${occupancy(area).people} people`}, ${state(area).label}${occupancy(area).source === 'demo' ? ', sample count' : ''}. Open area`">
          <div class="area-top"><span class="area-number">{{ area.number }}</span><span v-if="area.slug === 'cardio' || area.slug === 'strength'" class="area-lines" aria-hidden="true"></span></div>
          <span class="area-name">{{ area.name }}</span>
          <div class="hover-bubble" role="status">
            <div class="bubble-heading"><span :class="['status-dot',state(area).class]"></span><strong>{{ area.name }}</strong></div>
            <div class="bubble-main"><strong>{{ occupancy(area).people ?? '—' }}</strong><span>people now</span></div>
            <div class="bubble-foot"><span>{{ state(area).label }}</span><small>{{ occupancy(area).source === 'demo' ? 'Sample count' : occupancy(area).source === 'staff' ? 'Staff updated' : 'No data' }}</small></div>
          </div>
        </router-link>
        <div class="aisle aisle-one"><span>MAIN WALKWAY</span></div>
        <div class="aisle aisle-two"></div>
      </div>
      <div class="entrance"><span>↑</span> MAIN ENTRANCE</div>
    </div>
    <div class="floor-footer"><span>{{ allStaffUpdated ? 'Staff-updated counts' : 'Sample counts' }}</span><div class="legend"><span><i class="quiet"></i> Quiet</span><span><i class="moderate"></i> Moderate</span><span><i class="busy"></i> Busy</span></div></div>
  </section>
</template>

<script setup>
import { computed } from 'vue'
const props = defineProps({ counts: { type: Array, default: () => [] } })
const areas = [
  {slug:'cardio',name:'Cardio',number:'01',tone:'teal'},
  {slug:'strength',name:'Strength machines',number:'02',tone:'blue'},
  {slug:'free-weights',name:'Free weights',number:'03',tone:'lilac'},
  {slug:'studio',name:'Group studio',number:'04',tone:'peach'},
  {slug:'functional',name:'Functional',number:'05',tone:'sand'},
  {slug:'assessment',name:'Body scan',number:'06',tone:'sage'},
  {slug:'recovery',name:'Recovery',number:'07',tone:'mint'},
  {slug:'showers',name:'Showers',number:'08',tone:'sky'},
  {slug:'changing',name:'Changing',number:'09',tone:'slate'},
  {slug:'cafe',name:'Island café',number:'10',tone:'cream'},
  {slug:'nutrition',name:'Light food',number:'11',tone:'wheat'},
  {slug:'reception',name:'Reception + lounge',number:'12',tone:'stone'},
]
const allStaffUpdated = computed(() => props.counts.length > 0 && props.counts.every(item => item.source === 'staff'))
function occupancy(area) { return props.counts.find(item => item.slug === area.slug) || {people: null,capacity: 1,source:'none'} }
function state(area) {
  const data = occupancy(area)
  if (data.people === null) return {label:'Unavailable',class:'unknown'}
  const ratio = data.people / data.capacity
  if (ratio >= .7) return {label:'Busy',class:'busy'}
  if (ratio >= .35) return {label:'Moderate',class:'moderate'}
  return {label:'Quiet',class:'quiet'}
}
</script>

<style scoped>
.floor-card{background:#fff;border:1px solid #e4e8e7;border-radius:20px;padding:25px;box-shadow:0 14px 42px #1834380b}.floor-heading,.floor-footer{display:flex;align-items:center;justify-content:space-between;gap:16px}.overline{font-size:11px;font-weight:800;letter-spacing:.16em;color:#438e91}.floor-heading h2{font-size:clamp(24px,3vw,35px);letter-spacing:-.025em;color:#203b40;margin:5px 0 20px}.map-caption{color:#62787a;font-size:12px;font-weight:700;white-space:nowrap}.map-caption i{display:inline-block;width:8px;height:8px;background:#4eaaa4;border-radius:50%;margin-right:5px}.map-caption small{font-weight:400}.plan-shell{background:#f2f5f3;border:7px solid #293f41;border-radius:17px;padding:10px 10px 0;box-shadow:inset 0 0 0 2px #fff}.floor-grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));grid-template-rows:minmax(160px,1.3fr) 23px minmax(110px,1fr) 20px minmax(75px,.55fr);gap:9px;min-height:445px}.area{position:relative;border:1px solid var(--stroke);background:var(--fill);border-radius:12px;padding:12px;min-width:0;display:flex;flex-direction:column;justify-content:space-between;cursor:pointer;text-decoration:none;transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease;outline:none}.area:hover,.area:focus-visible{transform:translateY(-3px);box-shadow:0 12px 22px #1b333b1e;z-index:5;border-color:var(--accent)}.area:focus-visible{outline:2px solid #286e78;outline-offset:2px}.area-top{display:flex;justify-content:space-between}.area-number{background:var(--accent);color:#fff;font-size:11px;font-weight:800;padding:5px 7px;border-radius:6px}.area-name{font-size:clamp(11px,1.3vw,17px);font-weight:800;color:#294248;line-height:1.1}.area-lines{display:block;width:42%;height:44px;opacity:.35;border-top:3px solid var(--accent);border-bottom:3px solid var(--accent);background:linear-gradient(90deg,transparent 25%,var(--accent) 25% 29%,transparent 29% 58%,var(--accent) 58% 62%,transparent 62%)}.tone-teal{--fill:#e0efec;--stroke:#aacfc9;--accent:#65aaa4}.tone-blue{--fill:#e2edf1;--stroke:#acc9d6;--accent:#6e9eb2}.tone-lilac{--fill:#eee8f1;--stroke:#c9b8d1;--accent:#a387b1}.tone-peach{--fill:#f7ece6;--stroke:#e6c9b6;--accent:#ca987a}.tone-sand{--fill:#f8eee4;--stroke:#e4c8a9;--accent:#c89162}.tone-sage{--fill:#eaf1e8;--stroke:#c3d4bf;--accent:#88aa86}.tone-mint{--fill:#e3efe9;--stroke:#b4d2c2;--accent:#75a98c}.tone-sky{--fill:#e4eff1;--stroke:#bad3d8;--accent:#78abb5}.tone-slate{--fill:#e8eef0;--stroke:#bfcfd2;--accent:#87a6ae}.tone-cream{--fill:#f7efe0;--stroke:#e6d3ac;--accent:#caa56b}.tone-wheat{--fill:#f7eddc;--stroke:#e4d0a5;--accent:#c6a168}.tone-stone{--fill:#e8edeb;--stroke:#becfca;--accent:#84a29b}.cardio{grid-column:1/4;grid-row:1}.strength{grid-column:4/8;grid-row:1}.free-weights{grid-column:8/11;grid-row:1}.studio{grid-column:11/13;grid-row:1}.functional{grid-column:1/4;grid-row:3}.assessment{grid-column:4/6;grid-row:3}.recovery{grid-column:6/8;grid-row:3}.showers{grid-column:8/10;grid-row:3}.changing{grid-column:10/13;grid-row:3}.cafe{grid-column:1/4;grid-row:5}.nutrition{grid-column:4/6;grid-row:5}.reception{grid-column:6/13;grid-row:5}.aisle{border-radius:20px;background:#e6ece9;display:flex;justify-content:center;align-items:center;color:#a7b8b3;font-size:9px;letter-spacing:.18em;font-weight:800}.aisle-one{grid-column:1/13;grid-row:2}.aisle-two{grid-column:1/13;grid-row:4}.entrance{text-align:center;color:#497c80;font-size:10px;font-weight:800;letter-spacing:.15em;padding:12px}.entrance span{font-size:17px;margin-right:7px}.hover-bubble{position:absolute;bottom:calc(100% + 11px);left:50%;transform:translate(-50%,7px);width:174px;padding:12px;background:#203b40;color:#fff;border-radius:12px;box-shadow:0 12px 26px #162e3880;opacity:0;visibility:hidden;pointer-events:none;transition:opacity .16s ease,transform .16s ease,visibility .16s ease;text-align:left;z-index:10}.area:hover .hover-bubble,.area:focus-visible .hover-bubble{opacity:1;visibility:visible;transform:translate(-50%,0)}.hover-bubble:after{content:'';position:absolute;top:100%;left:calc(50% - 6px);border:6px solid transparent;border-top-color:#203b40}.bubble-heading{display:flex;align-items:center;gap:7px;font-size:11px}.status-dot,.legend i{width:8px;height:8px;border-radius:50%;display:inline-block}.quiet{background:#69c6a3}.moderate{background:#e7ba72}.busy{background:#df8479}.bubble-main{display:flex;align-items:baseline;gap:6px;margin:9px 0 6px}.bubble-main strong{font-size:29px;line-height:1}.bubble-main span{font-size:11px;color:#c4d7d7}.bubble-foot{display:flex;justify-content:space-between;gap:5px;font-size:10px;color:#b8d7ce}.bubble-foot small{font-size:9px;color:#9ab4b5}.floor-footer{font-size:11px;color:#7a8e8d;padding-top:16px}.legend{display:flex;gap:12px;white-space:nowrap}.legend span{display:flex;align-items:center;gap:4px}@media(max-width:820px){.floor-card{padding:16px}.floor-grid{min-width:700px}.plan-shell{overflow-x:auto}.floor-footer{flex-wrap:wrap}.map-caption small{display:none}}@media(max-width:540px){.floor-heading h2{margin-bottom:12px}.map-caption{font-size:11px}.area-name{font-size:12px}.floor-grid{min-height:400px}}
</style>
