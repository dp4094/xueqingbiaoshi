<template>
  <div class="carousel">
    <div class="carousel__viewport" :class="{ 'carousel__viewport--active': playing }">
      <div class="carousel__frame">
        <div class="carousel__badge" v-if="playing">频闪中</div>
        <div class="carousel__photo" :class="{ 'carousel__photo--empty': !photoSource }">
          <img v-if="photoSource" :src="photoSource" alt="学生照片" />
          <span v-else>{{ displayInitial }}</span>
        </div>
        <div v-if="displayAlias" class="carousel__alias">{{ displayAlias }}</div>
        <div class="carousel__empty" v-if="!student">暂无候选学生，请从导师列表中选择。</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Student } from '@/types'

const props = defineProps<{ student: Student | null; playing: boolean }>()

const anonymize = (value: string | null | undefined): string => {
  if (!value) return '候选学生'
  const digits = value.replace(/[^0-9]/g, '')
  const suffix = digits.slice(-4) || value.slice(-3) || '000'
  return `Candidate-${suffix}`
}

const displayAlias = computed(() => {
  if (props.playing) return ''
  return anonymize(props.student?.id || null)
})
const displayInitial = computed(() => {
  const name = props.student?.name?.trim()
  if (name) return name[0]
  return '学'
})
const photoSource = computed(() => props.student?.avatar || null)
</script>

<style scoped>
.carousel {
  margin-top: 24px;
}

.carousel__viewport {
  border-radius: 20px;
  background: linear-gradient(135deg, #1d4ed8, #3b82f6);
  padding: 24px;
  color: #fff;
  position: relative;
  box-shadow: 0 24px 48px rgba(37, 99, 235, 0.25);
  min-height: 180px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.carousel__viewport--active {
  animation: pulse 1.6s ease-in-out infinite;
}

@keyframes pulse {
  0% {
    box-shadow: 0 24px 48px rgba(37, 99, 235, 0.25);
  }
  50% {
    box-shadow: 0 18px 36px rgba(37, 99, 235, 0.35);
  }
  100% {
    box-shadow: 0 24px 48px rgba(37, 99, 235, 0.25);
  }
}

.carousel__frame {
  text-align: center;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.carousel__photo {
  width: 250px;
  height: 250px;
  border-radius: 44px;
  background: rgba(15, 23, 42, 0.15);
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  font-size: 54px;
  font-weight: 600;
}

.carousel__photo--empty {
  border: 2px dashed rgba(255, 255, 255, 0.4);
  color: rgba(255, 255, 255, 0.65);
}

.carousel__photo img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.carousel__alias {
  font-size: 28px;
  font-weight: 700;
  letter-spacing: 1px;
}

.carousel__badge {
  align-self: center;
  background: rgba(255, 255, 255, 0.15);
  padding: 6px 16px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 500;
}

.carousel__empty {
  font-size: 16px;
  opacity: 0.85;
}
</style>
