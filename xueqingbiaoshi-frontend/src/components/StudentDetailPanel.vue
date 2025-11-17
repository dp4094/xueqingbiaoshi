<template>
  <section class="detail-panel">
    <template v-if="detail">
      <header class="detail-panel__header">
        <div class="detail-panel__profile">
          <div class="detail-panel__avatar" :class="{ 'detail-panel__avatar--empty': !detail.photoUrl }">
            <img v-if="detail.photoUrl" :src="detail.photoUrl" alt="学生照片" />
            <span v-else>{{ avatarInitial }}</span>
          </div>
          <div>
            <h3 class="detail-panel__alias">{{ detail.alias }}</h3>
            <p class="detail-panel__meta">导师：{{ detail.mentorName || '—' }} ｜ 当前得分：{{ detail.totalPoints }} 分</p>
          </div>
        </div>
        <div class="detail-panel__pagination" v-if="detail.totalPages > 1">
          <button type="button" class="pager" :disabled="detail.index === 0" @click="emit('pageChange', detail.index - 1)">上一页</button>
          <span>第 {{ detail.index + 1 }} / {{ detail.totalPages }} 页</span>
          <button type="button" class="pager" :disabled="detail.index >= detail.totalPages - 1" @click="emit('pageChange', detail.index + 1)">下一页</button>
        </div>
      </header>
      <div class="detail-panel__grid">
        <article
          v-for="slide in currentSlides"
          :key="slide.key"
          class="detail-card"
          :class="{
            'detail-card--correct': slide.verdict === 'correct',
            'detail-card--incorrect': slide.verdict === 'incorrect'
          }"
        >
          <header class="detail-card__header">
            <h4>{{ slide.label }}</h4>
            <span v-if="slide.points" class="detail-card__points">+{{ slide.points }}分</span>
          </header>
          <p
            class="detail-card__value"
            :class="{ 'detail-card__value--masked': !slide.revealed }"
          >
            {{ slide.revealed ? slide.value : maskedPlaceholder }}
          </p>
          <footer class="detail-card__actions" v-if="slide.judgeable">
            <button
              type="button"
              class="judge judge--correct"
              :class="{ active: slide.verdict === 'correct' }"
              @click="emit('judge', { key: slide.key, verdict: true })"
            >符合</button>
            <button
              type="button"
              class="judge judge--incorrect"
              :class="{ active: slide.verdict === 'incorrect' }"
              @click="emit('judge', { key: slide.key, verdict: false })"
            >不符合</button>
          </footer>
        </article>
      </div>
      <div class="detail-panel__footer">
        <button type="button" class="record-btn" @click="emit('record')">记录学生考察</button>
        <span v-if="recordMessage" class="record-hint">{{ recordMessage }}</span>
      </div>
    </template>
    <div class="detail-panel__empty" v-else>
      暂未选中学生，请先锁定候选人进行信息判读。
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { StudentDetailState } from '@/types'

const props = defineProps<{ detail: StudentDetailState | null; recordFeedback?: string | null }>()

const emit = defineEmits<{
  (e: 'judge', payload: { key: string; verdict: boolean }): void
  (e: 'pageChange', page: number): void
  (e: 'record'): void
}>()

const PAGE_SIZE = 3
const maskedPlaceholder = '点击“符合”或“不符合”后显示真实信息'

const currentSlides = computed(() => {
  if (!props.detail) return []
  const start = props.detail.index * PAGE_SIZE
  return props.detail.slides.slice(start, start + PAGE_SIZE)
})

const avatarInitial = computed(() => props.detail?.alias?.charAt(0) || '学')
const recordMessage = computed(() => props.recordFeedback || '')
</script>

<style scoped>
.detail-panel {
  margin-top: 24px;
  background: #fff;
  border-radius: 20px;
  padding: 24px 28px;
  box-shadow: 0 20px 48px rgba(15, 23, 42, 0.08);
}

.detail-panel__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.detail-panel__profile {
  display: flex;
  align-items: center;
  gap: 16px;
}

.detail-panel__avatar {
  width: 72px;
  height: 72px;
  border-radius: 20px;
  background: rgba(148, 163, 184, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: 600;
  color: #475569;
  overflow: hidden;
}

.detail-panel__avatar--empty {
  border: 1px dashed rgba(148, 163, 184, 0.6);
}

.detail-panel__avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.detail-panel__alias {
  margin: 0;
  font-size: 22px;
  font-weight: 700;
  color: #1f2937;
}

.detail-panel__meta {
  margin: 4px 0 0;
  color: #64748b;
  font-size: 14px;
}

.detail-panel__pagination {
  display: flex;
  gap: 12px;
  align-items: center;
  color: #475569;
}

.pager {
  border: none;
  background: rgba(15, 23, 42, 0.08);
  color: #1f2937;
  padding: 6px 16px;
  border-radius: 999px;
  cursor: pointer;
}

.pager:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.detail-panel__grid {
  margin-top: 20px;
  display: grid;
  gap: 16px;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
}

.detail-card {
  background: #f8fafc;
  border-radius: 16px;
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  border: 1px solid rgba(148, 163, 184, 0.2);
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.detail-card--correct {
  border-color: rgba(34, 197, 94, 0.6);
  box-shadow: 0 8px 24px rgba(34, 197, 94, 0.18);
}

.detail-card--incorrect {
  border-color: rgba(239, 68, 68, 0.6);
  box-shadow: 0 8px 24px rgba(239, 68, 68, 0.18);
}

.detail-card__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #1f2937;
}

.detail-card__points {
  background: rgba(37, 99, 235, 0.16);
  color: #2563eb;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}

.detail-card__value {
  color: #334155;
  line-height: 1.6;
  margin: 0;
}

.detail-card__value--masked {
  color: #94a3b8;
  font-style: italic;
}

.detail-card__actions {
  display: flex;
  gap: 12px;
}

.judge {
  border: none;
  border-radius: 999px;
  padding: 6px 14px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s ease;
  border: 2px solid transparent;
}

.judge--correct {
  background: rgba(34, 197, 94, 0.18);
  color: #15803d;
}

.judge--incorrect {
  background: rgba(239, 68, 68, 0.18);
  color: #b91c1c;
}

.judge.active {
  transform: scale(1.04);
  border-color: currentColor;
}

.detail-panel__empty {
  text-align: center;
  color: #64748b;
}

.detail-panel__footer {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  align-items: center;
}

.record-btn {
  border: none;
  border-radius: 999px;
  padding: 10px 22px;
  background: linear-gradient(135deg, #10b981, #34d399);
  color: #fff;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 8px 24px rgba(16, 185, 129, 0.25);
}

.record-hint {
  font-size: 14px;
  color: #10b981;
  font-weight: 600;
}

</style>
