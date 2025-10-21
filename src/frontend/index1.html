<template>
  <div class="app">
    <header class="header">
      <h1>AI Smart Styling Advisor · MVP</h1>
      <p class="subtitle">Command‑driven Vue 3 prototype</p>
    </header>

    <section class="card">
      <h2>Inputs</h2>
      <form class="form" @submit.prevent="onSubmit">
        <div class="row">
          <label>City</label>
          <input v-model.trim="form.city" placeholder="e.g. Eau Claire" required />
        </div>
        <div class="row">
          <label>Occasion</label>
          <select v-model="form.occasion">
            <option value="commute">Commute</option>
            <option value="business">Business</option>
            <option value="friends">Friends</option>
            <option value="sport">Sport</option>
            <option value="date">Date</option>
          </select>
        </div>
        <div class="row">
          <label>Style</label>
          <select v-model="form.style">
            <option value="minimalist">Minimalist</option>
            <option value="vintage">Vintage</option>
            <option value="street">Street</option>
            <option value="elegant">Elegant</option>
            <option value="sporty">Sporty</option>
            <option value="business-casual">Business Casual</option>
          </select>
        </div>
        <div class="row">
          <label>Thermal bias</label>
          <select v-model="form.bias">
            <option value="normal">Normal</option>
            <option value="cold">Runs Cold</option>
            <option value="heat">Runs Hot</option>
          </select>
        </div>
        <div class="row">
          <label>Gender</label>
          <select v-model="form.gender">
            <option value="F">Female</option>
            <option value="M">Male</option>
          </select>
        </div>

        <div class="row row-inline">
          <label class="toggle">
            <input type="checkbox" v-model="useMock" />
            <span>Use Mock backend (demo without server)</span>
          </label>
          <label class="toggle">
            <input type="checkbox" v-model="showDebug" />
            <span>Show Debug Panel</span>
          </label>
        </div>

        <div class="actions">
          <button type="submit" :disabled="loading">{{ loading ? 'Generating…' : 'Get Recommendations' }}</button>
          <button type="button" class="secondary" @click="onRetry" :disabled="loading || !lastResponse">Another Look</button>
          <button type="button" class="ghost" @click="clearAll" :disabled="loading">Clear</button>
        </div>
      </form>
      <p class="notice">Privacy: inputs are used only to generate anonymized features; the UI does not store photos or identity data.</p>
    </section>

    <section v-if="weatherNote || outfit || matches.length" class="card">
      <div class="chipbar">
        <span v-if="weatherNote" class="chip">🌦️ Weather {{ weatherNote }}</span>
        <span class="chip">🎯 Occasion {{ occasionLabel }}</span>
        <span class="chip">🎨 Style {{ styleLabel }}</span>
        <span class="chip">🧍 Gender {{ form.gender === 'F' ? 'Female' : 'Male' }}</span>
        <span class="chip">🧊 Thermal {{ biasLabel }}</span>
      </div>

      <div v-if="outfit" class="outfit">
        <header class="outfit-head">
          <h2>Suggested Outfit</h2>
          <div class="meta">
            <span v-if="outfit.temp_range_c" class="pill">Temp: {{ outfit.temp_range_c }}℃</span>
            <span v-if="aesthetic && aesthetic.score !== undefined" class="pill">Aesthetic Score: {{ aesthetic.score.toFixed(1) }}/10</span>
          </div>
        </header>

        <p v-if="outfit.reason" class="reason">Reason: {{ outfit.reason }}</p>

        <div class="grid">
          <div v-for="slot in outfit.slots" :key="slotKey(slot)" class="item-card">
            <div class="thumb">
              <img :src="thumbFor(slot)" alt="item" />
            </div>
            <div class="content">
              <h3>{{ slot.category }}</h3>
              <p class="desc">{{ slot.desc }}</p>
              <template v-if="matchMap[slot.category]">
                <a class="buy" :href="matchMap[slot.category].product.buy_url" target="_blank">Shop Now ↗</a>
                <p class="muted">{{ matchMap[slot.category].product.name }}</p>
              </template>
              <template v-else>
                <p class="concept">Concept item; will match a real product.</p>
              </template>
            </div>
          </div>
        </div>

        <div class="actions">
          <button type="button" @click="saveCurrent" :disabled="!outfit">Save Outfit</button>
          <button type="button" class="secondary" @click="onRetry" :disabled="loading">Another Look</button>
        </div>
      </div>

      <div v-if="events.length" class="timeline">
        <h3>Event Timeline</h3>
        <ol>
          <li v-for="(e, idx) in events" :key="idx">
            <strong>{{ e.emitted_by }}</strong>
            <span class="note">{{ e.note }}</span>
          </li>
        </ol>
      </div>
    </section>

    <section v-if="saved.length" class="card">
      <h2>Saved Outfits (Local)</h2>
      <div class="saved-list">
        <div v-for="(s, i) in saved" :key="s.id" class="saved-item">
          <div class="saved-head">
            <strong>#{{ i + 1 }}</strong>
            <span class="muted">{{ s.meta }}</span>
            <button class="link danger" @click="removeSaved(s.id)">Delete</button>
          </div>
          <div class="saved-slots">
            <span v-for="sl in s.outfit.slots" :key="sl.category + sl.desc" class="saved-slot">
              {{ sl.category }}: {{ sl.desc }}
            </span>
          </div>
        </div>
      </div>
    </section>

    <section v-if="showDebug" class="card debug">
      <h2>Debug Panel (dev only)</h2>
      <details open>
        <summary>Request Envelope</summary>
        <pre>{{ lastEnvelope }}</pre>
      </details>
      <details v-if="lastResponse">
        <summary>Backend Response JSON</summary>
        <pre>{{ lastResponse }}</pre>
      </details>
    </section>

    <footer class="footer">
      <small>© 2025 AI Smart Styling Advisor · Demo MVP</small>
    </footer>
  </div>
