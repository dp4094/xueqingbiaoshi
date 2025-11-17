import type { AppSnapshot } from '@/types'

export const sampleSnapshot: AppSnapshot = {
  mentors: [
    {
      id: 'mentor_ai',
      name: '李老师',
      title: '人工智能学院',
      description: '负责人工智能方向学生的培养与指导。',
      students: [
        {
          id: 'ai_s1',
          name: '学生甲',
          political_status: '共青团员',
          grade_major: '2022级 人工智能',
          hometown: '山东临沂',
          financial_status: '家庭经济困难',
          scholarship: '国家励志奖学金',
          failed_courses: '无',
          psychological_record: '无异常记录',
          dorm: '3号楼 512',
          details: [
            {
              key: 'family',
              label: '家庭经济困难认定',
              value: '通过 2024 年秋季认定，建档立卡',
              points: 5,
              verdict: null,
              revealed: false
            },
            {
              key: 'discipline',
              label: '纪律情况',
              value: '学习态度端正，无违纪',
              points: 3,
              verdict: null,
              revealed: false
            }
          ],
          total_points: 0,
          selected: false
        },
        {
          id: 'ai_s2',
          name: '学生乙',
          political_status: '中共预备党员',
          grade_major: '2021级 数据科学',
          hometown: '山东济南',
          financial_status: '一般',
          scholarship: '校级二等奖学金',
          failed_courses: '高等数学（已补考通过）',
          psychological_record: '关注中',
          dorm: '3号楼 518',
          details: [
            {
              key: 'volunteer',
              label: '志愿服务',
              value: '累计志愿服务 120 小时',
              points: 2,
              verdict: null,
              revealed: false
            }
          ],
          total_points: 0,
          selected: false
        }
      ],
      selected_student_ids: [],
      selected_students: [],
      total_score: 0,
      completed: false,
      remaining_slots: 2
    },
    {
      id: 'mentor_law',
      name: '王老师',
      title: '法学院',
      description: '负责法学专业班级的学生管理。',
      students: [
        {
          id: 'law_s1',
          name: '学生丙',
          political_status: '共青团员',
          grade_major: '2023级 法学',
          hometown: '山东青岛',
          financial_status: '一般',
          scholarship: '校级三好学生',
          failed_courses: '无',
          psychological_record: '无',
          dorm: '1号楼 208',
          details: [
            {
              key: 'practice',
              label: '实践活动',
              value: '参加市法律援助中心实习',
              points: 4,
              verdict: null,
              revealed: false
            }
          ],
          total_points: 0,
          selected: false
        }
      ],
      selected_student_ids: [],
      selected_students: [],
      total_score: 0,
      completed: false,
      remaining_slots: 2
    }
  ],
  scoreboard: [],
  scoring_rules: {
    family: { label: '家庭经济', points: 5 },
    discipline: { label: '纪律表现', points: 3 },
    volunteer: { label: '志愿服务', points: 2 },
    practice: { label: '实践活动', points: 4 }
  },
  max_students_per_mentor: 2,
  exam: {
    active: false,
    session_id: null,
    teacher_name: null,
    mode: 'practice',
    last_session_id: null,
    last_total_score: null
  }
}
