<!-- MemberManage.vue - 会员管理 -->
<template>
  <div>
    <h1>会员管理</h1>
    
    <!-- 添加会员表单 -->
    <div class="form-box">
      <h2>添加会员</h2>
      <input v-model="newMember.name" placeholder="姓名" />
      <input v-model="newMember.phone" placeholder="手机号" />
      <input v-model="newMember.expire" type="date" placeholder="会员有效期" />
      <input type="file" @change="handleFileChange" accept="image/*" />
      <button @click="addMember">添加会员</button>
    </div>
    
    <!-- 会员列表 -->
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>姓名</th>
          <th>手机号</th>
          <th>有效期</th>
          <th>操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="member in members" :key="member.id">
          <td>{{ member.id }}</td>
          <td>{{ member.name }}</td>
          <td>{{ member.phone }}</td>
          <td>{{ member.membership_expire || '未设置' }}</td>
          <td>
            <button @click="deleteMember(member.id)">删除</button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API_BASE = 'http://localhost:8000/api'
const members = ref([])
const newMember = ref({ name: '', phone: '', expire: '' })
const selectedFile = ref(null)

onMounted(() => loadMembers())

async function loadMembers() {
  const response = await axios.get(`${API_BASE}/members`)
  members.value = response.data
}

function handleFileChange(event) {
  selectedFile.value = event.target.files[0]
}

async function addMember() {
  const formData = new FormData()
  formData.append('name', newMember.value.name)
  formData.append('phone', newMember.value.phone)
  formData.append('membership_expire', newMember.value.expire)
  if (selectedFile.value) {
    formData.append('file', selectedFile.value)
  }
  
  try {
    await axios.post(`${API_BASE}/members`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    alert('添加成功')
    newMember.value = { name: '', phone: '', expire: '' }
    selectedFile.value = null
    loadMembers()
  } catch (err) {
    alert('添加失败: ' + (err.response?.data?.detail || '未知错误'))
  }
}

async function deleteMember(id) {
  if (confirm('确定删除？')) {
    await axios.delete(`${API_BASE}/members/${id}`)
    loadMembers()
  }
}
</script>

<style scoped>
.form-box {
  margin: 20px 0;
  padding: 20px;
  border: 1px solid #ddd;
  border-radius: 5px;
}
.form-box input {
  margin: 5px;
  padding: 8px;
}
table {
  width: 100%;
  border-collapse: collapse;
}
th, td {
  border: 1px solid #ddd;
  padding: 8px;
  text-align: left;
}
</style>