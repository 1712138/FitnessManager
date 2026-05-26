// router/index.js
import { createRouter, createWebHistory } from 'vue-router'
import AdminLogin from '../views/AdminLogin.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import MemberManage from '../views/MemberManage.vue'
import CheckinRecord from '../views/CheckinRecord.vue'
import FaceCheckin from '../views/FaceCheckin.vue'

const routes = [
  { path: '/', redirect: '/checkin' },
  { path: '/checkin', name: 'Checkin', component: FaceCheckin },
  { path: '/admin/login', name: 'AdminLogin', component: AdminLogin },
  { path: '/admin', name: 'AdminDashboard', component: AdminDashboard, meta: { requiresAuth: true } },
  { path: '/admin/members', name: 'MemberManage', component: MemberManage, meta: { requiresAuth: true } },
  { path: '/admin/checkins', name: 'CheckinRecord', component: CheckinRecord, meta: { requiresAuth: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫：检查管理员是否登录
router.beforeEach((to, from, next) => {
  if (to.meta.requiresAuth) {
    const token = localStorage.getItem('admin_token')
    if (token) {
      next()
    } else {
      next('/admin/login')
    }
  } else {
    next()
  }
})

export default router