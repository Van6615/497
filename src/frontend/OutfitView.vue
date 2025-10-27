<template>
  <section v-if="advisor.weatherNote || advisor.outfit || advisor.matches.length" class="card">
    <div class="chipbar">
      <span v-if="advisor.weatherNote" class="chip">🌦️ Weather {{ advisor.weatherNote }}</span>
      <span class="chip">🎯 Occasion {{ advisor.occasionLabel }}</span>
      <span class="chip">🎨 Style {{ advisor.styleLabel }}</span>
      <span class="chip">🧍 Gender {{ advisor.form.gender === 'F' ? 'Female' : 'Male' }}</span>
      <span class="chip">🧊 Thermal {{ advisor.biasLabel }}</span>
    </div>

    <div v-if="advisor.outfit" class="outfit">
      <header class="outfit-head">
        <h2>Suggested Outfit</h2>
        <div class="meta">
          <span v-if="advisor.outfit.temp_range_c" class="pill">Temp: {{ advisor.outfit.temp_range_c }}℃</span>
          <span v-if="advisor.aesthetic && advisor.aesthetic.score !== undefined" class="pill">Aesthetic Score: {{ advisor.aesthetic.score.toFixed(1) }}/10</span>
        </div>
      </header>

      <p v-if="advisor.outfit.reason" class="reason">Reason: {{ advisor.outfit.reason }}</p>

      <div class="grid">
        <div v-for="slot in advisor.outfit.slots" :key="advisor.slotKey(slot)" class="item-card">
          <div class="thumb">
            <img :src="advisor.thumbFor(slot)" alt="item" />
          </div>
          <div class="content">
            <h3>{{ slot.category }}</h3>
            <p class="desc">{{ slot.desc }}</p>
            <template v-if="advisor.matchMap[slot.category]">
              <a class="buy" :href="advisor.matchMap[slot.category].product.buy_url" target="_blank">Shop Now ↗</a>
              <p class="muted">{{ advisor.matchMap[slot.category].product.name }}</p>
            </template>
            <template v-else>
              <p class="concept">Concept item; will match a real product.</p>
            </template>
          </div>
        </div>
      </div>

      <div class="actions">
        <button type="button" @click="advisor.saveCurrent" :disabled="!advisor.outfit">Save Outfit</button>
        <button type="button" class="secondary" @click="advisor.onRetry" :disabled="advisor.loading">Another Look</button>
      </div>
    </div>

    <div v-if="advisor.events.length" class="timeline">
      <h3>Event Timeline</h3>
      <ol>
        <li v-for="(e, idx) in advisor.events" :key="idx">
          <strong>{{ e.emitted_by }}</strong>
          <span class="note">{{ e.note }}</span>
        </li>
      </ol>
    </div>
  </section>
</template>

<script setup>
defineProps({ advisor: { type: Object, required: true } })
</script>
