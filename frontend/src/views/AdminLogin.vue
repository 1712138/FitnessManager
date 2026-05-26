<!-- AdminLogin.vue - 管理员登录 -->
<template>
  <div class="login-container">
    <h1>管理员登录</h1>
    <form @submit.prevent="handleLogin">
      <div>
        <input v-model="username" placeholder="用户名" required />
      </div>
      <div>
        <input v-model="password" type="password" placeholder="密码" required />
      </div>
      <button type="submit">登录</button>
    </form>
    <p v-if="error" class="error">{{ error }}</p>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const API_BASE = 'http://localhost:8000/api'
const username = ref('')
const password = ref('')
const error = ref('')

async function handleLogin() {
  error.value = ''
  try {
    const response = await axios.post(`${API_BASE}/admin/login`, {
      username: username.value,
      password: password.value
    })
    localStorage.setItem('admin_token', response.data.token)
    router.push('/admin')
  } catch (err) {
    error.value = err.response?.data?.detail || '登录失败'
  }
}
</script>

<style scoped>
.login-container {
  max-width: 400px;
  margin: 100px auto;
  text-align: center;
}
input {
  width: 100%;
  padding: 10px;
  margin: 10px 0;
  border: 1px solid #ddd;
  border-radius: 5px;
}
button {
  padding: 10px 30px;
  background: #409eff;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}
.error {
  color: red;
}
</style>