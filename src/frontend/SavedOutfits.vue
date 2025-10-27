<template>
  <section v-if="advisor.saved.length" class="card">
    <h2>Saved Outfits (Local)</h2>
    <div class="saved-list">
      <div v-for="(s, i) in advisor.saved" :key="s.id" class="saved-item">
        <div class="saved-head">
          <strong>#{{ i + 1 }}</strong>
          <span class="muted">{{ s.meta }}</span>
          <button class="link danger" @click="advisor.removeSaved(s.id)">Delete</button>
        </div>
        <div class="saved-slots">
          <span v-for="sl in s.outfit.slots" :key="sl.category + sl.desc" class="saved-slot">
            {{ sl.category }}: {{ sl.desc }}
          </span>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
defineProps({ advisor: { type: Object, required: true } })
</script>
