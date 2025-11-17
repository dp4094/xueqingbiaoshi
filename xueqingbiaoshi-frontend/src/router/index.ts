import { createRouter, createWebHashHistory } from "vue-router"

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: "/", component: () => import("../views/LandingView.vue") },
    { path: "/selection", component: () => import("../views/SelectionView.vue") },
    { path: "/management", component: () => import("../views/ManagementView.vue") },
    { path: "/leaderboard", component: () => import("../views/LeaderboardView.vue") },
    { path: "/reviews", component: () => import("../views/ReviewLogView.vue") }
  ]
})

export default router
