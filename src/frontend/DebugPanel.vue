<template>
  <section v-if="advisor.showDebug" class="card debug">
    <h2>Debug Panel (dev only)</h2>
    <details open>
      <summary>Request Envelope</summary>
      <pre>{{ advisor.lastEnvelope }}</pre>
    </details>
    <details v-if="advisor.lastResponse">
      <summary>Backend Response JSON</summary>
      <pre>{{ advisor.lastResponse }}</pre>
    </details>
  </section>
</template>

<script setup>
defineProps({ advisor: { type: Object, required: true } })
</script>
