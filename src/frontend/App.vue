<template>
  <div class="app">
    <header class="header">
      <h1>AI Smart Styling Advisor · MVP</h1>
      <p class="subtitle">Command-driven Vue 3 prototype</p>
    </header>

    <InputForm :advisor="advisor" />
    <OutfitView :advisor="advisor" />
    <SavedOutfits :advisor="advisor" />
    <DebugPanel :advisor="advisor" />

    <footer class="footer">
      <small>© 2025 AI Smart Styling Advisor · Demo MVP</small>
    </footer>
  </div>
</template>

<script setup>
import InputForm from './components/InputForm.vue'
import OutfitView from './components/OutfitView.vue'
import SavedOutfits from './components/SavedOutfits.vue'
import DebugPanel from './components/DebugPanel.vue'
import { createAdvisor } from './composables/useAdvisor'

const advisor = createAdvisor()
</script>
