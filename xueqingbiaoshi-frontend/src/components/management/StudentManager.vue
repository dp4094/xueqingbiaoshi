<template>
  <section class="panel student-manager">
    <header class="panel__header">
      <div>
        <p class="eyebrow">学生档案</p>
        <h3>{{ mentorLabel }}</h3>
        <p>完整维护学生的政治面貌、民族、宿舍、照片等信息，支持即时新增、编辑、删除。</p>
      </div>
      <button class="ghost-btn" type="button" :disabled="disabled" @click="$emit('create')">新增学生</button>
    </header>

    <div class="student-table-wrapper" :class="{ 'student-table-wrapper--disabled': disabled }">
      <table class="student-table">
        <thead>
          <tr>
            <th class="avatar-col">照片</th>
            <th>姓名</th>
            <th>政治面貌</th>
            <th>年级/专业</th>
            <th>民族</th>
            <th>宿舍</th>
            <th>生源地</th>
            <th>家庭情况</th>
            <th>奖助学金</th>
            <th>挂科记录</th>
            <th>心理辅导</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="!students.length">
            <td colspan="12" class="empty">{{ tableEmptyText }}</td>
          </tr>
          <tr v-for="student in students" :key="student.id">
            <td>
              <div class="avatar-thumb" :class="{ 'avatar-thumb--empty': !student.avatar }">
                <img v-if="student.avatar" :src="student.avatar" alt="学生照片" />
                <span v-else>{{ maskName(student.name) }}</span>
              </div>
            </td>
            <td>{{ maskName(student.name) }}</td>
            <td>{{ student.political_status || '—' }}</td>
            <td>{{ student.grade_major || '—' }}</td>
            <td>{{ student.ethnicity || '—' }}</td>
            <td>{{ student.dorm || '—' }}</td>
            <td>{{ student.hometown || '—' }}</td>
            <td>{{ student.financial_status || '—' }}</td>
            <td>{{ student.scholarship || '—' }}</td>
            <td>{{ student.failed_courses || '—' }}</td>
            <td>{{ student.psychological_record || '—' }}</td>
            <td>
              <button class="text-btn" type="button" :disabled="disabled" @click="$emit('edit', student.id)">编辑</button>
              <button class="text-btn text-btn--danger" type="button" :disabled="disabled" @click="$emit('delete', student.id)">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <form class="student-form" @submit.prevent="$emit('submit')">
      <div class="student-form__heading">
        <h4>{{ disabled ? '请选择导师以编辑学生' : formTitle }}</h4>
        <span v-if="!disabled && formMode === 'edit' && studentForm.name">当前：{{ studentForm.name }}</span>
      </div>

      <div class="photo-field">
        <div class="photo-preview" :class="{ 'photo-preview--empty': !studentForm.photo_preview }">
          <img v-if="studentForm.photo_preview" :src="studentForm.photo_preview" alt="学生照片" />
          <span v-else>暂无照片</span>
        </div>
        <div class="photo-controls">
          <label class="file-btn">
            上传照片
            <input class="file-input" type="file" accept="image/*" :disabled="formDisabled" @change="handlePhotoSelect" />
          </label>
          <button
            class="text-btn text-btn--danger"
            type="button"
            :disabled="formDisabled || !hasPhoto"
            @click="emit('removePhoto')"
          >
            清除照片
          </button>
          <span class="photo-hint" v-if="photoUploading">正在读取照片...</span>
        </div>
        <label class="full-row">
          <span>照片路径（可选，可输入服务器可访问的文件路径或 URL）</span>
          <input
            v-model.trim="studentForm.photo_path"
            :disabled="formDisabled"
            placeholder="例如：photos/uploads/student_a.jpg 或 file:///D:/images/a.jpg"
          />
        </label>
      </div>

      <div class="form-grid">
        <label>
          <span>学生姓名</span>
          <input v-model.trim="studentForm.name" :disabled="formDisabled" placeholder="例如：王晓" required />
        </label>
        <label>
          <span>政治面貌</span>
          <input v-model.trim="studentForm.political_status" :disabled="formDisabled" placeholder="共青团员 / 中共党员" />
        </label>
        <label>
          <span>民族</span>
          <input v-model.trim="studentForm.ethnicity" :disabled="formDisabled" placeholder="汉族" />
        </label>
        <label>
          <span>年级/专业</span>
          <input v-model.trim="studentForm.grade_major" :disabled="formDisabled" placeholder="2022 级 计算机" />
        </label>
        <label>
          <span>宿舍</span>
          <input v-model.trim="studentForm.dorm" :disabled="formDisabled" placeholder="三号楼 512" />
        </label>
        <label>
          <span>生源地</span>
          <input v-model.trim="studentForm.hometown" :disabled="formDisabled" placeholder="山东青岛" />
        </label>
        <label>
          <span>家庭情况</span>
          <input v-model.trim="studentForm.financial_status" :disabled="formDisabled" placeholder="家庭经济困难 / 一般" />
        </label>
        <label>
          <span>奖助学金</span>
          <input v-model.trim="studentForm.scholarship" :disabled="formDisabled" placeholder="国家励志奖学金" />
        </label>
        <label>
          <span>挂科记录</span>
          <input v-model.trim="studentForm.failed_courses" :disabled="formDisabled" placeholder="高等数学补考通过" />
        </label>
        <label>
          <span>心理辅导记录</span>
          <input v-model.trim="studentForm.psychological_record" :disabled="formDisabled" placeholder="2024.03 咨询一次" />
        </label>
      </div>

      <div v-if="successMessage || errorMessage" :class="['form-banner', errorMessage ? 'form-banner--error' : 'form-banner--success']">
        {{ errorMessage || successMessage }}
      </div>

      <div class="student-form__actions">
        <button class="primary-btn" type="submit" :disabled="formDisabled">
          {{ formMode === 'edit' ? '保存学生信息' : '创建学生' }}
        </button>
        <button v-if="!disabled && formMode === 'edit'" class="ghost-btn" type="button" :disabled="busy" @click="$emit('create')">
          切换到新增
        </button>
      </div>
    </form>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Student } from '@/types'
