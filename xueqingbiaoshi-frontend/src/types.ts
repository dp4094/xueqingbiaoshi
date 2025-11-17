export interface StudentDetailItem {
  key: string
  label: string
  value: string
  points?: number
  revealed?: boolean
  verdict?: 'correct' | 'incorrect' | null
}

export interface Student {
  id: string
  name: string
  avatar?: string
  photo_path?: string
  total_points?: number
  selected?: boolean
  political_status?: string
  grade_major?: string
  ethnicity?: string
  financial_status?: string
  scholarship?: string
  failed_courses?: string
  psychological_record?: string
  dorm?: string
  hometown?: string
  details?: StudentDetailItem[]
}

export interface Mentor {
  id: string
  name: string
  title: string
  description: string
  students: Student[]
  selected_student_ids: string[]
  selected_students: Student[]
  total_score: number
  completed: boolean
  remaining_slots: number
}

export interface ScoreboardRow {
  mentor_id: string
  mentor_name: string
  mentor_title: string
  selected_count: number
  total_score: number
  completed: boolean
}

export interface ScoringRule {
  label: string
  points: number
}

export interface AppSnapshot {
  mentors: Mentor[]
  scoreboard: ScoreboardRow[]
  scoring_rules: Record<string, ScoringRule>
  max_students_per_mentor: number
  exam: {
    active: boolean
    session_id: string | null
    teacher_name: string | null
    mode: string
    last_session_id: string | null
    last_total_score: number | null
  }
}

export interface StudentHistoryEntry {
  mentorId: string
  mentorName: string
  studentId: string
  alias: string
}

export interface DetailSlide {
  key: string
  label: string
  value: string
  judgeable: boolean
  verdict: 'correct' | 'incorrect' | null
  revealed: boolean
  points?: number
}

export interface StudentDetailState {
  mentorId: string | null
  mentorName: string
  studentId: string
  rawName: string
  alias: string
  photoUrl?: string | null
  slides: DetailSlide[]
  totalPoints: number
  index: number
  totalPages: number
}

export interface StudentReviewDetail {
  key: string
  label: string
  points: number
  verdict: boolean | null
}

export interface StudentReview {
  id: number
  mentor_id: string
  mentor_name: string
  student_id: string
  student_name: string
  total_score: number
  notes?: string | null
  reviewed_at: string
  details: StudentReviewDetail[]
  session_id?: string | null
}

export interface SelectStudentResponse {
  success: boolean
  error?: string
  mentor?: Mentor
  student?: Student
  mentor_completed?: boolean
  all_completed?: boolean
  scoreboard?: ScoreboardRow[]
}

export interface JudgeDetailResponse {
  success: boolean
  error?: string
  mentor?: Mentor
  scoreboard?: ScoreboardRow[]
}