</template>

<script setup>
import { reactive, ref, computed } from 'vue'

// === Env ===
const API_BASE = import.meta?.env?.VITE_API_BASE?.replace(/\/$/, '') || ''

// === Form & state ===
const form = reactive({
  city: 'Eau Claire',
  occasion: 'commute',
  style: 'minimalist',
  bias: 'normal',
  gender: 'F'
})

const loading = ref(false)
const useMock = ref(true)
const showDebug = ref(false)
const events = ref([])
const outfit = ref(null)
const matches = ref([])
const weatherNote = ref('')
const aesthetic = ref(null)

const lastEnvelope = ref('')
const lastResponse = ref('')

// Saved outfits (local)
const saved = ref(loadSaved())
function loadSaved(){
  try { return JSON.parse(localStorage.getItem('saved_outfits') || '[]') } catch { return [] }
}
function persistSaved(){ localStorage.setItem('saved_outfits', JSON.stringify(saved.value)) }
function saveCurrent(){
  if (!outfit.value) return
  const meta = `Occasion:${occasionLabel.value} Style:${styleLabel.value} City:${form.city}`
  saved.value.unshift({ id: cryptoId(), outfit: outfit.value, meta, created_at: Date.now() })
  persistSaved()
}
function removeSaved(id){
  saved.value = saved.value.filter(s => s.id !== id)
  persistSaved()
}
function clearAll(){
  events.value = []
  outfit.value = null
  matches.value = []
  weatherNote.value = ''
  aesthetic.value = null
  lastEnvelope.value = ''
  lastResponse.value = ''
}

// Labels
const occasionLabel = computed(() => ({
  commute: 'Commute', business: 'Business', friends: 'Friends', sport: 'Sport', date: 'Date'
})[form.occasion])
const styleLabel = computed(() => ({
  minimalist: 'Minimalist', vintage: 'Vintage', street: 'Street', elegant: 'Elegant', 'sporty': 'Sporty', 'business-casual': 'Business Casual'
})[form.style])
const biasLabel = computed(() => ({ normal: 'Normal', cold: 'Runs Cold', heat: 'Runs Hot' })[form.bias])

// Match index
const matchMap = computed(() => {
  const map = {}
  for (const m of matches.value){
    if (!m || !m.category) continue
    map[m.category] = m
  }
  return map
})

// Submit & retry
async function onSubmit(){
  await runFlow()
}
async function onRetry(){
  await runFlow({ retry: true })
}

