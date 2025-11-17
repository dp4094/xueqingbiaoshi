<template>
  <section class="surface landing">
    <h1 class="landing__title">十佳辅导员评优大赛</h1>
    <p class="landing__subtitle">
      在这里可以快速开启导师评审流程、抽取学生并进行现场判读，也可以进入数据管理模块维护导师与学生档案。
    </p>
    <div class="landing__actions">
      <button class="btn btn-primary" type="button" @click="gotoSelection">进入评审</button>
      <button class="btn btn-secondary" type="button" @click="gotoManagement">数据管理</button>
    </div>
  </section>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()

const gotoSelection = () => {
  router.push('/selection')
}

const gotoManagement = () => {
  router.push('/management')
}
</script>

<style scoped>
.surface {
  background: #fff;
  border-radius: 28px;
  box-shadow: 0 20px 48px rgba(15, 23, 42, 0.08);
  padding: 64px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.landing__title {
  margin: 0;
  font-size: 36px;
  font-weight: 800;
  color: #2563eb;
}

.landing__subtitle {
  margin: 0;
  font-size: 18px;
  color: #475569;
  line-height: 1.8;
  max-width: 720px;
}

.landing__actions {
  display: flex;
  gap: 16px;
  margin-top: 24px;
}

.btn {
  border: none;
  border-radius: 999px;
  padding: 12px 28px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
}

.btn-primary {
  background: #2563eb;
  color: #fff;
  box-shadow: 0 12px 30px rgba(37, 99, 235, 0.3);
}

.btn-secondary {
  background: rgba(15, 23, 42, 0.08);
  color: #1f2937;
}

.btn-primary:hover {
  background: #1d4ed8;
}

.btn-secondary:hover {
  background: rgba(15, 23, 42, 0.12);
}
</style>
