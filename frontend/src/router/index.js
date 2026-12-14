// router/index.js
import { createRouter, createWebHistory } from 'vue-router'
import AdminLogin from '../views/AdminLogin.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import DashboardOverview from '../views/DashboardOverview.vue'
import MemberManage from '../views/MemberManage.vue'
import CheckinRecord from '../views/CheckinRecord.vue'
import FaceCheckin from '../views/FaceCheckin.vue'
import EquipmentGuide from '../views/EquipmentGuide.vue'
import MemberHome from '../views/MemberHome.vue'
import { getMemberSession } from '../memberSession'

const routes = [
  { path: '/', redirect: '/checkin' },
  { path: '/checkin', name: 'Checkin', component: FaceCheckin },
  { path: '/member', name: 'MemberHome', component: MemberHome, meta: { requiresCheckin: true } },
  { path: '/equipment', name: 'EquipmentGuide', component: EquipmentGuide, meta: { requiresCheckin: true } },
  { path: '/admin/login', name: 'AdminLogin', component: AdminLogin },
  {
    path: '/admin',
    component: AdminDashboard,
    meta: { requiresAuth: true },
    children: [
      { path: '', name: 'DashboardOverview', component: DashboardOverview },
      { path: 'members', name: 'MemberManage', component: MemberManage },
      { path: 'checkins', name: 'CheckinRecord', component: CheckinRecord },
      { path: 'equipment', name: 'EquipmentManage', component: EquipmentGuide, props: { manage: true } }
    ]
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫：检查管理员是否登录
router.beforeEach((to, from, next) => {
  if (to.meta.requiresCheckin && !getMemberSession()) {
    next('/checkin')
    return
  }
  if (to.matched.some(record => record.meta.requiresAuth)) {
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
