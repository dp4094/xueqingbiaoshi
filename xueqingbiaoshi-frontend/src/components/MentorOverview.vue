<template>
  <div class="mentor-overview" v-if="mentor">
    <div class="mentor-overview__info">
      <h3 class="mentor-overview__name">{{ mentor.name }}</h3>
      <p class="mentor-overview__title">{{ mentor.title }}</p>
      <p class="mentor-overview__description">{{ mentor.description || '暂无导师简介' }}</p>
      <div class="mentor-overview__stats">
        <span>已选学生：<strong>{{ mentor.selected_student_ids.length }} / {{ totalSlots }}</strong></span>
        <span>累计得分：<strong>{{ mentor.total_score }}</strong> 分</span>
      </div>
    </div>
    <div class="mentor-overview__actions">
      <button class="btn btn-primary" type="button" @click="$emit('start')" :disabled="playing">开始频闪</button>
      <button class="btn btn-secondary" type="button" @click="$emit('pause')" :disabled="!playing">暂停</button>
      <button class="btn btn-primary" type="button" @click="$emit('select')">锁定当前学生</button>
      <button class="btn btn-secondary" type="button" @click="$emit('back')">返回导师列表</button>
    </div>
  </div>
  <div class="mentor-overview mentor-overview--empty" v-else>
    <p>请选择一位导师开启评审流程。</p>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Mentor } from '@/types'

const props = defineProps<{ mentor: Mentor | null; maxStudents: number; playing: boolean }>()

defineEmits(['start', 'pause', 'select', 'back'])

const totalSlots = computed(() => {
  if (!props.mentor) return props.maxStudents
  return props.mentor.selected_student_ids.length + props.mentor.remaining_slots
})
</script>

<style scoped>
.mentor-overview {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 24px;
  background: #fff;
  border-radius: 20px;
  padding: 24px 28px;
  box-shadow: 0 20px 48px rgba(15, 23, 42, 0.08);
}

.mentor-overview__info {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.mentor-overview__name {
  margin: 0;
  font-size: 22px;
  font-weight: 700;
  color: #1f2937;
}

.mentor-overview__title {
  margin: 0;
  color: #475569;
  font-weight: 500;
}

.mentor-overview__description {
  margin: 0;
  color: #64748b;
  max-width: 520px;
  line-height: 1.6;
}

.mentor-overview__stats {
  display: flex;
  gap: 18px;
  color: #1f2937;
  font-size: 14px;
}

.mentor-overview__actions {
  display: flex;
  gap: 12px;
}

.btn {
  border: none;
  border-radius: 999px;
  padding: 10px 22px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.btn-primary {
  background: #2563eb;
  color: #fff;
  box-shadow: 0 12px 24px rgba(37, 99, 235, 0.25);
}

.btn-secondary {
  background: rgba(15, 23, 42, 0.08);
  color: #1f2937;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  box-shadow: none;
  transform: none;
}

.mentor-overview--empty {
  justify-content: center;
  text-align: center;
  color: #64748b;
  font-size: 16px;
}
</style>
