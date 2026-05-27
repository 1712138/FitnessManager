<!-- CheckinRecord.vue - 签到记录 -->
<template>
  <div>
    <h1>签到记录</h1>
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>会员ID</th>
          <th>会员姓名</th>
          <th>手机号</th>
          <th>签到时间</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="record in records" :key="record.id">
          <td>{{ record.id }}</td>
          <td>{{ record.member_id }}</td>
          <td>{{ record.member_name }}</td>
          <td>{{ record.member_phone }}</td>
          <td>{{ record.checkin_time }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API_BASE = 'http://localhost:8000/api'
const records = ref([])

onMounted(async () => {
  const response = await axios.get(`${API_BASE}/checkins`)
  records.value = response.data
})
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