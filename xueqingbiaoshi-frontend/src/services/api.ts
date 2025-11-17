/* eslint-disable @typescript-eslint/no-explicit-any */
import type {
  AppSnapshot,
  JudgeDetailResponse,
  Mentor,
  ScoreboardRow,
  SelectStudentResponse,
  Student,
  StudentReview
} from '@/types'
import { sampleSnapshot } from '@/mocks/sampleSnapshot'

export interface AppApi {
  get_initial_state: () => Promise<AppSnapshot>
  select_student: (mentorId: string, studentId: string) => Promise<SelectStudentResponse>
  judge_detail: (mentorId: string, studentId: string, detailKey: string, verdict: boolean) => Promise<JudgeDetailResponse>
  reset_mentor?: (mentorId: string) => Promise<{ success: boolean; error?: string; mentor?: Mentor; scoreboard?: ScoreboardRow[] }>
  create_mentor?: (payload: Record<string, any>) => Promise<any>
  update_mentor?: (mentorId: string, payload: Record<string, any>) => Promise<any>
  delete_mentor?: (mentorId: string) => Promise<any>
  create_student?: (mentorId: string, payload: Record<string, any>) => Promise<any>
  update_student?: (mentorId: string, studentId: string, payload: Record<string, any>) => Promise<any>
  delete_student?: (mentorId: string, studentId: string) => Promise<any>
  record_student_review?: (payload: {
    mentor_id: string
    student_id: string
    notes?: string
  }) => Promise<{ success: boolean; error?: string; reviews?: StudentReview[] }>
  list_student_reviews?: (mentorId?: string) => Promise<{ success: boolean; error?: string; reviews?: StudentReview[] }>
  delete_student_review?: (
    reviewId: number,
    mentorId?: string
  ) => Promise<{ success: boolean; error?: string; reviews?: StudentReview[] }>
}

function getBridge(): AppApi | undefined {
  if (typeof window === 'undefined') return undefined
  const bridge = (window as typeof window & { pywebview?: { api?: AppApi } }).pywebview
  return bridge?.api
}

const clone = <T>(value: T): T => JSON.parse(JSON.stringify(value))

const createScoreboard = (mentors: Mentor[]): ScoreboardRow[] =>
  mentors
    .map(mentor => ({
      mentor_id: mentor.id,
      mentor_name: mentor.name,
      mentor_title: mentor.title,
      selected_count: mentor.selected_student_ids.length,
      total_score: mentor.total_score,
      completed: mentor.completed
    }))
    .sort((a, b) => b.total_score - a.total_score)