import type { FormMode, StudentFormState } from '@/composables/useManagementPanel'

const props = defineProps<{
  students: Student[]
  mentorName: string
  disabled: boolean
  studentForm: StudentFormState
  formMode: FormMode
  busy: boolean
  successMessage: string | null
  errorMessage: string | null
  photoUploading: boolean
}>()

const emit = defineEmits<{
  (event: 'create'): void
  (event: 'edit', studentId: string): void
  (event: 'delete', studentId: string): void
  (event: 'submit'): void
  (event: 'selectPhoto', file: File | null): void
  (event: 'removePhoto'): void
}>()

const mentorLabel = computed(() => (props.mentorName ? `${props.mentorName} · 学生列表` : '尚未选择导师'))
const formTitle = computed(() => (props.formMode === 'edit' ? '编辑学生信息' : '新增学生'))
const formDisabled = computed(() => props.disabled || props.busy)
const tableEmptyText = computed(() => (props.disabled ? '请选择导师后再管理学生' : '暂无学生，点击右上角新增。'))
const hasPhoto = computed(() => Boolean(props.studentForm.photo_preview || props.studentForm.photo_path))

const maskName = (name?: string) => {
  if (!name) return '匿名同学'
  const trimmed = name.trim()
  if (!trimmed) return '匿名同学'
  return `${trimmed[0]}同学`
}

const handlePhotoSelect = (event: Event) => {
  const target = event.target as HTMLInputElement
  const file = target?.files?.[0] ?? null
  emit('selectPhoto', file)
  if (target) {
    target.value = ''
  }
}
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

.eyebrow {
  margin: 0;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: #f97316;
}

.ghost-btn {
  border: 1px solid rgba(249, 115, 22, 0.4);
  background: transparent;
  color: #ea580c;
  border-radius: 999px;
  padding: 8px 18px;
  font-weight: 600;
  cursor: pointer;
}

.ghost-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.student-table-wrapper {
  border-radius: 20px;
  border: 1px solid rgba(148, 163, 184, 0.2);
  overflow-x: auto;
}

.student-table-wrapper--disabled {
  opacity: 0.5;
}

.student-table {
  width: 100%;
  min-width: 1100px;
  border-collapse: collapse;
}

.student-table th,
.student-table td {
  padding: 12px 16px;
  text-align: left;
  border-bottom: 1px solid rgba(148, 163, 184, 0.24);
  font-size: 14px;
}

.student-table th {
  background: rgba(249, 115, 22, 0.08);
  color: #ea580c;
  font-weight: 600;
}

.avatar-col {
  width: 96px;
}

.avatar-thumb {
  width: 64px;
  height: 64px;
  border-radius: 16px;
  background: rgba(15, 23, 42, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  font-size: 14px;
  color: #475569;
  font-weight: 600;
}

.avatar-thumb--empty {
  border: 1px dashed rgba(148, 163, 184, 0.5);
}

.avatar-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.empty {
  text-align: center;
  color: #94a3b8;
  font-style: italic;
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

.student-form__heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.student-form__heading h4 {
  margin: 0;
}

.photo-field {
  display: grid;
  grid-template-columns: 160px 1fr;
  gap: 20px;
  align-items: center;
}

.photo-preview {
  width: 140px;
  height: 140px;
  border-radius: 24px;
  background: rgba(148, 163, 184, 0.16);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  font-size: 13px;
  color: #64748b;
}

.photo-preview--empty {
  border: 1px dashed rgba(148, 163, 184, 0.6);
}

.photo-preview img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.photo-controls {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
}

.file-btn {
  border-radius: 999px;
  padding: 8px 18px;
  border: 1px solid rgba(37, 99, 235, 0.4);
  color: #1d4ed8;
  font-weight: 600;
  cursor: pointer;
}

.file-input {
  display: none;
}

.photo-hint {
  font-size: 13px;
  color: #475569;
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

.full-row {
  grid-column: 1 / -1;
}

.form-grid input {
  border-radius: 16px;
  border: 1px solid rgba(148, 163, 184, 0.4);
  padding: 10px 14px;
  font-size: 14px;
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

.student-form__actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.primary-btn {
  border: none;
  background: linear-gradient(135deg, #f97316, #fb923c);
  color: #fff;
  border-radius: 999px;
  padding: 10px 26px;
  font-weight: 700;
  cursor: pointer;
}

.primary-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