async function runFlow(opts = {}){
  loading.value = true
  try{
    const envelope = buildEnvelope(opts)
    lastEnvelope.value = JSON.stringify(envelope, null, 2)

    let resp
    if (useMock.value){
      await sleep(500)
      resp = mockResponse(envelope)
    } else {
      const res = await fetch(`${API_BASE}/api/command`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(envelope)
      })
      resp = await res.json()
    }

    lastResponse.value = JSON.stringify(resp, null, 2)
    // Parse
    events.value = Array.isArray(resp?.events) ? resp.events : []
    weatherNote.value = events.value.find(e => e.emitted_by === 'WEATHER.FETCH')?.note || ''

    const data = resp?.data || {}
    aesthetic.value = data?.aesthetic || null
    outfit.value = data?.outfit || data?.outfit_v1 || null
    matches.value = Array.isArray(data?.matches) ? data.matches : []

    // Demo matches if backend only returns conceptual outfit
    if (outfit.value && matches.value.length === 0){
      matches.value = outfit.value.slots.map(s => ({
        category: s.category,
        conceptual: false,
        product: demoProductFor(s)
      }))
    }
  }catch(err){
    lastResponse.value = JSON.stringify({ error: String(err) }, null, 2)
  }finally{
    loading.value = false
  }
}

function buildEnvelope(opts = {}){
  const tags = [
    `occasion:${form.occasion}`,
    `style:${form.style}`,
    `bias:${form.bias}`,
    'channel:outfit.generate',
    'locale:en-US'
  ]
  if (opts.retry) tags.push('retry:soften-colors')

  return {
    trace_id: cryptoId(),
    action: 'OUTFIT.GENERATE',
    tags,
    payload: {
      city: form.city,
      gender: form.gender,
      profile_public: {
        style_tags: [toTitle(form.style)]
      }
    }
  }
}

// === Demo helpers ===
function demoProductFor(slot){
  const seed = encodeURIComponent(`${slot.category}-${slot.desc}`)
  return {
    name: `${slot.desc} · Sample`,
    color: 'auto',
    material: 'auto',
    image_url: `https://picsum.photos/seed/${seed}/400/400`,
    buy_url: `https://www.google.com/search?q=${encodeURIComponent(slot.desc)}`,
    style_tags: [toTitle(form.style)]
  }
}

function mockResponse(){
  const baseSlots = [
    { category: 'TOP', desc: form.gender === 'F' ? 'Off‑white turtleneck sweater' : 'Off‑white knit pullover' },
    { category: 'BOTTOM', desc: 'Brown corduroy wide‑leg trousers' },
    { category: 'OUTERWEAR', desc: 'Khaki wool overcoat' },
    { category: 'SHOES', desc: 'Brown lace‑up boots' },
    { category: 'ACCESSORY', desc: 'Beige scarf' }
  ]
  const temperature = form.bias === 'cold' ? '0-8' : form.bias === 'heat' ? '5-12' : '0-10'
  return {
    status: 'OK',
    data: {
      outfit: {
        slots: baseSlots,
        reason: `Earth‑tone ${styleLabel.value} palette, suited for ${occasionLabel.value}.`,
        temp_range_c: temperature
      },
      matches: baseSlots.map(s => ({ category: s.category, conceptual: false, score: 4, product: demoProductFor(s) })),
      aesthetic: { score: 8.4, critique: 'Consistent palette and layering.' }
    },
    events: [
      { emitted_by: 'WEATHER.FETCH', note: '7℃, light rain' },
      { emitted_by: 'OUTFIT.GENERATE', note: 'OutfitV1 produced' },
      { emitted_by: 'PRODUCT.MATCH', note: 'matched 5 slots' },
      { emitted_by: 'AESTHETIC.SCORE', note: 'score 8.4/10' }
    ],
    error: null
  }
}

function thumbFor(slot){
  const m = matchMap.value[slot.category]
  return (m && m.product && m.product.image_url) || `https://picsum.photos/seed/${encodeURIComponent(slot.category)}/400/400`
}

function slotKey(slot){
  return `${slot.category}-${slot.desc}`
}

function toTitle(s){
  return String(s || '').replace(/(^|[-_])([a-z])/g, (_, p1, p2) => (p1 ? ' ' : '') + p2.toUpperCase())
}

function cryptoId(){
  if (window.crypto?.randomUUID) return window.crypto.randomUUID()
  return 'id-' + Math.random().toString(36).slice(2) + Date.now().toString(36)
}

function sleep(ms){ return new Promise(r => setTimeout(r, ms)) }
</script>

