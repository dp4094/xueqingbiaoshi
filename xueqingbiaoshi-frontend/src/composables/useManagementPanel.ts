import { computed, reactive, ref, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { useAppStore } from '@/stores/appStore'
import type { StudentProfilePayload } from '@/stores/appStore'
import type { Mentor, Student } from '@/types'

export type FormMode = 'create' | 'edit'

export interface MentorFormState {
  id: string | null
  name: string
  title: string
  description: string
}

export interface StudentFormState {
  id: string | null
  name: string
  political_status: string
  grade_major: string
  ethnicity: string
  hometown: string
  dorm: string
  financial_status: string
  scholarship: string
  failed_courses: string
  psychological_record: string
  photo_path: string
  photo_data: string | null
  photo_filename: string | null
  photo_preview: string | null
  photo_remove: boolean
}

const createMentorForm = (mentor?: Mentor): MentorFormState => ({
  id: mentor?.id ?? null,
  name: mentor?.name ?? '',
  title: mentor?.title ?? '',
  description: mentor?.description ?? ''
})

const createStudentForm = (student?: Student): StudentFormState => ({
  id: student?.id ?? null,
  name: student?.name ?? '',
  political_status: student?.political_status ?? '',
  grade_major: student?.grade_major ?? '',
  ethnicity: student?.ethnicity ?? '',
  hometown: student?.hometown ?? '',
  dorm: student?.dorm ?? '',
  financial_status: student?.financial_status ?? '',
  scholarship: student?.scholarship ?? '',
  failed_courses: student?.failed_courses ?? '',
  psychological_record: student?.psychological_record ?? '',
  photo_path: student?.photo_path ?? '',
  photo_data: null,
  photo_filename: null,
  photo_preview: student?.avatar ?? null,
  photo_remove: false
})

const assignMentorForm = (target: MentorFormState, mentor?: Mentor) => {
  const next = createMentorForm(mentor)
  Object.assign(target, next)
}

const assignStudentForm = (target: StudentFormState, student?: Student) => {
  const next = createStudentForm(student)
  Object.assign(target, next)
}

const flashMessage = (setter: (message: string | null) => void, message: string | null, timeoutMs = 2600) => {
  setter(message)
  if (!message) return
  const timer = typeof window === 'undefined' ? setTimeout : window.setTimeout
  timer(() => setter(null), timeoutMs)
}

const readFileAsDataUrl = (file: File): Promise<string> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(String(reader.result))
    reader.onerror = () => reject(reader.error || new Error('failed to read file'))
    reader.readAsDataURL(file)
  })
}

