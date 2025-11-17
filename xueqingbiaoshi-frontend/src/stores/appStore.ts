import { defineStore } from 'pinia'
import { appApi } from '@/services/api'
import type {
  AppSnapshot,
  DetailSlide,
  JudgeDetailResponse,
  Mentor,
  ScoreboardRow,
  ScoringRule,
  SelectStudentResponse,
  Student,
  StudentDetailState,
  StudentHistoryEntry,
  StudentReview
} from '@/types'

const CAROUSEL_FLASH_INTERVAL = 220
const DETAIL_CARDS_PER_PAGE = 3

interface CarouselState {
  mentorId: string | null
  index: number
  playing: boolean
}

interface DetailCacheEntry {
  students: Record<string, StudentDetailState>
  order: string[]
  current: string | null
}

interface RootState {
  mentors: Mentor[]
  scoreboard: ScoreboardRow[]
  scoringRules: Record<string, ScoringRule>
  maxStudentsPerMentor: number
  selectionStage: 'mentor' | 'scoring'
  carousel: CarouselState
  studentFilterMentorId: string
  historyView: { mentorId: string | null; page: number }
  history: StudentHistoryEntry[]
  detailCache: Record<string, DetailCacheEntry>
  selectedDetail: StudentDetailState | null
  studentReviews: Record<string, StudentReview[]>
}

export interface StudentProfilePayload {
  name: string
  political_status?: string
  grade_major?: string
  ethnicity?: string
  dorm?: string
  hometown?: string
  financial_status?: string
  scholarship?: string
  failed_courses?: string
  psychological_record?: string
  avatar_color?: string
  photo_path?: string
  photo_data?: string | null
  photo_filename?: string | null
  photo_remove?: boolean
}

interface MentorApiEnvelope {
  success: boolean
  error?: string
  mentor?: Mentor
  mentors?: Mentor[]
  scoreboard?: ScoreboardRow[]
}

const isMentorApiEnvelope = (value: unknown): value is MentorApiEnvelope =>
  Boolean(value && typeof value === 'object' && 'success' in (value as Record<string, unknown>))

let carouselTimer: ReturnType<typeof setInterval> | null = null

const toKey = (value: unknown): string => (value === undefined || value === null ? '' : String(value))

const anonymizeStudentLabel = (studentId: string, index: number): string => {
  const digits = studentId.replace(/\D+/g, '')
  const suffix = digits.slice(-4) || studentId.slice(-3) || String(index + 1).padStart(3, '0')
  return `Candidate-${suffix}`
}

const normaliseDetailValue = (value: unknown): string => {
  if (value === undefined || value === null) return '暂无信息'
  if (typeof value === 'string') {
    const trimmed = value.trim()
    return trimmed || '暂无信息'
  }
  return String(value)
}

const buildSlides = (student: Student, previousSlides: DetailSlide[] = []): DetailSlide[] => {
  const reconciled: DetailSlide[] = []
  if (Array.isArray(student.details) && student.details.length) {
    student.details.forEach((detail, idx) => {
      const key = detail.key || `detail_${idx}`
      const snapshot = previousSlides.find(item => item.key === key)
      const verdict = detail.verdict ?? snapshot?.verdict ?? null
      reconciled.push({
        key,
        label: detail.label || `信息 ${idx + 1}`,
        value: normaliseDetailValue(detail.value),
        judgeable: Boolean(detail.key),
        verdict,
        revealed: detail.revealed ?? snapshot?.revealed ?? verdict !== null,
        points: typeof detail.points === 'number' ? detail.points : snapshot?.points
      })
    })
  } else {
    const fallbackFields = [
      { key: 'political_status', label: '政治面貌' },
      { key: 'ethnicity', label: '民族' },
      { key: 'grade_major', label: '年级/专业' },
      { key: 'dorm', label: '宿舍' },
      { key: 'hometown', label: '生源地' },
      { key: 'financial_status', label: '家庭经济情况' },
      { key: 'scholarship', label: '奖助情况' },
      { key: 'failed_courses', label: '挂科情况' },
      { key: 'psychological_record', label: '心理档案情况' }
    ]
    const studentRecord = student as unknown as Record<string, unknown>
    fallbackFields.forEach(({ key, label }, idx) => {
      const value = normaliseDetailValue(studentRecord[key])
      if (value !== '暂无信息') {
        const fallbackKey = `fallback_${key}_${idx}`
        const snapshot = previousSlides.find(item => item.key === fallbackKey)
        reconciled.push({
          key: fallbackKey,
          label,
          value,
          judgeable: false,
          verdict: snapshot?.verdict ?? null,
          revealed: snapshot?.revealed ?? false,
          points: snapshot?.points
        })
      }
    })
  }
  return reconciled
}

