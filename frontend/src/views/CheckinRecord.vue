<!-- CheckinRecord.vue - 签到记录 -->
<template>
  <div>
    <h1>Check-in Records</h1>
    <button @click="loadRecords" :disabled="loading">{{ loading ? 'Loading...' : 'Refresh' }}</button>
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-if="!loading && !error && records.length === 0">No check-in records yet.</p>
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>Member ID</th>
          <th>Member Name</th>
          <th>Phone</th>
          <th>Check-in Time</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="record in records" :key="record.id">
          <td>{{ record.id }}</td>
          <td>{{ record.member_id }}</td>
          <td>{{ record.member_name }}</td>
          <td>{{ record.member_phone }}</td>
          <td>{{ formatTime(record.checkin_time) }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const records = ref([])
const loading = ref(false)
const error = ref('')

onMounted(loadRecords)

async function loadRecords() {
  loading.value = true
  error.value = ''
  try {
    const response = await api.get('/checkins')
    records.value = response.data
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to load check-in records.'
  } finally {
    loading.value = false
  }
}

function formatTime(value) {
  if (!value) return ''
  // SQLite CURRENT_TIMESTAMP stores UTC without a timezone suffix.
  const iso = value.includes('T') ? value : value.replace(' ', 'T') + 'Z'
  const date = new Date(iso)
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString()
}
</script>

<style scoped>
table {
  width: 100%;
  border-collapse: collapse;
}
th, td {
  border: 1px solid #ddd;
  padding: 8px;
}
</style>