export const useManagementPanel = () => {
  const store = useAppStore()
  const { mentors } = storeToRefs(store)

  const selectedMentorId = ref<string | null>(null)

  const mentorForm = reactive(createMentorForm())
  const mentorFormMode = ref<FormMode>('create')
  const mentorBusy = ref(false)
  const mentorSuccess = ref<string | null>(null)
  const mentorError = ref<string | null>(null)

  const studentForm = reactive(createStudentForm())
  const studentFormMode = ref<FormMode>('create')
  const studentBusy = ref(false)
  const studentSuccess = ref<string | null>(null)
  const studentError = ref<string | null>(null)
  const studentPhotoUploading = ref(false)

  const selectedMentor = computed(() => mentors.value.find(mentor => mentor.id === selectedMentorId.value) ?? null)
  const studentsForMentor = computed(() => selectedMentor.value?.students ?? [])
  const mentorCount = computed(() => mentors.value.length)

  const ensureMentorSelection = () => {
    if (!mentors.value.length) {
      selectedMentorId.value = null
      return
    }
    if (!selectedMentorId.value || !mentors.value.some(mentor => mentor.id === selectedMentorId.value)) {
      selectedMentorId.value = mentors.value[0].id
    }
  }

  watch(mentors, ensureMentorSelection, { immediate: true })

  watch(
    () => selectedMentorId.value,
    () => {
      studentPhotoUploading.value = false
      if (!selectedMentor.value) {
        assignStudentForm(studentForm)
        studentFormMode.value = 'create'
      } else if (studentFormMode.value === 'edit') {
        const match = selectedMentor.value.students.find(student => student.id === studentForm.id)
        if (!match) {
          assignStudentForm(studentForm)
          studentFormMode.value = 'create'
        }
      }
    }
  )

  watch(
    () => studentForm.photo_path,
    value => {
      if (value && studentForm.photo_remove) {
        studentForm.photo_remove = false
      }
    }
  )

  const selectMentor = (mentorId: string) => {
    if (selectedMentorId.value === mentorId) return
    selectedMentorId.value = mentorId
  }

  const startCreateMentor = () => {
    mentorFormMode.value = 'create'
    assignMentorForm(mentorForm)
  }

  const startEditMentor = (mentorId: string) => {
    const mentor = mentors.value.find(item => item.id === mentorId)
    if (!mentor) return
    mentorFormMode.value = 'edit'
    assignMentorForm(mentorForm, mentor)
  }

  const submitMentor = async () => {
    mentorBusy.value = true
    mentorError.value = null
    mentorSuccess.value = null
    try {
      if (mentorFormMode.value === 'edit' && mentorForm.id) {
        const result = await store.updateMentorProfile(mentorForm.id, {
          name: mentorForm.name,
          title: mentorForm.title,
          description: mentorForm.description
        })
        if (!result.success) {
          throw new Error(result.error || '更新失败')
        }
        flashMessage(value => (mentorSuccess.value = value), '导师信息已更新')
      } else {
        const result = await store.createMentorProfile({
          name: mentorForm.name,
          title: mentorForm.title,
          description: mentorForm.description
        })
        if (!result.success || !result.mentor) {
          throw new Error(result.error || '导师创建失败')
        }
        selectedMentorId.value = result.mentor.id
        mentorFormMode.value = 'edit'
        assignMentorForm(mentorForm, result.mentor)
        flashMessage(value => (mentorSuccess.value = value), '成功新增导师')
      }
    } catch (error) {
      mentorError.value = (error as Error).message
    } finally {
      mentorBusy.value = false
    }
  }

  const deleteMentor = async (mentorId: string) => {
    mentorBusy.value = true
    mentorError.value = null
    mentorSuccess.value = null
    try {
      const result = await store.deleteMentorProfile(mentorId)
      if (!result.success) {
        throw new Error(result.error || '删除失败')
      }
      if (selectedMentorId.value === mentorId) {
        ensureMentorSelection()
        if (!selectedMentor.value) {
          startCreateMentor()
          assignStudentForm(studentForm)
          studentFormMode.value = 'create'
        }
      }
      flashMessage(value => (mentorSuccess.value = value), '导师已删除')
    } catch (error) {
      mentorError.value = (error as Error).message
    } finally {
      mentorBusy.value = false
    }
  }

  const startCreateStudent = () => {
    studentFormMode.value = 'create'
    assignStudentForm(studentForm)
    studentPhotoUploading.value = false
  }

  const startEditStudent = (studentId: string) => {
    const student = studentsForMentor.value.find(item => item.id === studentId)
    if (!student) return
    studentFormMode.value = 'edit'
    assignStudentForm(studentForm, student)
  }

  const selectStudentPhotoFile = async (file: File | null) => {
    if (!file) return
    if (typeof File === 'undefined' || !(file instanceof File)) return
    studentPhotoUploading.value = true
    studentError.value = null
    try {
      const dataUrl = await readFileAsDataUrl(file)
      studentForm.photo_data = dataUrl
      studentForm.photo_filename = file.name
      studentForm.photo_preview = dataUrl
      studentForm.photo_remove = false
    } catch (error) {
      studentError.value = (error as Error).message || '读取照片失败'
    } finally {
      studentPhotoUploading.value = false
    }
  }

  const removeStudentPhoto = () => {
    studentForm.photo_data = null
    studentForm.photo_filename = null
    studentForm.photo_preview = null
    studentForm.photo_path = ''
    studentForm.photo_remove = true
    studentPhotoUploading.value = false
  }

  const resetStudentPhotoDraft = () => {
    studentForm.photo_data = null
    studentForm.photo_filename = null
    studentForm.photo_remove = false
  }

const mapStudentFormToPayload = (): StudentProfilePayload => {
  const trimmedPhotoPath = studentForm.photo_path.trim()
  const payload: StudentProfilePayload = {
    name: studentForm.name,
    political_status: studentForm.political_status,
    grade_major: studentForm.grade_major,
    ethnicity: studentForm.ethnicity,
    hometown: studentForm.hometown,
    dorm: studentForm.dorm,
    financial_status: studentForm.financial_status,
    scholarship: studentForm.scholarship,
    failed_courses: studentForm.failed_courses,
    psychological_record: studentForm.psychological_record
  }
  if (trimmedPhotoPath) {
    payload.photo_path = trimmedPhotoPath
  } else if (!trimmedPhotoPath && studentForm.photo_path === '') {
    payload.photo_path = ''
  }
  if (studentForm.photo_data) {
    payload.photo_data = studentForm.photo_data
    payload.photo_filename = studentForm.photo_filename
  }
  if (studentForm.photo_remove) {
    payload.photo_remove = true
  }
  return payload
}

const submitStudent = async () => {
  if (!selectedMentor.value) {
    studentError.value = '请先选择导师'
    return
  }
  studentBusy.value = true
  studentError.value = null
  studentSuccess.value = null
  try {
    if (studentFormMode.value === 'edit' && studentForm.id) {
      const result = await store.updateStudentProfile(selectedMentor.value.id, studentForm.id, mapStudentFormToPayload())
      if (!result.success) {
        throw new Error(result.error || '学生信息更新失败')
      }
      if (result.student) {
        assignStudentForm(studentForm, result.student)
      } else {
        resetStudentPhotoDraft()
      }
      flashMessage(value => (studentSuccess.value = value), '学生信息已更新')
    } else {
      const payload = mapStudentFormToPayload()
      const result = await store.createStudentProfile(selectedMentor.value.id, payload)
      if (!result.success || !result.student) {
        throw new Error(result.error || '新增学生失败')
      }
      studentFormMode.value = 'edit'
      assignStudentForm(studentForm, result.student)
      flashMessage(value => (studentSuccess.value = value), '成功新增学生')
    }
  } catch (error) {
    studentError.value = (error as Error).message
  } finally {
    studentBusy.value = false
  }
}

  const deleteStudent = async (studentId: string) => {
    if (!selectedMentor.value) {
      studentError.value = '请选择要操作的导师'
      return
    }
    studentBusy.value = true
    studentError.value = null
    studentSuccess.value = null
    try {
      const result = await store.deleteStudentProfile(selectedMentor.value.id, studentId)
      if (!result.success) {
        throw new Error(result.error || '删除失败')
      }
      if (studentForm.id === studentId) {
        startCreateStudent()
      }
      flashMessage(value => (studentSuccess.value = value), '学生已删除')
    } catch (error) {
      studentError.value = (error as Error).message
    } finally {
      studentBusy.value = false
    }
  }

  return {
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
    selectMentor,
    startCreateMentor,
    startEditMentor,
    submitMentor,
    deleteMentor,
    startCreateStudent,
    startEditStudent,
    selectStudentPhotoFile,
    removeStudentPhoto,
    submitStudent,
    deleteStudent
  }
}
