<template>
  <div class="review-log-view">
    <header class="review-log-header">
      <div>
        <h2>学生考察记录</h2>
        <p>在导师完成判定后，所有记录会汇总到此处，便于统一审核与删除。</p>
      </div>
      <div class="review-log-actions">
        <label>
          <span>导师筛选</span>
          <select v-model="mentorFilter" class="filter-select">
            <option v-for="mentor in mentorOptions" :key="mentor.id" :value="mentor.id">
              {{ mentor.name }}
            </option>
          </select>
        </label>
        <RouterLink to="/selection" class="link-btn">返回评审</RouterLink>
      </div>
    </header>

    <section v-if="loading" class="review-log-empty">正在加载考察记录...</section>
    <section v-else-if="!mentorFilter" class="review-log-empty">暂无导师，请先在管理页添加。</section>
    <StudentReviewPanel
      v-else
      :full-width="true"
      :mentor-name="activeMentor?.name || null"
      :reviews="mentorReviews"
      @delete="handleDelete"
    />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useAppStore } from '@/stores/appStore'
import StudentReviewPanel from '@/components/StudentReviewPanel.vue'

const store = useAppStore()
const mentorFilter = ref<string>('')
const loading = ref(false)

const mentorOptions = computed(() => store.mentors.map(mentor => ({ id: mentor.id, name: mentor.name })))
const mentorReviews = computed(() => store.studentReviews[mentorFilter.value] || [])
const activeMentor = computed(() => store.mentors.find(item => item.id === mentorFilter.value) || null)

const ensureMentorSelection = () => {
  if (!mentorFilter.value && mentorOptions.value.length) {
    mentorFilter.value = mentorOptions.value[0].id
  }
}

const loadReviews = async (mentorId: string) => {
  if (!mentorId) return
  loading.value = true
  try {
    const result = await store.loadMentorReviews(mentorId)
    if (!result.success && result.error) {
      console.error(result.error)
    }
  } finally {
    loading.value = false
  }
}

watch(
  () => mentorFilter.value,
  mentorId => {
    if (mentorId) {
      loadReviews(mentorId)
    }
  }
)

onMounted(async () => {
  if (!store.mentors.length) {
    loading.value = true
    try {
      await store.loadInitialState()
    } finally {
      loading.value = false
    }
  }
  ensureMentorSelection()
  if (mentorFilter.value) {
    await loadReviews(mentorFilter.value)
  }
})

const handleDelete = async (reviewId: number) => {
  if (!mentorFilter.value) return
  const result = await store.deleteStudentReview(mentorFilter.value, reviewId)
  if (!result.success && result.error) {
    console.error(result.error)
  }
}
</script>

<style scoped>
.review-log-view {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.review-log-header {
  background: #fff;
  border-radius: 20px;
  padding: 24px 28px;
  box-shadow: 0 20px 48px rgba(15, 23, 42, 0.08);
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
}

.review-log-header h2 {
  margin: 0 0 8px;
  color: #1d4ed8;
}

.review-log-header p {
  margin: 0;
  color: #475569;
}

.review-log-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.filter-select {
  border-radius: 999px;
  border: 1px solid rgba(148, 163, 184, 0.36);
  padding: 6px 12px;
  margin-left: 8px;
}

.link-btn {
  border-radius: 999px;
  padding: 8px 18px;
  text-decoration: none;
  font-weight: 600;
  background: #2563eb;
  color: #fff;
}

.review-log-empty {
  text-align: center;
  color: #94a3b8;
  font-size: 16px;
  background: #fff;
  border-radius: 20px;
  padding: 40px 0;
}
</style>