const buildDetailState = (
  mentor: Mentor | null,
  student: Student,
  cacheEntry: DetailCacheEntry,
  previous: StudentDetailState | null
): StudentDetailState => {
  const mentorId = mentor ? mentor.id : null
  const mentorName = mentor ? mentor.name : ''
  const slides = buildSlides(student, previous?.slides ?? [])
  const totalPages = Math.max(1, Math.ceil(Math.max(slides.length, 1) / DETAIL_CARDS_PER_PAGE))
  const orderIndex = cacheEntry.order.indexOf(student.id)
  const alias = previous?.alias ?? anonymizeStudentLabel(student.id, orderIndex === -1 ? cacheEntry.order.length : orderIndex)
  const index = Math.min(previous?.index ?? 0, totalPages - 1)
  const photoUrl = student.avatar || null

  return {
    mentorId,
    mentorName,
    studentId: student.id,
    rawName: student.name,
    alias,
    photoUrl,
    slides,
    totalPoints: student.total_points ?? 0,
    index,
    totalPages
  }
}

const ensureCacheEntry = (store: RootState, mentorId: string | null): DetailCacheEntry => {
  const key = mentorId ?? '__unknown__'
  const existing = store.detailCache[key]
  if (existing) {
    if (!Array.isArray(existing.order)) existing.order = []
    if (!existing.students) existing.students = {}
    return existing
  }
  const created: DetailCacheEntry = { students: {}, order: [], current: null }
  store.detailCache[key] = created
  return created
}

const collectHistoryMentorIds = (state: RootState): string[] => {
  const ids = new Set<string>()
  state.mentors.forEach(mentor => {
    const cache = ensureCacheEntry(state, mentor.id)
    if (cache.order.length) ids.add(mentor.id)
  })
  Object.entries(state.detailCache).forEach(([key, entry]) => {
    if (entry.order.length && key !== '__unknown__') ids.add(key)
  })
  return Array.from(ids)
}

const computeHistoryEntries = (
  state: RootState,
  mentorId: string | null
): StudentHistoryEntry[] => {
  if (!mentorId) return []
  const cache = ensureCacheEntry(state, mentorId)
  const mentorName = state.mentors.find(item => item.id === mentorId)?.name ?? ''
  return cache.order
    .map(studentId => {
      const detail = cache.students[studentId]
      if (!detail) return null
      return {
        mentorId,
        mentorName,
        studentId,
        alias: detail.alias
      }
    })
    .filter((entry): entry is StudentHistoryEntry => Boolean(entry))
}

const uid = (prefix: string) => `${prefix}_${Math.random().toString(36).slice(2, 9)}`

const cloneStudent = (student: Student): Student => ({
  ...student,
  details: Array.isArray(student.details) ? student.details.map(detail => ({ ...detail })) : []
})

const createLocalMentor = (payload: Partial<Mentor>, maxSlots: number): Mentor => ({
  id: payload.id ?? uid('mentor'),
  name: payload.name?.trim() || '未命名导师',
  title: payload.title?.trim() || '未填写职称',
  description: payload.description ?? '',
  students: payload.students ? payload.students.map(cloneStudent) : [],
  selected_student_ids: payload.selected_student_ids ? [...payload.selected_student_ids] : [],
  selected_students: payload.selected_students ? payload.selected_students.map(cloneStudent) : [],
  total_score: payload.total_score ?? 0,
  completed: payload.completed ?? false,
  remaining_slots: payload.remaining_slots ?? maxSlots
})

