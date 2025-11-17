<template>
  <section class="management-view">
    <header class="management-view__header">
      <div>
        <p class="eyebrow">数据管理</p>
        <h2>导师 & 学生档案</h2>
        <p>通过可视化表单维护导师与学生信息，支持 mock API 离线调试与 PyWebView 实际环境。</p>
      </div>
      <div class="management-view__status">
        <span :class="['status-pill', bridgeConnected ? 'status-pill--online' : 'status-pill--mock']">
          {{ bridgeConnected ? 'PyWebView API 已连接' : 'Mock 数据模式' }}
        </span>
        <RouterLink to="/selection" class="link-btn">返回抽取流程</RouterLink>
      </div>
    </header>

    <div v-if="loading" class="management-view__loading">正在加载数据，请稍候...</div>

    <div v-else class="management-view__grid">
      <MentorManager
        :mentors="mentors"
        :selectedMentorId="selectedMentorId"
        :mentorForm="mentorForm"
        :formMode="mentorFormMode"
        :busy="mentorBusy"
        :successMessage="mentorSuccess"
        :errorMessage="mentorError"
        @select="selectMentor"
        @create="startCreateMentor"
        @edit="startEditMentor"
        @delete="handleMentorDelete"
        @submit="submitMentor"
      />

      <StudentManager
        :students="studentsForMentor"
        :mentorName="selectedMentor?.name || ''"
        :disabled="!selectedMentor"
        :studentForm="studentForm"
        :formMode="studentFormMode"
        :busy="studentBusy"
        :successMessage="studentSuccess"
        :errorMessage="studentError"
        :photoUploading="studentPhotoUploading"
        @create="startCreateStudent"
        @edit="startEditStudent"
        @delete="handleStudentDelete"
        @submit="submitStudent"
        @selectPhoto="selectStudentPhotoFile"
        @removePhoto="removeStudentPhoto"
      />
    </div>

    <section class="scoreboard-preview">
      <header>
        <div>
          <p class="eyebrow">实时排名快照</p>
          <h3>导师积分预览</h3>
        </div>
        <RouterLink to="/leaderboard" class="link-btn">查看完整榜单</RouterLink>
      </header>
      <ul class="scoreboard-preview__list">
        <li v-for="row in scoreboardPreview" :key="row.mentor_id">
          <span class="rank">#{{ row.rank }}</span>
          <div>
            <p class="mentor-name">{{ row.mentor_name }}</p>
            <small>{{ row.mentor_title }}</small>
          </div>
          <span class="chips">已抽取 {{ row.selected_count }}</span>
          <strong>{{ row.total_score.toFixed(0) }} 分</strong>
        </li>
        <li v-if="!scoreboardPreview.length" class="scoreboard-preview__empty">暂无排名数据</li>
      </ul>
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useAppStore } from '@/stores/appStore'
import { hasBridge } from '@/services/api'
import MentorManager from '@/components/management/MentorManager.vue'
import StudentManager from '@/components/management/StudentManager.vue'
import { useManagementPanel } from '@/composables/useManagementPanel'

const store = useAppStore()
const loading = ref(false)
const bridgeConnected = hasBridge

const {
  mentors,
  mentorCount,
  selectedMentorId,
  selectedMentor,
  studentsForMentor,
  mentorForm,
  mentorFormMode,
  mentorBusy,
  mentorSuccess,
  mentorError,
  studentForm,
  studentFormMode,
  studentBusy,
  studentSuccess,
  studentError,
  studentPhotoUploading,
  selectStudentPhotoFile,
  removeStudentPhoto,
  selectMentor,
  startCreateMentor,
  startEditMentor,
  submitMentor,
  deleteMentor,
  startCreateStudent,
  startEditStudent,
  submitStudent,
  deleteStudent
} = useManagementPanel()

const scoreboardPreview = computed(() =>
  store.scoreboard.map((row, index) => ({ ...row, rank: index + 1 })).slice(0, 5)
)

const ensureDataLoaded = async () => {
  if (store.mentors.length) {
    return
  }
  loading.value = true
  try {
    await store.loadInitialState()
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const confirmAction = (message: string) => {
  if (typeof window === 'undefined') return true
  return window.confirm(message)
}

const handleMentorDelete = async (mentorId: string) => {
  if (!confirmAction('确认删除该导师及其学生吗？')) return
  await deleteMentor(mentorId)
}

const handleStudentDelete = async (studentId: string) => {
  if (!confirmAction('确认删除该学生档案吗？')) return
  await deleteStudent(studentId)
}

onMounted(async () => {
  await ensureDataLoaded()
  if (!mentorCount.value) {
    startCreateMentor()
  }
})
</script>

<style scoped>
.management-view {
  display: flex;
  flex-direction: column;
  gap: 28px;
}

.management-view__header {
  background: #fff;
  border-radius: 24px;
  padding: 32px 36px;
  box-shadow: 0 20px 48px rgba(15, 23, 42, 0.08);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.management-view__status {
  display: flex;
  gap: 12px;
  align-items: center;
}

.link-btn {
  border-radius: 999px;
  padding: 8px 18px;
  text-decoration: none;
  font-weight: 600;
  background: rgba(15, 23, 42, 0.08);
  color: #1f2937;
}

.eyebrow {
  margin: 0;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: #94a3b8;
}

.status-pill {
  border-radius: 999px;
  padding: 6px 16px;
  font-size: 13px;
  font-weight: 600;
}

.status-pill--online {
  background: rgba(34, 197, 94, 0.15);
  color: #15803d;
}

.status-pill--mock {
  background: rgba(248, 113, 113, 0.15);
  color: #b91c1c;
}

.management-view__loading {
  text-align: center;
  background: #fff;
  border-radius: 24px;
  padding: 32px;
  box-shadow: 0 20px 48px rgba(15, 23, 42, 0.08);
  color: #475569;
}

.management-view__grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
  gap: 28px;
}

.scoreboard-preview {
  background: #fff;
  border-radius: 24px;
  padding: 28px 32px;
  box-shadow: 0 16px 36px rgba(15, 23, 42, 0.08);
}

.scoreboard-preview header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.scoreboard-preview__list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.scoreboard-preview__list li {
  display: grid;
  grid-template-columns: 60px 1fr 140px 80px;
  align-items: center;
  padding: 12px 16px;
  border-radius: 16px;
  border: 1px solid rgba(148, 163, 184, 0.24);
}

.scoreboard-preview__list .rank {
  font-weight: 700;
  color: #2563eb;
}

.mentor-name {
  margin: 0;
  font-weight: 600;
}

.chips {
  background: rgba(37, 99, 235, 0.08);
  color: #1d4ed8;
  padding: 4px 12px;
  border-radius: 999px;
  text-align: center;
  font-size: 13px;
}

.scoreboard-preview__empty {
  text-align: center;
  color: #94a3b8;
  border: 1px dashed rgba(148, 163, 184, 0.5);
}
</style>
