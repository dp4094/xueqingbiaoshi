<template>
  <section class="scoreboard">
    <header class="scoreboard__header">
      <h3>导师打分概览</h3>
      <span>展示当前评审进度与累计得分情况</span>
    </header>
    <table class="scoreboard__table">
      <thead>
        <tr>
          <th>排名</th>
          <th>导师</th>
          <th>院系 / 职务</th>
          <th>已选学生</th>
          <th>累计得分</th>
          <th>状态</th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="!rows.length">
          <td colspan="6" class="empty">暂无数据</td>
        </tr>
        <tr v-for="(row, index) in rows" :key="row.mentor_id">
          <td>{{ index + 1 }}</td>
          <td>{{ row.mentor_name }}</td>
          <td>{{ row.mentor_title }}</td>
          <td>{{ row.selected_count }} / {{ maxSlots }}</td>
          <td class="scoreboard__score">{{ row.total_score }}</td>
          <td>
            <span :class="['status', { done: row.completed, progress: !row.completed && row.selected_count > 0 }]">
              {{ row.completed ? '已完成' : row.selected_count > 0 ? '进行中' : '待开始' }}
            </span>
          </td>
        </tr>
      </tbody>
    </table>
  </section>
</template>

<script setup lang="ts">
import type { ScoreboardRow } from '@/types'

defineProps<{ rows: ScoreboardRow[]; maxSlots: number }>()
</script>

<style scoped>
.scoreboard {
  margin-top: 32px;
  background: #fff;
  border-radius: 20px;
  padding: 24px 28px;
  box-shadow: 0 20px 48px rgba(15, 23, 42, 0.08);
}

.scoreboard__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  color: #475569;
}

.scoreboard__header h3 {
  margin: 0;
  color: #1d4ed8;
}

.scoreboard__table {
  width: 100%;
  border-collapse: collapse;
}

.scoreboard__table th,
.scoreboard__table td {
  padding: 12px 16px;
  border-bottom: 1px solid rgba(148, 163, 184, 0.24);
  text-align: left;
  font-size: 14px;
}

.scoreboard__score {
  font-size: 18px;
  font-weight: 700;
  color: #0f172a;
}

.scoreboard__table thead th {
  background: rgba(37, 99, 235, 0.08);
  color: #1d4ed8;
}

.empty {
  text-align: center;
  color: #94a3b8;
}

.status {
  display: inline-flex;
  align-items: center;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  background: rgba(148, 163, 184, 0.18);
  color: #475569;
}

.status.done {
  background: rgba(34, 197, 94, 0.18);
  color: #15803d;
}

.status.progress {
  background: rgba(249, 115, 22, 0.18);
  color: #c2410c;
}
</style>
