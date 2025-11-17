<template>
  <section class="panel mentor-manager">
    <header class="panel__header">
      <div>
        <p class="eyebrow">导师配置</p>
        <h3>导师信息管理</h3>
        <p>维护导师基本资料与参赛名额，支持快速切换与编辑。</p>
      </div>
      <button class="ghost-btn" type="button" @click="$emit('create')">新增导师</button>
    </header>

    <ul class="mentor-list">
      <li
        v-for="mentor in mentors"
        :key="mentor.id"
        :class="['mentor-card', { 'mentor-card--active': mentor.id === selectedMentorId }]"
        @click="$emit('select', mentor.id)"
      >
        <div class="mentor-card__heading">
          <div>
            <h4>{{ mentor.name }}</h4>
            <small>{{ mentor.title || '未填写职称' }}</small>
          </div>
          <span class="mentor-card__score">{{ mentor.total_score.toFixed(0) }} 分</span>
        </div>
        <p class="mentor-card__desc">{{ mentor.description || '暂无简介，点击编辑完善信息。' }}</p>
        <div class="mentor-card__meta">
          <span>已抽取：{{ mentor.selected_student_ids.length }}</span>
          <span>剩余名额：{{ mentor.remaining_slots }}</span>
        </div>
        <div class="mentor-card__actions">
          <button type="button" class="text-btn" @click.stop="$emit('edit', mentor.id)">编辑</button>
          <button type="button" class="text-btn text-btn--danger" @click.stop="$emit('delete', mentor.id)">删除</button>
        </div>
      </li>
      <li v-if="!mentors.length" class="mentor-card mentor-card--empty">暂无导师，请先创建。</li>
    </ul>

    <form class="mentor-form" @submit.prevent="$emit('submit')">
      <div class="mentor-form__heading">
        <h4>{{ formMode === 'edit' ? '编辑导师' : '新增导师' }}</h4>
        <span v-if="formMode === 'edit' && mentorForm.name">当前：{{ mentorForm.name }}</span>
      </div>
      <div class="form-grid">
        <label>
          <span>导师姓名</span>
          <input v-model.trim="mentorForm.name" :disabled="busy" placeholder="例如：东盘面" required />
        </label>
        <label>
          <span>职称/研究方向</span>
          <input v-model.trim="mentorForm.title" :disabled="busy" placeholder="教授 / 智能系统" required />
        </label>
        <label class="full-row">
          <span>导师简介</span>
          <textarea v-model.trim="mentorForm.description" :disabled="busy" rows="3" placeholder="补充擅长方向、获奖情况等"></textarea>
        </label>
      </div>
      <div v-if="successMessage || errorMessage" :class="['form-banner', errorMessage ? 'form-banner--error' : 'form-banner--success']">
        {{ errorMessage || successMessage }}
      </div>
      <div class="mentor-form__actions">
        <button class="primary-btn" type="submit" :disabled="busy">
          {{ formMode === 'edit' ? '保存修改' : '创建导师' }}
        </button>
        <button v-if="formMode === 'edit'" class="ghost-btn" type="button" :disabled="busy" @click="$emit('create')">
          切换到新增模式
        </button>
      </div>
    </form>
  </section>
</template>

<script setup lang="ts">
import type { Mentor } from '@/types'
import type { FormMode, MentorFormState } from '@/composables/useManagementPanel'

defineProps<{
  mentors: Mentor[]
  selectedMentorId: string | null
  mentorForm: MentorFormState
  formMode: FormMode
  busy: boolean
  successMessage: string | null
  errorMessage: string | null
}>()

defineEmits<{
  (event: 'select', mentorId: string): void
  (event: 'create'): void
  (event: 'edit', mentorId: string): void
  (event: 'delete', mentorId: string): void
  (event: 'submit'): void
}>()
</script>

<style scoped>
.panel {
  background: #fff;
  border-radius: 24px;
  padding: 28px 32px;
  box-shadow: 0 20px 48px rgba(15, 23, 42, 0.08);
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.panel__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.panel__header h3 {
  margin: 4px 0;
}

.eyebrow {
  margin: 0;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: #60a5fa;
}

.ghost-btn {
  border: 1px solid rgba(37, 99, 235, 0.4);
  background: transparent;
  color: #1d4ed8;
  border-radius: 999px;
  padding: 8px 18px;
  font-weight: 600;
  cursor: pointer;
}

.mentor-list {
  list-style: none;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
  margin: 0;
  padding: 0;
}

.mentor-card {
  border: 1px solid rgba(148, 163, 184, 0.3);
  border-radius: 20px;
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  cursor: pointer;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.mentor-card--active {
  border-color: #2563eb;
  box-shadow: 0 12px 24px rgba(37, 99, 235, 0.15);
}

.mentor-card--empty {
  text-align: center;
  color: #94a3b8;
  cursor: default;
}

.mentor-card__heading {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.mentor-card__heading h4 {
  margin: 0;
}

.mentor-card__heading small {
  color: #64748b;
}

.mentor-card__score {
  font-weight: 700;
  color: #0f172a;
}

.mentor-card__desc {
  margin: 0;
  color: #475569;
  min-height: 38px;
}

.mentor-card__meta {
  display: flex;
  gap: 12px;
  font-size: 13px;
  color: #1d4ed8;
}

.mentor-card__actions {
  display: flex;
  gap: 12px;
}

.text-btn {
  background: transparent;
  border: none;
  color: #2563eb;
  cursor: pointer;
  padding: 0;
  font-weight: 600;
}

.text-btn--danger {
  color: #dc2626;
}

.mentor-form__heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.mentor-form__heading h4 {
  margin: 0;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 18px;
}

.form-grid label {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 14px;
  color: #475569;
}

.form-grid input,
.form-grid textarea {
  border-radius: 16px;
  border: 1px solid rgba(148, 163, 184, 0.4);
  padding: 10px 14px;
  font-size: 14px;
}

.form-grid textarea {
  resize: vertical;
}

.full-row {
  grid-column: 1 / -1;
}

.form-banner {
  border-radius: 16px;
  padding: 10px 14px;
  font-size: 13px;
}

.form-banner--success {
  background: rgba(16, 185, 129, 0.12);
  color: #047857;
}

.form-banner--error {
  background: rgba(248, 113, 113, 0.15);
  color: #b91c1c;
}

.mentor-form__actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.primary-btn {
  border: none;
  background: linear-gradient(135deg, #2563eb, #3b82f6);
  color: #fff;
  border-radius: 999px;
  padding: 10px 26px;
  font-weight: 700;
  cursor: pointer;
}
</style>
