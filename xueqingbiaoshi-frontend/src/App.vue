<template>
  <div class="app-shell">
    <header class="app-header">
      <h1 class="app-title">学情标识系统</h1>
      <nav class="app-nav">
        <RouterLink to="/" class="nav-link">首页</RouterLink>
        <RouterLink to="/selection" class="nav-link">导师评审</RouterLink>
        <RouterLink to="/management" class="nav-link">数据管理</RouterLink>
        <RouterLink to="/leaderboard" class="nav-link">导师排行</RouterLink>
        <RouterLink to="/reviews" class="nav-link">考察记录</RouterLink>
      </nav>
    </header>
    <main class="app-main">
      <RouterView />
    </main>
  </div>
</template>

<script setup lang="ts"></script>

<style scoped>
.app-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: #eef3ff;
}

.app-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 28px;
  background: linear-gradient(135deg, #2563eb, #3b82f6);
  color: #fff;
  box-shadow: 0 4px 16px rgba(37, 99, 235, 0.24);
}

.app-title {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
}

.app-nav {
  display: flex;
  gap: 16px;
}

.nav-link {
  color: rgba(255, 255, 255, 0.85);
  text-decoration: none;
  font-weight: 600;
  padding: 6px 16px;
  border-radius: 999px;
  transition: background 0.2s ease;
}

.nav-link.router-link-active {
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
}

.app-main {
  flex: 1;
  padding: 24px;
}
</style>
