<template>
  <section class="card">
    <h2>Inputs</h2>
    <form class="form" @submit.prevent="advisor.onSubmit">
      <div class="row">
        <label>City</label>
        <input v-model.trim="advisor.form.city" placeholder="e.g. Eau Claire" required />
      </div>
      <div class="row">
        <label>Occasion</label>
        <select v-model="advisor.form.occasion">
          <option value="commute">Commute</option>
          <option value="business">Business</option>
          <option value="friends">Friends</option>
          <option value="sport">Sport</option>
          <option value="date">Date</option>
        </select>
      </div>
      <div class="row">
        <label>Style</label>
        <select v-model="advisor.form.style">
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
        <select v-model="advisor.form.bias">
          <option value="normal">Normal</option>
          <option value="cold">Runs Cold</option>
          <option value="heat">Runs Hot</option>
        </select>
      </div>
      <div class="row">
        <label>Gender</label>
        <select v-model="advisor.form.gender">
          <option value="F">Female</option>
          <option value="M">Male</option>
        </select>
      </div>

      <div class="row row-inline">
        <label class="toggle">
          <input type="checkbox" v-model="advisor.useMock" />
          <span>Use Mock backend (demo without server)</span>
        </label>
        <label class="toggle">
          <input type="checkbox" v-model="advisor.showDebug" />
          <span>Show Debug Panel</span>
        </label>
      </div>

      <div class="actions">
        <button type="submit" :disabled="advisor.loading">{{ advisor.loading ? 'Generating…' : 'Get Recommendations' }}</button>
        <button type="button" class="secondary" @click="advisor.onRetry" :disabled="advisor.loading || !advisor.outfit">Another Look</button>
        <button type="button" class="ghost" @click="advisor.clearAll" :disabled="advisor.loading">Clear</button>
      </div>
    </form>
    <p class="notice">Privacy: inputs are used only to generate anonymized features; the UI does not store photos or identity data.</p>
  </section>
</template>

<script setup>
defineProps({ advisor: { type: Object, required: true } })
</script>
