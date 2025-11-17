<template>
  <div class="selection-view">
    <header class="selection-header">
      <div>
        <h2>导师评审</h2>
        <p>点击“开始频闪”后系统会随机轮播学生候选，锁定后可进入信息判读环节。</p>
      </div>
      <div class="selection-header__actions">
        <RouterLink to="/" class="link-btn">返回首页</RouterLink>
        <RouterLink to="/management" class="link-btn">数据管理</RouterLink>
        <RouterLink to="/leaderboard" class="link-btn">导师排名</RouterLink>
        <RouterLink to="/reviews" class="link-btn link-btn--primary">考察记录</RouterLink>
      </div>
    </header>

    <div v-if="loading" class="loading">正在加载数据，请稍候...</div>
    <div v-else>
      <div v-if="store.selectionStage === 'mentor'" class="mentor-stage">
        <div class="stage-title">
          <h3>导师列表</h3>
          <p>选择一位导师以开始抽取其名下学生，状态显示当前评审进度。</p>
        </div>
        <MentorGrid :mentors="store.mentors" :selectedMentorId="store.carousel.mentorId" @select="handleMentorSelect" />
      </div>

      <div v-else class="scoring-stage">
        <MentorOverview
          :mentor="store.currentMentor"
          :maxStudents="store.maxStudentsPerMentor"
          :playing="store.carousel.playing"
          @start="handleStart"
          @pause="handlePause"
          @select="handleSelect"
          @back="handleBack"
        />
        <StudentCarousel :student="store.currentStudent" :playing="store.carousel.playing" />
        <StudentHistory
          :entries="store.history"
          :mentors="historyMentorOptions"
          :activeMentorId="store.historyView.mentorId"
          @switchMentor="store.setHistoryMentor"
          @selectEntry="handleHistorySelect"
        />
        <StudentDetailPanel
          :detail="store.selectedDetail"
          :record-feedback="recordFeedback"
          @judge="handleJudge"
          @pageChange="store.setDetailPage"
          @record="handleRecord"
        />

        <div class="table-toolbar">
          <label>
            <span>导师筛选</span>
            <select v-model="selectedFilter" class="filter-select">
              <option value="all">全部导师</option>
              <option v-for="mentor in mentorOptions" :key="mentor.id" :value="mentor.id">{{ mentor.name }}</option>
            </select>
          </label>
        </div>
        <StudentTable :rows="store.filteredStudents" />
      </div>

      <ScoreboardPanel :rows="store.scoreboard" :maxSlots="store.maxStudentsPerMentor" />
    </div>

    <div v-if="feedback" class="feedback">{{ feedback }}</div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useAppStore } from '@/stores/appStore'
import MentorGrid from '@/components/MentorGrid.vue'
import MentorOverview from '@/components/MentorOverview.vue'
import StudentCarousel from '@/components/StudentCarousel.vue'
import StudentHistory from '@/components/StudentHistory.vue'
import StudentDetailPanel from '@/components/StudentDetailPanel.vue'
import StudentTable from '@/components/StudentTable.vue'
import ScoreboardPanel from '@/components/ScoreboardPanel.vue'
import type { StudentHistoryEntry } from '@/types'

const store = useAppStore()
const loading = ref(false)
const feedback = ref<string | null>(null)
const recordFeedback = ref<string | null>(null)
const selectedFilter = ref('all')

const mentorOptions = computed(() => store.mentors.map(mentor => ({ id: mentor.id, name: mentor.name })))
const historyMentorOptions = computed(() => {
  return store.historyMentorIds.map(id => {
    const mentor = store.mentors.find(item => item.id === id)
    return { id, name: mentor?.name || '导师' }
  })
})

watch(selectedFilter, value => {
  store.setStudentFilterMentorId(value)
})

onMounted(async () => {
  loading.value = true
  try {
    await store.loadInitialState()
    selectedFilter.value = store.studentFilterMentorId
  } catch (error) {
    console.error(error)
    feedback.value = '初始化数据失败，请稍后重试。'
  } finally {
    loading.value = false
  }
})

const handleMentorSelect = (mentorId: string) => {
  store.setCarouselMentor(mentorId)
  selectedFilter.value = mentorId
}

const handleStart = () => {
  const result = store.startCarouselAuto()
  if (!result.success && result.message) {
    feedback.value = result.message
  }
}

const handlePause = () => {
  store.stopCarouselAuto()
}

const handleSelect = async () => {
  const result = await store.selectCurrentStudent()
  if (!result.success && result.error) {
    feedback.value = result.error
  }
}

const handleBack = () => {
  store.setSelectionStage('mentor')
}

const handleHistorySelect = (entry: StudentHistoryEntry) => {
  store.showHistoryStudent(entry.mentorId, entry.studentId)
}

const handleJudge = async ({ key, verdict }: { key: string; verdict: boolean }) => {
  const result = await store.judgeDetail(key, verdict)
  if (!result.success && result.error) {
    feedback.value = result.error
  }
}

const handleRecord = async () => {
  const result = await store.recordStudentReview()
  if (!result.success && result.error) {
    feedback.value = result.error
  } else {
    recordFeedback.value = '记录成功'
    setTimeout(() => (recordFeedback.value = null), 2000)
  }
}

</script>

<style scoped>
.selection-view {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.selection-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  border-radius: 20px;
  padding: 24px 28px;
  box-shadow: 0 20px 48px rgba(15, 23, 42, 0.08);
}

.selection-header h2 {
  margin: 0 0 8px;
  color: #1d4ed8;
}

.selection-header p {
  margin: 0;
  color: #475569;
}

.selection-header__actions {
  display: flex;
  gap: 12px;
}

.link-btn {
  border-radius: 999px;
  padding: 8px 18px;
  text-decoration: none;
  font-weight: 600;
  background: rgba(15, 23, 42, 0.08);
  color: #1f2937;
}

.link-btn--primary {
  background: #2563eb;
  color: #fff;
}

.stage-title {
  background: #fff;
  border-radius: 20px;
  padding: 20px 24px;
  box-shadow: 0 16px 32px rgba(15, 23, 42, 0.06);
  margin-bottom: 20px;
}

.stage-title h3 {
  margin: 0 0 8px;
}

.mentor-stage {
  display: flex;
  flex-direction: column;
  gap: 20px;
}


.table-toolbar {
  margin-top: 24px;
  display: flex;
  justify-content: flex-end;
}

.table-toolbar label {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #475569;
}

.filter-select {
  border-radius: 999px;
  border: 1px solid rgba(148, 163, 184, 0.36);
  padding: 6px 12px;
}

.loading {
  text-align: center;
  color: #475569;
}

.feedback {
  align-self: flex-end;
  background: rgba(239, 68, 68, 0.1);
  color: #b91c1c;
  padding: 8px 14px;
  border-radius: 999px;
  font-size: 13px;
}
</style>
