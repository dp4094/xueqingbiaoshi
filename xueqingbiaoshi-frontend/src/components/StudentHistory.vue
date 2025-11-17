<template>
  <section class="history">
    <div class="history__tabs" v-if="mentorOptions.length > 1">
      <button
        v-for="mentor in mentorOptions"
        :key="mentor.id"
        class="history__tab"
        :class="{ active: mentor.id === activeMentorId }"
        type="button"
        @click="$emit('switchMentor', mentor.id)"
      >
        {{ mentor.name }}
      </button>
    </div>
    <div class="history__list" v-if="entries.length">
      <button
        v-for="entry in entries"
        :key="entry.studentId"
        type="button"
        class="history__entry"
        @click="$emit('selectEntry', entry)"
      >
        {{ entry.alias }}
      </button>
    </div>
    <div class="history__empty" v-else>暂无候选历史记录</div>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { StudentHistoryEntry } from '@/types'

const props = defineProps<{
  entries: StudentHistoryEntry[]
  mentors: Array<{ id: string; name: string }>
  activeMentorId: string | null
}>()

defineEmits(['switchMentor', 'selectEntry'])

const mentorOptions = computed(() => props.mentors)
</script>

<style scoped>
.history {
  margin-top: 24px;
  background: #fff;
  border-radius: 20px;
  padding: 20px 24px;
  box-shadow: 0 16px 36px rgba(15, 23, 42, 0.06);
}

.history__tabs {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.history__tab {
  border: none;
  background: rgba(15, 23, 42, 0.08);
  border-radius: 999px;
  padding: 8px 18px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  color: #1f2937;
}

.history__tab.active {
  background: #2563eb;
  color: #fff;
}

.history__list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.history__entry {
  border: 1px solid rgba(37, 99, 235, 0.3);
  background: transparent;
  color: #2563eb;
  border-radius: 12px;
  padding: 8px 16px;
  cursor: pointer;
  transition: background 0.2s ease;
}

.history__entry:hover {
  background: rgba(37, 99, 235, 0.08);
}

.history__empty {
  text-align: center;
  color: #64748b;
}
</style>
