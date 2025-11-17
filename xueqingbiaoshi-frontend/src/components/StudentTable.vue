<template>
  <div class="table-wrapper">
    <table class="student-table">
      <thead>
        <tr>
          <th>候选学生</th>
          <th>所属导师</th>
          <th>政治面貌</th>
          <th>年级/专业</th>
          <th>民族</th>
          <th>家庭经济</th>
          <th>奖助情况</th>
          <th>挂科情况</th>
          <th>心理备注</th>
          <th>宿舍</th>
          <th>生源地</th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="!rows.length">
          <td colspan="11" class="empty">暂无学生数据</td>
        </tr>
        <tr v-for="row in rows" :key="`${row.mentor.id}-${row.student.id}`">
          <td>{{ maskName(row.student.name) }}</td>
          <td>{{ row.mentor.name }}</td>
          <td>{{ row.student.political_status || '—' }}</td>
          <td>{{ row.student.grade_major || '—' }}</td>
          <td>{{ row.student.ethnicity || '—' }}</td>
          <td>{{ row.student.financial_status || '—' }}</td>
          <td>{{ row.student.scholarship || '—' }}</td>
          <td>{{ row.student.failed_courses || '—' }}</td>
          <td>{{ row.student.psychological_record || '—' }}</td>
          <td>{{ row.student.dorm || '—' }}</td>
          <td>{{ row.student.hometown || '—' }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup lang="ts">
import type { Mentor, Student } from '@/types'

defineProps<{ rows: Array<{ mentor: Mentor; student: Student }> }>()

const maskName = (name?: string) => {
  if (!name) return '匿名同学'
  const trimmed = name.trim()
  if (!trimmed.length) return '匿名同学'
  const first = trimmed[0]
  return `${first}同学`
}
</script>

<style scoped>
.table-wrapper {
  margin-top: 24px;
  border-radius: 20px;
  background: #fff;
  box-shadow: 0 16px 36px rgba(15, 23, 42, 0.06);
  overflow-x: auto;
}

.student-table {
  width: 100%;
  min-width: 960px;
  border-collapse: collapse;
}

.student-table th,
.student-table td {
  padding: 12px 16px;
  text-align: left;
  border-bottom: 1px solid rgba(148, 163, 184, 0.24);
  font-size: 14px;
  color: #1f2937;
}

.student-table thead th {
  background: rgba(37, 99, 235, 0.08);
  color: #1d4ed8;
  font-weight: 600;
}

.empty {
  text-align: center;
  color: #94a3b8;
}
</style>
