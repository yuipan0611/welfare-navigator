<script setup lang="ts">
// API C：某個主題底下的福利清單。topicId 一變就重新打 GET /api/topics/{id}/welfares。
import { ref, watch } from 'vue'
import type { Topic, WelfareSummary } from '../types/api'
import { fetchTopicWelfares } from '../services/welfareService'

const props = defineProps<{ topic: Topic }>()
const emit = defineEmits<{ ask: [topic: Topic, welfare: WelfareSummary] }>()

const items = ref<WelfareSummary[]>([])
const loading = ref(false)
const error = ref('')

async function load() {
  loading.value = true
  error.value = ''
  try {
    const data = await fetchTopicWelfares(props.topic.id)
    items.value = data.items
  } catch (e) {
    error.value = e instanceof Error ? e.message : '福利清單載入失敗，請稍後再試'
  } finally {
    loading.value = false
  }
}

watch(() => props.topic.id, load, { immediate: true })
</script>

<template>
  <div class="welfare-list" aria-live="polite">
    <h3>{{ topic.name }}的福利資源</h3>
    <p v-if="loading" class="list-state" role="status">載入中…</p>
    <div v-else-if="error" class="list-state list-error" role="alert">
      <p>{{ error }}</p>
      <button class="text-button" type="button" @click="load">重新載入</button>
    </div>
    <p v-else-if="items.length === 0" class="list-state">
      這個主題還沒有資料，之後會補上。你也可以直接在上方跟小幫手聊聊。
    </p>
    <ul v-else class="welfare-items">
      <li v-for="w in items" :key="w.id" class="welfare-item">
        <h4>{{ w.title }}</h4>
        <p>{{ w.summary }}</p>
        <p class="welfare-meta">
          {{ w.agency }}｜{{ w.region }}｜資料更新於 {{ w.last_verified }}
        </p>
        <div class="welfare-actions">
          <a :href="w.source_url" target="_blank" rel="noopener noreferrer">查看官方說明 ↗</a>
          <button class="text-button" type="button" @click="emit('ask', topic, w)">
            問小幫手這個
          </button>
        </div>
      </li>
    </ul>
  </div>
</template>
