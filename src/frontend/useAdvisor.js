import { reactive, ref, computed } from 'vue'

const API_BASE = import.meta?.env?.VITE_API_BASE?.replace(/\/$/, '') || ''

export function createAdvisor(){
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

  async function onSubmit(){ await runFlow() }
  async function onRetry(){ await runFlow({ retry: true }) }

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
      { category: 'TOP', desc: form.gender === 'F' ? 'Off-white turtleneck sweater' : 'Off-white knit pullover' },
      { category: 'BOTTOM', desc: 'Brown corduroy wide-leg trousers' },
      { category: 'OUTERWEAR', desc: 'Khaki wool overcoat' },
      { category: 'SHOES', desc: 'Brown lace-up boots' },
      { category: 'ACCESSORY', desc: 'Beige scarf' }
    ]
    const temperature = form.bias === 'cold' ? '0-8' : form.bias === 'heat' ? '5-12' : '0-10'
    return {
      status: 'OK',
      data: {
        outfit: {
          slots: baseSlots,
          reason: `Earth-tone ${styleLabel.value} palette, suited for ${occasionLabel.value}.`,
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

  return {
    // state
    form, loading, useMock, showDebug, events, outfit, matches, weatherNote, aesthetic,
    lastEnvelope, lastResponse, saved,
    // labels & computed
    occasionLabel, styleLabel, biasLabel, matchMap,
    // methods
    onSubmit, onRetry, saveCurrent, removeSaved, clearAll, thumbFor, slotKey
  }
}
