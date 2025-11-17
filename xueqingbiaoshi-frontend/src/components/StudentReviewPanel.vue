<template>
  <aside :class="['review-panel', { 'review-panel--fluid': fullWidth }]">
    <header class="review-panel__header">
      <div>
        <p class="review-panel__title">已记录考察</p>
        <p class="review-panel__subtitle" v-if="mentorName">当前导师：{{ mentorName }}</p>
      </div>
      <span class="review-panel__badge">{{ reviews.length }} 条</span>
    </header>
    <p v-if="!reviews.length" class="review-panel__empty">暂无记录，点击“记录学生考察”后可在此查看。</p>
    <ul v-else class="review-list">
      <li v-for="review in reviews" :key="review.id" class="review-item">
        <div class="review-item__info">
          <p class="review-item__name">{{ review.student_name }}</p>
          <p class="review-item__meta">{{ formatReviewTime(review.reviewed_at) }} · {{ review.total_score }} 分</p>
          <p v-if="review.notes" class="review-item__notes">{{ review.notes }}</p>
          <ul class="review-detail-list">
            <li
              v-for="detail in review.details"
              :key="detail.key"
              :class="[
                'review-detail-badge',
                detail.verdict === true ? 'review-detail-badge--pass' : '',
                detail.verdict === false ? 'review-detail-badge--fail' : ''
              ]"
            >
              {{ detail.label }} · {{ detail.points }}分 · {{ verdictLabel(detail.verdict) }}
            </li>
          </ul>
        </div>
        <button type="button" class="review-item__delete" @click="$emit('delete', review.id)">删除</button>
      </li>
    </ul>
  </aside>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { StudentReview } from '@/types'

const props = defineProps<{
  reviews: StudentReview[]
  mentorName?: string | null
  fullWidth?: boolean
}>()

const fullWidth = computed(() => props.fullWidth ?? false)

const formatReviewTime = (value: string) => {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return new Intl.DateTimeFormat('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  }).format(date)
}

const verdictLabel = (value: boolean | null | undefined) => {
  if (value === true) return '符合'
  if (value === false) return '不符合'
  return '未判定'
}
</script>

<style scoped>
.review-panel {
  background: #fff;
  border-radius: 20px;
  padding: 20px 22px;
  box-shadow: 0 20px 48px rgba(15, 23, 42, 0.08);
  width: 340px;
  height: fit-content;
  position: sticky;
  top: 100px;
}

.review-panel--fluid {
  width: 100%;
  position: static;
}

.review-panel__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.review-panel__title {
  margin: 0;
  font-weight: 700;
  color: #1d4ed8;
}

.review-panel__subtitle {
  margin: 4px 0 0;
  color: #475569;
  font-size: 13px;
}

.review-panel__badge {
  background: rgba(37, 99, 235, 0.15);
  color: #1d4ed8;
  padding: 4px 12px;
  border-radius: 999px;
  font-weight: 600;
}

.review-panel__empty {
  margin: 0;
  color: #94a3b8;
  font-size: 14px;
}

.review-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.review-item {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 14px;
  border-radius: 14px;
  background: #f8fafc;
  border: 1px solid rgba(148, 163, 184, 0.24);
}

.review-item__name {
  margin: 0;
  font-weight: 600;
  color: #0f172a;
}

.review-item__meta {
  margin: 4px 0 0;
  font-size: 13px;
  color: #475569;
}

.review-item__notes {
  margin: 6px 0 0;
  font-size: 13px;
  color: #1f2937;
}

.review-detail-list {
  list-style: none;
  padding: 0;
  margin: 10px 0 0;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.review-detail-badge {
  padding: 4px 10px;
  border-radius: 10px;
  font-size: 12px;
  background: rgba(148, 163, 184, 0.25);
  color: #475569;
}

.review-detail-badge--pass {
  background: rgba(16, 185, 129, 0.18);
  color: #047857;
}

.review-detail-badge--fail {
  background: rgba(248, 113, 113, 0.18);
  color: #b91c1c;
}

.review-item__delete {
  border: none;
  background: rgba(248, 113, 113, 0.15);
  color: #b91c1c;
  font-weight: 600;
  border-radius: 999px;
  padding: 6px 14px;
  cursor: pointer;
  align-self: flex-start;
}
</style>