const createMockApi = (): AppApi => {
  const db: AppSnapshot = clone(sampleSnapshot)
  db.scoreboard = createScoreboard(db.mentors)
  const reviewLog: StudentReview[] = []
  let reviewSeq = 1

  const delay = async <T>(value: T, ms = 320): Promise<T> =>
    new Promise(resolve => setTimeout(() => resolve(clone(value)), ms))

  const findMentor = (mentorId: string): Mentor => {
    const mentor = db.mentors.find(item => item.id === mentorId)
    if (!mentor) {
      throw new Error('未找到导师')
    }
    return mentor
  }

  const findStudent = (mentor: Mentor, studentId: string): Student => {
    const student = mentor.students.find(item => item.id === studentId)
    if (!student) {
      throw new Error('未找到学生')
    }
    return student
  }

  const touchScoreboard = () => {
    db.scoreboard = createScoreboard(db.mentors)
  }

  const ensureSlots = (mentor: Mentor) => {
    mentor.remaining_slots = Math.max(
      0,
      (db.max_students_per_mentor || mentor.remaining_slots || 0) - mentor.selected_student_ids.length
    )
    mentor.completed = mentor.selected_student_ids.length >= (db.max_students_per_mentor || 0)
  }

  return {
    async get_initial_state() {
      return delay(db)
    },
    async select_student(mentorId, studentId) {
      try {
        const mentor = findMentor(mentorId)
        const student = findStudent(mentor, studentId)
        if (!mentor.selected_student_ids.includes(student.id)) {
          mentor.selected_student_ids.push(student.id)
        }
        student.selected = true
        if (!mentor.selected_students.some(item => item.id === student.id)) {
          mentor.selected_students.push(student)
        }
        mentor.total_score = mentor.selected_students.reduce((sum, item) => sum + (item.total_points || 0), 0)
        ensureSlots(mentor)
        touchScoreboard()
        return delay<SelectStudentResponse>({
          success: true,
          mentor,
          student,
          scoreboard: db.scoreboard
        })
      } catch (error) {
        return delay({ success: false, error: (error as Error).message })
      }
    },
    async judge_detail(mentorId, studentId, detailKey, verdict) {
      try {
        const mentor = findMentor(mentorId)
        const student = findStudent(mentor, studentId)
        const value = verdict ? 'correct' : 'incorrect'
        let updated = false
        if (Array.isArray(student.details)) {
          student.details = student.details.map(detail =>
            detail.key === detailKey
              ? { ...detail, verdict: value, revealed: true }
              : detail
          )
          updated = student.details.some(detail => detail.key === detailKey)
        }
        if (!updated) {
          student.details = student.details || []
          student.details.push({
            key: detailKey,
            label: detailKey,
            value: '',
            verdict: value,
            revealed: true
          })
        }
        touchScoreboard()
        return delay<JudgeDetailResponse>({
          success: true,
          mentor,
          scoreboard: db.scoreboard
        })
      } catch (error) {
        return delay({ success: false, error: (error as Error).message })
      }
    },
    async reset_mentor(mentorId) {
      try {
        const mentor = findMentor(mentorId)
        mentor.selected_student_ids = []
        mentor.selected_students = []
        mentor.total_score = 0
        mentor.completed = false
        mentor.students.forEach(student => (student.selected = false))
        ensureSlots(mentor)
        touchScoreboard()
        return delay({
          success: true,
          mentor,
          scoreboard: db.scoreboard
        })
      } catch (error) {
        return delay({ success: false, error: (error as Error).message })
      }
    },
    async create_mentor(payload) {
      const id = `mentor_${Date.now()}`
      const mentor: Mentor = {
        id,
        name: payload.name ?? '未命名导师',
        title: payload.title ?? '未填写职称',
        description: payload.description ?? '',
        students: [],
        selected_student_ids: [],
        selected_students: [],
        total_score: 0,
        completed: false,
        remaining_slots: db.max_students_per_mentor
      }
      db.mentors.push(mentor)
      touchScoreboard()
      return delay(mentor)
    },
    async update_mentor(mentorId, payload) {
      const mentor = findMentor(mentorId)
      mentor.name = payload.name ?? mentor.name
      mentor.title = payload.title ?? mentor.title
      mentor.description = payload.description ?? mentor.description
      touchScoreboard()
      return delay(mentor)
    },
    async delete_mentor(mentorId) {
      const index = db.mentors.findIndex(item => item.id === mentorId)
      if (index === -1) {
        return delay({ success: false, error: '未找到导师' })
      }
      db.mentors.splice(index, 1)
      touchScoreboard()
      return delay({ success: true, scoreboard: db.scoreboard })
    },
    async create_student(mentorId, payload) {
      const mentor = findMentor(mentorId)
      const id = `student_${Date.now()}`
      const student: Student = {
        id,
        name: payload.name ?? '未命名学生',
        political_status: payload.political_status ?? '',
        grade_major: payload.grade_major ?? '',
        ethnicity: payload.ethnicity ?? '',
        hometown: payload.hometown ?? '',
        dorm: payload.dorm ?? '',
        financial_status: payload.financial_status ?? '',
        scholarship: payload.scholarship ?? '',
        failed_courses: payload.failed_courses ?? '',
        psychological_record: payload.psychological_record ?? '',
        details: [],
        selected: false,
        total_points: payload.total_points ?? 0,
        photo_path: payload.photo_path ?? '',
        avatar: payload.photo_data || payload.avatar
      }
      mentor.students.push(student)
      return delay(student)
    },
    async update_student(mentorId, studentId, payload) {
      const mentor = findMentor(mentorId)
      const student = findStudent(mentor, studentId)
      Object.assign(student, payload)
      if (payload.photo_remove) {
        student.avatar = undefined
        student.photo_path = ''
      } else if (payload.photo_data) {
        student.avatar = payload.photo_data
      }
      if (payload.photo_path !== undefined) {
        student.photo_path = payload.photo_path || ''
      }
      return delay(student)
    },
    async delete_student(mentorId, studentId) {
      const mentor = findMentor(mentorId)
      const index = mentor.students.findIndex(student => student.id === studentId)
      if (index === -1) {
        return delay({ success: false, error: '未找到学生' })
      }
      mentor.students.splice(index, 1)
      mentor.selected_student_ids = mentor.selected_student_ids.filter(id => id !== studentId)
      mentor.selected_students = mentor.selected_students.filter(student => student.id !== studentId)
      ensureSlots(mentor)
      touchScoreboard()
      return delay({ success: true, mentor, scoreboard: db.scoreboard })
    },
    async record_student_review(payload) {
      try {
        const mentor = findMentor(payload.mentor_id)
        const student = findStudent(mentor, payload.student_id)
        const details = Object.entries(db.scoring_rules).map(([key, rule]) => ({
          key,
          label: rule.label,
          points: rule.points,
          verdict: null
        }))
        const entry: StudentReview = {
          id: reviewSeq++,
          mentor_id: mentor.id,
          mentor_name: mentor.name,
          student_id: student.id,
          student_name: student.name,
          total_score: 0,
          notes: payload.notes || '',
          reviewed_at: new Date().toISOString(),
          details,
          session_id: null
        }
        reviewLog.unshift(entry)
        const reviews = reviewLog.filter(item => item.mentor_id === mentor.id)
        return delay({ success: true, reviews })
      } catch (error) {
        return delay({ success: false, error: (error as Error).message })
      }
    },
    async list_student_reviews(mentorId) {
      try {
        const reviews = mentorId ? reviewLog.filter(item => item.mentor_id === mentorId) : [...reviewLog]
        return delay({ success: true, reviews })
      } catch (error) {
        return delay({ success: false, error: (error as Error).message })
      }
    },
    async delete_student_review(reviewId, mentorId) {
      const index = reviewLog.findIndex(entry => entry.id === reviewId)
      if (index === -1) {
        return delay({ success: false, error: '未找到记录' })
      }
      reviewLog.splice(index, 1)
      const reviews = mentorId ? reviewLog.filter(item => item.mentor_id === mentorId) : [...reviewLog]
      return delay({ success: true, reviews })
    }
  }
}

const bridgeApi = getBridge()
export const appApi = bridgeApi ?? createMockApi()
export const hasBridge = Boolean(bridgeApi)
