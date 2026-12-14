<!-- frontend/src/App.vue -->
<template>
  <div id="app">
    <!-- 顶部导航（可选） -->
    <nav class="top-nav" v-if="showNav">
      <router-link to="/checkin">Face Check-in</router-link>
      <router-link to="/admin/login">Admin Portal</router-link>
    </nav>
    
    <!-- 路由出口：根据当前路径显示对应页面组件 -->
    <router-view />
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getMemberSession, touchMemberSession } from './memberSession'

const route = useRoute()
const router = useRouter()
let sessionTimer
const activityEvents = ['pointerdown', 'pointermove', 'keydown', 'scroll', 'touchstart']

function isMemberPage() { return route.path === '/member' || route.path === '/equipment' }
function checkSession() {
  if (isMemberPage() && !getMemberSession()) router.replace('/checkin')
}
function onActivity() {
  if (isMemberPage() && !touchMemberSession()) router.replace('/checkin')
}
function onVisibilityChange() { if (!document.hidden) checkSession() }

watch(() => route.path, checkSession)
onMounted(() => {
  activityEvents.forEach(event => window.addEventListener(event, onActivity, { passive: true }))
  document.addEventListener('visibilitychange', onVisibilityChange)
  sessionTimer = window.setInterval(checkSession, 5000)
  checkSession()
})
onUnmounted(() => {
  activityEvents.forEach(event => window.removeEventListener(event, onActivity))
  document.removeEventListener('visibilitychange', onVisibilityChange)
  window.clearInterval(sessionTimer)
})

// 管理后台页面不显示顶部导航，只显示侧边栏
const showNav = computed(() => !route.path.startsWith('/admin') && !['/member', '/equipment', '/checkin'].includes(route.path))
</script>

<style>
/* 全局样式重置 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background-color: #f5f7fa;
  color: #333;
}

#app {
  min-height: 100vh;
}

/* 顶部导航样式 */
.top-nav {
  background-color: #409eff;
  padding: 15px 30px;
  display: flex;
  justify-content: center;
  gap: 30px;
}

.top-nav a {
  color: white;
  text-decoration: none;
  font-size: 16px;
  padding: 5px 15px;
  border-radius: 5px;
  transition: background-color 0.3s;
}

.top-nav a:hover {
  background-color: rgba(255, 255, 255, 0.2);
}

.top-nav a.router-link-exact-active {
  background-color: rgba(255, 255, 255, 0.3);
  font-weight: bold;
}
</style>
