<template>
  <section class="leaderboard">
    <header class="leaderboard__header">
      <div>
        <h2>导师排行</h2>
        <p>根据导师累计得分排序，数据与评审界面保持实时同步。</p>
      </div>
      <RouterLink to="/selection" class="link-btn">返回评审</RouterLink>
    </header>
    <ScoreboardPanel :rows="store.scoreboard" :maxSlots="store.maxStudentsPerMentor" />
  </section>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useAppStore } from '@/stores/appStore'
import ScoreboardPanel from '@/components/ScoreboardPanel.vue'

const store = useAppStore()

onMounted(async () => {
  if (!store.mentors.length) {
    await store.loadInitialState()
  }
})
</script>

<style scoped>
.leaderboard {
  background: #fff;
  border-radius: 24px;
  padding: 32px 36px;
  box-shadow: 0 20px 48px rgba(15, 23, 42, 0.08);
}

.leaderboard__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.leaderboard__header h2 {
  margin: 0 0 8px;
  color: #1d4ed8;
}

.leaderboard__header p {
  margin: 0;
  color: #475569;
}

.link-btn {
  border-radius: 999px;
  padding: 8px 18px;
  text-decoration: none;
  font-weight: 600;
  background: rgba(15, 23, 42, 0.08);
  color: #1f2937;
}
</style>
