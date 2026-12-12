<script setup lang="ts">
// API B：主題卡片。資料來自 GET /api/topics，圖示只跟畫面有關、由前端依 id 決定。
import { computed, onMounted, ref } from 'vue'
import type { Topic, TopicId } from '../types/api'
import { fetchTopics } from '../services/welfareService'

const emit = defineEmits<{ select: [topic: Topic] }>()

const ICONS: Record<TopicId, string> = {
  housing: '⌂',
  parenting: '♡',
  elderly: '☀',
  work: '↗',
}

const topics = ref<Topic[]>([])
const loading = ref(true)
const error = ref('')
const filter = ref('全部')

const filtered = computed(() =>
  filter.value === '全部' ? topics.value : topics.value.filter(t => t.name === filter.value),
)

async function load() {
  loading.value = true
  error.value = ''
  try {
    topics.value = await fetchTopics()
  } catch (e) {
    error.value = e instanceof Error ? e.message : '主題載入失敗，請稍後再試'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="section-head">
    <div>
      <div class="eyebrow">SUPPORT FOR EVERYDAY LIFE</div>
      <h2>從你在意的生活開始</h2>
    </div>
    <label>
      探索主題
      <select v-model="filter" :disabled="loading || !!error">
        <option>全部</option>
        <option v-for="t in topics" :key="t.id">{{ t.name }}</option>
      </select>
    </label>
  </div>

  <p v-if="loading" class="list-state" role="status">主題載入中…</p>
  <div v-else-if="error" class="list-state list-error" role="alert">
    <p>{{ error }}</p>
    <button class="text-button" type="button" @click="load">重新載入</button>
  </div>
  <div v-else class="cards">
    <button
      v-for="(t, i) in filtered"
      :key="t.id"
      class="card"
      type="button"
      @click="emit('select', t)"
    >
      <div class="card-top"><span class="icon">{{ ICONS[t.id] }}</span><span>↗</span></div>
      <h3>{{ t.name }}</h3>
      <p>{{ t.description }}</p>
      <span class="card-number">0{{ i + 1 }} / 探索相關資源</span>
    </button>
  </div>
</template>