const createLocalStudent = (payload: Partial<Student> & { photo_data?: string | null }): Student => ({
  id: payload.id ?? uid('student'),
  name: payload.name?.trim() || '未命名学生',
  political_status: payload.political_status ?? '',
  grade_major: payload.grade_major ?? '',
  ethnicity: payload.ethnicity ?? '',
  hometown: payload.hometown ?? '',
  dorm: payload.dorm ?? '',
  financial_status: payload.financial_status ?? '',
  scholarship: payload.scholarship ?? '',
  failed_courses: payload.failed_courses ?? '',
  psychological_record: payload.psychological_record ?? '',
  details: Array.isArray(payload.details) ? payload.details.map(detail => ({ ...detail })) : [],
  total_points: payload.total_points ?? 0,
  selected: payload.selected ?? false,
  avatar: payload.photo_data || payload.avatar,
  photo_path: payload.photo_path
})

const ensureMentorSlots = (mentor: Mentor, maxSlots: number) => {
  const limit = maxSlots || mentor.remaining_slots || 0
  mentor.remaining_slots = Math.max(0, limit - mentor.selected_student_ids.length)
  mentor.completed = limit > 0 ? mentor.selected_student_ids.length >= limit : mentor.completed
}

export const useAppStore = defineStore('app', {
  state: (): RootState => ({
    mentors: [],
    scoreboard: [],
    scoringRules: {},
    maxStudentsPerMentor: 0,
    selectionStage: 'mentor',
    carousel: { mentorId: null, index: 0, playing: false },
    studentFilterMentorId: 'all',
    historyView: { mentorId: null, page: 0 },
    history: [],
    detailCache: {},
    selectedDetail: null,
    studentReviews: {}
  }),
  getters: {
    currentMentor(state) {
      return state.mentors.find(mentor => mentor.id === state.carousel.mentorId) || null
    },
    eligibleStudents(): Student[] {
      const mentor = this.currentMentor
      if (!mentor) return []
      const selected = new Set((mentor.selected_student_ids || []).map(id => String(id)))
      return (mentor.students || []).filter(student => !selected.has(String(student.id)))
    },
    carouselStudents(): Student[] {
      return this.eligibleStudents
    },
    currentStudent(): Student | null {
      const students = this.carouselStudents
      if (!students.length) return null
      const index = Math.max(0, Math.min(this.carousel.index, students.length - 1))
      return students[index]
    },
    filteredStudents(state): Array<{ mentor: Mentor; student: Student }> {
      const result: Array<{ mentor: Mentor; student: Student }> = []
      const filterId = state.studentFilterMentorId
      state.mentors.forEach(mentor => {
        if (filterId !== 'all' && mentor.id !== filterId) return
        mentor.students.forEach(student => {
          result.push({ mentor, student })
        })
      })
      return result
    },
    historyMentorIds(state): string[] {
      return collectHistoryMentorIds(state)
    }
  },
  actions: {
    async loadInitialState() {
      let snapshot: AppSnapshot | undefined
      if (appApi) {
        snapshot = await appApi.get_initial_state()
      } else {
        snapshot = (await import('@/mocks/sampleSnapshot')).sampleSnapshot
      }
      this.mentors = snapshot.mentors || []
      this.scoreboard = snapshot.scoreboard || []
      this.scoringRules = snapshot.scoring_rules || {}
      this.maxStudentsPerMentor = snapshot.max_students_per_mentor || 0
      this.bootstrapHistoryFromMentors()
      this.ensureCarouselState()
      this.syncHistory()
    },
    async createMentorProfile(payload: { name: string; title: string; description?: string }) {
      const basePayload = {
        name: payload.name?.trim() || '',
        title: payload.title?.trim() || '',
        description: payload.description?.trim() || ''
      }
      try {
        let mentor: Mentor | undefined
        let scoreboardSynced = false
        if (appApi?.create_mentor) {
          const response = await appApi.create_mentor(basePayload)
          if (isMentorApiEnvelope(response)) {
            if (!response.success) {
              return { success: false, error: response.error || '新增导师失败' }
            }
            mentor = response.mentor as Mentor | undefined
            if (Array.isArray(response.scoreboard)) {
              this.scoreboard = response.scoreboard
              scoreboardSynced = true
            }
          } else {
            mentor = response as Mentor
          }
        }
        if (!mentor) {
          mentor = createLocalMentor(basePayload, this.maxStudentsPerMentor)
        }
        ensureMentorSlots(mentor, this.maxStudentsPerMentor)
        this.mentors.push(mentor)
        this.ensureCarouselState()
        if (!scoreboardSynced) {
          this.updateScoreboardFromMentors()
        }
        return { success: true, mentor }
      } catch (error) {
        return { success: false, error: (error as Error).message }
      }
    },
    async updateMentorProfile(
      mentorId: string,
      payload: { name?: string; title?: string; description?: string }
    ) {
      const mentor = this.mentors.find(item => item.id === mentorId)
      if (!mentor) return { success: false, error: '导师不存在' }
      try {
        let scoreboardSynced = false
        if (appApi?.update_mentor) {
          const response = await appApi.update_mentor(mentorId, payload)
          if (isMentorApiEnvelope(response)) {
            if (!response.success) {
              return { success: false, error: response.error || '更新失败' }
            }
            if (response.mentor) {
              Object.assign(mentor, response.mentor)
            }
            if (Array.isArray(response.scoreboard)) {
              this.scoreboard = response.scoreboard
              scoreboardSynced = true
            }
          } else {
            Object.assign(mentor, response as Mentor)
          }
        } else {
          mentor.name = payload.name?.trim() || mentor.name
          mentor.title = payload.title?.trim() || mentor.title
          mentor.description = payload.description ?? mentor.description
        }
        if (!scoreboardSynced) {
          this.updateScoreboardFromMentors()
        }
        return { success: true, mentor }
      } catch (error) {
        return { success: false, error: (error as Error).message }
      }
    },
    async deleteMentorProfile(mentorId: string) {
      const index = this.mentors.findIndex(item => item.id === mentorId)
      if (index === -1) return { success: false, error: '导师不存在' }
      try {
        if (appApi?.delete_mentor) {
          const response = await appApi.delete_mentor(mentorId)
          if (response?.success === false) {
            return { success: false, error: response.error || '删除失败' }
          }
        }
        this.mentors.splice(index, 1)
        delete this.detailCache[mentorId]
        if (this.carousel.mentorId === mentorId) {
          this.carousel.mentorId = null
          this.ensureCarouselState()
        }
        this.syncHistory()
        this.updateScoreboardFromMentors()
        return { success: true }
      } catch (error) {
        return { success: false, error: (error as Error).message }
      }
    },
    async createStudentProfile(
      mentorId: string,
      payload: StudentProfilePayload
    ) {
      const mentor = this.mentors.find(item => item.id === mentorId)
      if (!mentor) return { success: false, error: '导师不存在' }
      try {
        let student: Student | undefined
        if (appApi?.create_student) {
          student = (await appApi.create_student(mentorId, payload)) as Student
        }
        if (!student) {
          student = createLocalStudent(payload)
        }
        mentor.students.push(student)
        this.updateScoreboardFromMentors()
        return { success: true, student }
      } catch (error) {
        return { success: false, error: (error as Error).message }
      }
    },
    async updateStudentProfile(
      mentorId: string,
      studentId: string,
      payload: StudentProfilePayload
    ) {
      const mentor = this.mentors.find(item => item.id === mentorId)
      if (!mentor) return { success: false, error: '导师不存在' }
      const student = mentor.students.find(item => item.id === studentId)
      if (!student) return { success: false, error: '学生不存在' }
      try {
        if (appApi?.update_student) {
          const updated = (await appApi.update_student(mentorId, studentId, payload)) as Student
          Object.assign(student, updated)
        } else {
          Object.assign(student, payload)
          if (payload.photo_remove) {
            student.avatar = undefined
            student.photo_path = undefined
          } else if (payload.photo_data) {
            student.avatar = payload.photo_data
          }
          if (payload.photo_path !== undefined) {
            student.photo_path = payload.photo_path || undefined
          }
        }
        this.updateScoreboardFromMentors()
        return { success: true, student }
      } catch (error) {
        return { success: false, error: (error as Error).message }
      }
    },
    async deleteStudentProfile(mentorId: string, studentId: string) {
      const mentor = this.mentors.find(item => item.id === mentorId)
      if (!mentor) return { success: false, error: '导师不存在' }
      const index = mentor.students.findIndex(item => item.id === studentId)
      if (index === -1) return { success: false, error: '学生不存在' }
      try {
        if (appApi?.delete_student) {
          const response = await appApi.delete_student(mentorId, studentId)
          if (response?.success === false) {
            return { success: false, error: response.error || '删除失败' }
          }
        }
        mentor.students.splice(index, 1)
        mentor.selected_student_ids = mentor.selected_student_ids.filter(id => id !== studentId)
        mentor.selected_students = mentor.selected_students.filter(student => student.id !== studentId)
        ensureMentorSlots(mentor, this.maxStudentsPerMentor)
        this.updateScoreboardFromMentors()
        return { success: true }
      } catch (error) {
        return { success: false, error: (error as Error).message }
      }
    },
    bootstrapHistoryFromMentors() {
      this.mentors.forEach(mentor => {
        const cache = ensureCacheEntry(this.$state, mentor.id)
        mentor.selected_students.forEach(student => {
          if (!cache.order.includes(student.id)) {
            cache.order.push(student.id)
          }
          const previous = cache.students[student.id] ?? null
          cache.students[student.id] = buildDetailState(mentor, student, cache, previous)
        })
      })
    },
    ensureCarouselState() {
      if (!this.mentors.length) {
        this.carousel.mentorId = null
        this.carousel.index = 0
        this.stopCarouselAuto()
        return
      }
      if (!this.carousel.mentorId || !this.mentors.some(m => m.id === this.carousel.mentorId)) {
        this.carousel.mentorId = this.mentors[0].id
        this.carousel.index = 0
      }
      const students = this.carouselStudents
      if (!students.length) {
        this.carousel.index = 0
        this.stopCarouselAuto()
      } else if (this.carousel.index >= students.length) {
        this.carousel.index = 0
      }
    },
    setSelectionStage(stage: 'mentor' | 'scoring') {
      const next = stage === 'scoring' ? 'scoring' : 'mentor'
      if (this.selectionStage === next) return
      this.selectionStage = next
      if (next === 'mentor') {
        this.stopCarouselAuto()
        this.carousel.mentorId = null
        this.studentFilterMentorId = 'all'
        this.selectedDetail = null
      } else {
        this.ensureCarouselState()
      }
      this.syncHistory()
    },
    setCarouselMentor(mentorId: string | null) {
      this.carousel.mentorId = mentorId
      this.carousel.index = 0
      this.selectionStage = 'scoring'
      this.ensureCarouselState()
      this.syncHistory(mentorId || undefined)
      if (mentorId) {
        this.studentFilterMentorId = mentorId
      }
    },
    startCarouselAuto() {
      this.ensureCarouselState()
      const students = this.carouselStudents
      if (!students.length) {
        return { success: false, message: '当前导师已无可抽取的学生' }
      }
      if (this.carousel.playing) {
        return { success: true }
      }
      this.carousel.playing = true
      if (carouselTimer !== null) {
        clearInterval(carouselTimer)
      }
      const tick = () => {
        const pool = this.carouselStudents
        if (!pool.length) {
          this.stopCarouselAuto()
          return
        }
        this.carousel.index = Math.floor(Math.random() * pool.length)
      }
      tick()
      const schedule =
        typeof window === 'undefined'
          ? setInterval
          : window.setInterval.bind(window)
      carouselTimer = schedule(tick, CAROUSEL_FLASH_INTERVAL) as ReturnType<typeof setInterval>
      return { success: true }
    },
    stopCarouselAuto() {
      if (carouselTimer !== null) {
        clearInterval(carouselTimer)
        carouselTimer = null
      }
      this.carousel.playing = false
    },
    moveCarousel(step: number) {
      const students = this.carouselStudents
      if (!students.length) {
        this.carousel.index = 0
        return
      }
      const length = students.length
      this.carousel.index = (this.carousel.index + step + length) % length
    },
    async selectCurrentStudent(): Promise<{ success: boolean; error?: string }> {
      const mentor = this.currentMentor
      const student = this.currentStudent
      if (!mentor || !student) {
        return { success: false, error: '暂无候选学生' }
      }
      if ((mentor.selected_student_ids || []).includes(student.id)) {
        return { success: false, error: '该学生已被选择' }
      }

      let response: SelectStudentResponse | undefined
      if (appApi) {
        response = await appApi.select_student(mentor.id, student.id)
        if (!response.success) {
          return { success: false, error: response.error || '抽取学生失败' }
        }
        if (response.mentor) {
          this.replaceMentor(response.mentor)
        }
        if (response.scoreboard) {
          this.scoreboard = response.scoreboard
        }
        const updatedMentor = this.mentors.find(item => item.id === mentor.id) || mentor
        const returnedStudent = response.student || student
        this.cacheStudentDetail(updatedMentor, returnedStudent, { setCurrent: true })
      } else {
        this.markStudentSelectedLocally(mentor.id, student.id)
        const updatedMentor = this.mentors.find(item => item.id === mentor.id) || mentor
        this.cacheStudentDetail(updatedMentor, student, { setCurrent: true })
        this.updateScoreboardFromMentors()
      }

      this.stopCarouselAuto()
      this.syncHistory(mentor.id)
      return { success: true }
    },
    replaceMentor(updated: Mentor) {
      this.mentors = this.mentors.map(mentor => (mentor.id === updated.id ? updated : mentor))
    },
    cacheStudentDetail(mentor: Mentor, student: Student, options: { setCurrent?: boolean } = {}) {
      const cache = ensureCacheEntry(this.$state, mentor.id)
      if (!cache.order.includes(student.id)) {
        cache.order.push(student.id)
      }
      const previous = cache.students[student.id] ?? null
      const detail = buildDetailState(mentor, student, cache, previous)
      cache.students[student.id] = detail
      if (options.setCurrent) {
        cache.current = student.id
        this.selectedDetail = detail
      }
    },
    syncHistory(preferredMentorId?: string) {
      const ids = collectHistoryMentorIds(this.$state)
      const mentorId = preferredMentorId || this.historyView.mentorId || ids[0] || null
      if (mentorId && !ids.includes(mentorId)) {
        this.historyView.mentorId = ids[0] || null
      } else {
        this.historyView.mentorId = mentorId
      }
      const effectiveId = this.historyView.mentorId
      this.history = computeHistoryEntries(this.$state, effectiveId)
      if (effectiveId) {
        const cache = ensureCacheEntry(this.$state, effectiveId)
        const currentId = cache.current || cache.order[cache.order.length - 1]
        if (currentId) {
          const detail = cache.students[currentId]
          if (detail) {
            this.selectedDetail = detail
            cache.current = currentId
          }
        }
      }
    },
    setHistoryMentor(mentorId: string) {
      if (this.historyView.mentorId === mentorId) return
      this.historyView.mentorId = mentorId
      this.syncHistory(mentorId)
    },
    showHistoryStudent(mentorId: string, studentId: string) {
      const cache = ensureCacheEntry(this.$state, mentorId)
      const detail = cache.students[studentId]
      if (!detail) return
      cache.current = studentId
      this.selectedDetail = detail
    },
    setStudentFilterMentorId(mentorId: string) {
      this.studentFilterMentorId = mentorId || 'all'
    },
    setDetailPage(pageIndex: number) {
      if (!this.selectedDetail) return
      const nextIndex = Math.max(0, Math.min(pageIndex, this.selectedDetail.totalPages - 1))
      this.selectedDetail = { ...this.selectedDetail, index: nextIndex }
      const cache = ensureCacheEntry(this.$state, this.selectedDetail.mentorId)
      if (this.selectedDetail) {
        cache.students[this.selectedDetail.studentId] = this.selectedDetail
      }
    },
    async judgeDetail(slideKey: string, verdict: boolean): Promise<{ success: boolean; error?: string }> {
      if (!this.selectedDetail) {
        return { success: false, error: '暂无候选学生' }
      }
      const mentorId = this.selectedDetail.mentorId
      const studentId = this.selectedDetail.studentId
      if (!mentorId) {
        return { success: false, error: '缺少导师信息' }
      }

      let response: JudgeDetailResponse | undefined
      if (appApi) {
        response = await appApi.judge_detail(mentorId, studentId, slideKey, verdict)
        if (!response.success) {
          return { success: false, error: response.error || '提交判定失败' }
        }
        if (response.mentor) {
          this.replaceMentor(response.mentor)
        }
        if (response.scoreboard) {
          this.scoreboard = response.scoreboard
        }
        const mentor = this.mentors.find(item => item.id === mentorId) || null
        if (mentor) {
          const student = mentor.students.find(item => item.id === studentId)
          if (student) {
            this.cacheStudentDetail(mentor, student, { setCurrent: true })
          }
        }
      } else {
        this.applyVerdictLocally(mentorId, studentId, slideKey, verdict)
        this.updateScoreboardFromMentors()
      }
      this.syncHistory(mentorId)
      return { success: true }
    },
    async recordStudentReview(notes?: string): Promise<{ success: boolean; error?: string }> {
      if (!this.selectedDetail || !this.selectedDetail.mentorId) {
        return { success: false, error: '暂无候选学生' }
      }
      const payload = {
        mentor_id: this.selectedDetail.mentorId,
        student_id: this.selectedDetail.studentId,
        notes: notes?.trim() || undefined
      }
      try {
        if (appApi?.record_student_review) {
          const response = await appApi.record_student_review(payload)
          if (!response?.success) {
            return { success: false, error: response?.error || '记录失败' }
          }
          if (Array.isArray(response.reviews)) {
            this.studentReviews[payload.mentor_id] = response.reviews
          }
        }
        return { success: true }
      } catch (error) {
        return { success: false, error: (error as Error).message }
      }
    },
    async loadMentorReviews(mentorId: string): Promise<{ success: boolean; error?: string }> {
      if (!mentorId) {
        return { success: false, error: '导师不存在' }
      }
      if (!appApi?.list_student_reviews) {
        this.studentReviews[mentorId] = this.studentReviews[mentorId] || []
        return { success: true }
      }
      try {
        const response = await appApi.list_student_reviews(mentorId)
        if (!response?.success) {
          return { success: false, error: response?.error || '加载记录失败' }
        }
        this.studentReviews[mentorId] = response.reviews || []
        return { success: true }
      } catch (error) {
        return { success: false, error: (error as Error).message }
      }
    },
    async deleteStudentReview(
      mentorId: string,
      reviewId: number
    ): Promise<{ success: boolean; error?: string }> {
      if (!mentorId) {
        return { success: false, error: '导师不存在' }
      }
      if (!appApi?.delete_student_review) {
        this.studentReviews[mentorId] = (this.studentReviews[mentorId] || []).filter(
          entry => entry.id !== reviewId
        )
        return { success: true }
      }
      try {
        const response = await appApi.delete_student_review(reviewId, mentorId)
        if (!response?.success) {
          return { success: false, error: response?.error || '删除失败' }
        }
        this.studentReviews[mentorId] = response.reviews || []
        return { success: true }
      } catch (error) {
        return { success: false, error: (error as Error).message }
      }
    },
    applyVerdictLocally(mentorId: string, studentId: string, slideKey: string, verdict: boolean) {
      const mentor = this.mentors.find(item => item.id === mentorId)
      if (!mentor) return
      const student = mentor.students.find(item => item.id === studentId)
      if (!student) return
      if (Array.isArray(student.details)) {
        student.details = student.details.map(detail =>
          detail.key === slideKey
            ? { ...detail, verdict: verdict ? 'correct' : 'incorrect', revealed: true }
            : detail
        )
      }
      this.cacheStudentDetail(mentor, student, { setCurrent: true })
    },
    markStudentSelectedLocally(mentorId: string, studentId: string) {
      const mentor = this.mentors.find(item => item.id === mentorId)
      if (!mentor) return
      if (!mentor.selected_student_ids.includes(studentId)) {
        mentor.selected_student_ids.push(studentId)
      }
      const student = mentor.students.find(item => item.id === studentId)
      if (student) {
        student.selected = true
        if (!mentor.selected_students.some(s => s.id === student.id)) {
          mentor.selected_students.push(student)
        }
      }
      mentor.completed = mentor.selected_student_ids.length >= this.maxStudentsPerMentor
      mentor.remaining_slots = Math.max(0, this.maxStudentsPerMentor - mentor.selected_student_ids.length)
      mentor.total_score = mentor.selected_students.reduce((sum, item) => sum + (item.total_points || 0), 0)
    },
    updateScoreboardFromMentors() {
      this.scoreboard = this.mentors
        .map(mentor => ({
          mentor_id: mentor.id,
          mentor_name: mentor.name,
          mentor_title: mentor.title,
          selected_count: mentor.selected_student_ids.length,
          total_score: mentor.total_score,
          completed: mentor.completed
        }))
        .sort((a, b) => b.total_score - a.total_score)
    }
  }
})
