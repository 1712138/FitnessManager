<!-- MemberManage.vue - 会员管理 -->
<template>
  <div>
    <h1>Member Management</h1>
    
    <!-- 添加会员表单 -->
    <form class="form-box" @submit.prevent="addMember">
      <h2>Add Member</h2>
      <input v-model.trim="newMember.name" placeholder="Name" aria-label="Name" required />
      <input v-model.trim="newMember.phone" type="tel" placeholder="Phone" aria-label="Phone" required />
      <input v-model="newMember.expire" type="date" aria-label="Membership Expiry" />
      <input :key="fileInputKey" type="file" @change="handleFileChange" accept="image/*" aria-label="Face photo" required />
      <button type="submit" :disabled="saving">{{ saving ? 'Adding...' : 'Add Member' }}</button>
      <p v-if="formMessage" role="alert">{{ formMessage }}</p>
    </form>
    
    <!-- 会员列表 -->
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>Name</th>
          <th>Phone</th>
          <th>Expiry Date</th>
          <th>Face</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="member in members" :key="member.id">
          <td>{{ member.id }}</td>
          <td>{{ member.name }}</td>
          <td>{{ member.phone }}</td>
          <td>{{ member.membership_expire || 'Not set' }}</td>
          <td>{{ member.has_face ? 'Registered' : 'Missing photo' }}</td>
          <td>
            <button @click="deleteMember(member.id)">Delete</button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const members = ref([] )
const newMember = ref({ name: '', phone: '', expire: '' })
const selectedFile = ref(null)
const fileInputKey = ref(0)
const saving = ref(false)
const formMessage = ref('')

onMounted(() => loadMembers())

async function loadMembers() {
  const response = await api.get(`/members`)
  members.value = response.data
}

function handleFileChange(event) {
  selectedFile.value = event.target.files[0]
}

function formatError(detail) {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail.map(item => {
      const field = item.loc?.at(-1)
      return `${field || 'Field'}: ${item.msg || 'Invalid value'}`
    }).join('; ')
  }
  return 'Unknown error'
}

async function addMember() {
  if (saving.value) return
  formMessage.value = ''
  if (!newMember.value.name || !newMember.value.phone) {
    formMessage.value = 'Name and phone are required.'
    return
  }
  const formData = new FormData()
  formData.append('name', newMember.value.name)
  formData.append('phone', newMember.value.phone)
  if (newMember.value.expire) formData.append('membership_expire', newMember.value.expire)
  if (selectedFile.value) formData.append('file', selectedFile.value)
  saving.value = true
  try {
    await api.post('/members', formData)
    formMessage.value = 'Added successfully.'
    newMember.value = { name: '', phone: '', expire: '' }
    selectedFile.value = null
    fileInputKey.value++
    await loadMembers()
  } catch (err) {
    formMessage.value = 'Failed to add: ' + formatError(err.response?.data?.detail)
  } finally {
    saving.value = false
  }
}

async function deleteMember(id) {
  if (confirm('Are you sure you want to delete?')) {
    await api.delete(`/members/${id}`)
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