<style>
:root{ --bg:#0b0c10; --card:#111318; --muted:#9aa1a9; --text:#e9eef2; --brand:#5eead4; --line:#20242c; --pill:#1f2937; --accent:#db2777 }
*{ box-sizing: border-box }
body, html, #app{ height: 100% }
body{ margin:0; background: var(--bg); color: var(--text); font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial }
.app{ max-width: 1080px; margin: 0 auto; padding: 24px }
.header{ padding: 8px 0 16px }
.header h1{ margin:0; font-size: 28px }
.subtitle{ margin: 6px 0 0; color: var(--muted) }
.card{ background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 18px 18px 14px; margin: 14px 0; box-shadow: 0 6px 16px rgba(0,0,0,.25) }
.form{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); grid-gap: 12px }
.row{ display: flex; flex-direction: column; gap: 6px }
.row-inline{ grid-column: 1 / -1; display: flex; gap: 18px; align-items: center }
label{ font-size: 13px; color: var(--muted) }
input, select{ height: 38px; border-radius: 10px; border: 1px solid var(--line); background: #0f1116; color: var(--text); padding: 0 10px; outline: none }
.toggle{ display: inline-flex; align-items: center; gap: 8px; user-select: none }
.actions{ grid-column: 1 / -1; display: flex; gap: 10px; margin-top: 6px }
button{ height: 38px; padding: 0 14px; border-radius: 10px; border: 1px solid #1f2937; background: linear-gradient(180deg, #1f2937, #0f172a); color: #e5e7eb; cursor: pointer }
button.secondary{ background: transparent; border-color: #374151 }
button.ghost{ background: transparent; border-color: transparent; color: var(--muted) }
button.link{ background: transparent; border: none; color: #60a5fa; cursor: pointer; padding: 0; height: auto }
button.danger{ color: #fca5a5 }
button:disabled{ opacity: .6; cursor: not-allowed }
.notice{ margin: 10px 0 0; font-size: 12px; color: var(--muted) }
.chipbar{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px }
.chip{ background: #0f172a; border: 1px solid #1f2937; border-radius: 999px; padding: 6px 10px; font-size: 12px; color: #cbd5e1 }
.outfit{ }
.outfit-head{ display: flex; justify-content: space-between; align-items: center }
.outfit-head h2{ margin: 0 0 6px 0 }
.pill{ background: var(--pill); border: 1px solid #374151; color: #cbd5e1; border-radius: 999px; padding: 6px 10px; margin-left: 8px; font-size: 12px }
.meta{ display: flex; align-items: center }
.reason{ color: #d1d5db; margin: 8px 0 14px }
.grid{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px }
.item-card{ display: grid; grid-template-columns: 92px 1fr; gap: 12px; border: 1px solid var(--line); border-radius: 12px; padding: 10px; background: #0d1016 }
.thumb{ width: 92px; height: 92px; overflow: hidden; border-radius: 10px; background: #0b0e14; border: 1px solid #1a1f2a }
.thumb img{ width: 100%; height: 100%; object-fit: cover }
.content h3{ margin: 0 0 4px 0; font-size: 14px }
.desc{ margin: 0 0 6px 0; font-size: 13px; color: #d1d5db }
.concept{ font-size: 12px; color: var(--muted) }
.buy{ display: inline-block; margin: 4px 0; font-size: 13px; color: #60a5fa; text-decoration: none }
.muted{ color: var(--muted); font-size: 12px }
.timeline{ margin-top: 16px }
.timeline h3{ margin: 0 0 6px 0 }
.timeline ol{ margin: 0; padding-left: 18px }
.timeline li{ margin: 4px 0 }
.timeline .note{ margin-left: 8px; color: var(--muted) }
.saved-list{ display: grid; gap: 10px }
.saved-item{ border: 1px dashed #283041; padding: 10px; border-radius: 10px; background: #0c1017 }
.saved-head{ display:flex; align-items:center; gap: 10px }
.saved-slots{ margin-top: 8px; display: flex; flex-wrap: wrap; gap: 8px }
.saved-slot{ background: #0f172a; border: 1px solid #1f2937; color:#cbd5e1; font-size: 12px; padding: 4px 8px; border-radius: 999px }
.debug pre{ white-space: pre-wrap; word-break: break-word; background: #0a0d12; padding: 12px; border-radius: 10px; border: 1px solid #1c2230 }
.footer{ display:flex; justify-content:center; padding: 10px; color: var(--muted) }
</style>

