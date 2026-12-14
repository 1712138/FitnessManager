<!-- AdminDashboard.vue - 后台管理主页 -->
<template>
  <div class="dashboard">
    <div class="sidebar">
      <h2>Admin Panel</h2>
      <router-link to="/admin" class="overview-link">Overview</router-link>
      <router-link to="/admin/members">Member Management</router-link>
      <router-link to="/admin/checkins">Check-in Records</router-link>
      <router-link to="/admin/equipment">Equipment Status</router-link>
      <a href="#" @click="logout">Logout</a>
    </div>
    <div class="content">
      <router-view />
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

function logout() {
  localStorage.removeItem('admin_token')
  router.push('/admin/login')
}
</script>

<style scoped>
.dashboard {
  display: flex;
}
.sidebar {
  width: 200px;
  background: #304156;
  color: white;
  padding: 20px;
  min-height: 100vh;
}
.sidebar a {
  display: block;
  color: white;
  padding: 10px;
  text-decoration: none;
  margin: 5px 0;
}
.sidebar a.router-link-active {
  background: rgba(255,255,255,.14);
  border-radius: 6px;
}
.sidebar a:hover {
  background: #409eff;
}
.content {
  flex: 1;
  padding: 20px;
}
</style>
