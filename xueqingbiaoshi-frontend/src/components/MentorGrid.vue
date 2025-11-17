<template>
  <div class="mentor-grid">
    <button
      v-for="mentor in mentors"
      :key="mentor.id"
      type="button"
      class="mentor-card"
      :class="{ active: mentor.id === selectedMentorId }"
      @click="$emit('select', mentor.id)"
    >
      <div class="mentor-card__title">
        <span class="mentor-card__name">{{ mentor.name }}</span>
        <span class="mentor-card__status" :class="mentorStatusClass(mentor)">{{ mentorStatusLabel(mentor) }}</span>
      </div>
      <div class="mentor-card__meta">
        <span class="mentor-card__title-text">{{ mentor.title || '—' }}</span>
        <span class="mentor-card__description">{{ mentor.description || '暂无导师简介' }}</span>
      </div>
      <div class="mentor-card__footer">
        <span>已选 {{ mentor.selected_student_ids.length }} / {{ mentor.selected_student_ids.length + mentor.remaining_slots }}</span>
        <span>累积得分 {{ mentor.total_score }} 分</span>
      </div>
    </button>
  </div>
</template>

<script setup lang="ts">
import type { Mentor } from '@/types'

defineProps<{ mentors: Mentor[]; selectedMentorId: string | null }>()

const mentorStatusLabel = (mentor: Mentor) => {
  if (mentor.completed) {
    return '评审完成'
  }
  if (mentor.selected_student_ids.length > 0) {
    return '评审中'
  }
  return '待开启'
}

const mentorStatusClass = (mentor: Mentor) => {
  if (mentor.completed) {
    return 'done'
  }
  if (mentor.selected_student_ids.length > 0) {
    return 'progress'
  }
  return 'idle'
}
</script>

<style scoped>
.mentor-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 18px;
}

.mentor-card {
  background: #fff;
  border: 1px solid rgba(15, 23, 42, 0.08);
  border-radius: 16px;
  padding: 18px;
  text-align: left;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.mentor-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 18px 36px rgba(37, 99, 235, 0.18);
}

.mentor-card.active {
  border-color: #2563eb;
  box-shadow: 0 16px 32px rgba(37, 99, 235, 0.18);
}

.mentor-card__title {
  display: flex;
  justify-content: space-between;
  font-weight: 600;
}

.mentor-card__name {
  font-size: 16px;
}

.mentor-card__status {
  font-size: 12px;
  padding: 2px 10px;
  border-radius: 999px;
  background: rgba(37, 99, 235, 0.12);
  color: #2563eb;
}

.mentor-card__status.done {
  background: rgba(22, 163, 74, 0.12);
  color: #16a34a;
}

.mentor-card__status.progress {
  background: rgba(249, 115, 22, 0.12);
  color: #ea580c;
}

.mentor-card__status.idle {
  background: rgba(148, 163, 184, 0.16);
  color: #475569;
}

.mentor-card__meta {
  margin-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.mentor-card__title-text {
  font-weight: 500;
  color: #1f2937;
}

.mentor-card__description {
  color: #64748b;
  font-size: 13px;
  line-height: 1.4;
}

.mentor-card__footer {
  margin-top: 12px;
  display: flex;
  justify-content: space-between;
  color: #475569;
  font-size: 14px;
}
</style>
