<!-- FaceCheckin.vue - 会员刷脸签到页面 -->
<template>
  <div class="checkin-container">
    <h1>🏋️ 健身房会员刷脸签到</h1>
    
    <!-- 摄像头预览 -->
    <div class="camera-box">
      <video ref="videoRef" autoplay playsinline width="400" height="300"></video>
      <canvas ref="canvasRef" style="display:none" width="400" height="300"></canvas>
    </div>
    
    <!-- 签到按钮 -->
    <button @click="handleCheckin" :disabled="checking" class="checkin-btn">
      {{ checking ? '识别中...' : '📸 刷脸签到' }}
    </button>
    
    <!-- 签到结果提示 -->
    <div v-if="result" :class="['result-box', result.success ? 'success' : 'error']">
      {{ result.message }}
    </div>
    
    <!-- 签到历史 -->
    <div class="history-section">
      <h2>签到历史</h2>
      <input v-model="searchPhone" placeholder="输入手机号查询" />
      <button @click="searchHistory">查询</button>
      <table v-if="history.length > 0">
        <thead>
          <tr>
            <th>会员姓名</th>
            <th>手机号</th>
            <th>签到时间</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in history" :key="item.id">
            <td>{{ item.member_name }}</td>
            <td>{{ item.member_phone }}</td>
            <td>{{ item.checkin_time }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API_BASE = 'http://localhost:8000/api'
const videoRef = ref(null)
const canvasRef = ref(null)
const checking = ref(false)
const result = ref(null)
const history = ref([])
const searchPhone = ref('')

// 打开摄像头
onMounted(async () => {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: true })
    videoRef.value.srcObject = stream
  } catch (err) {
    console.error('摄像头打开失败:', err)
    alert('请允许摄像头访问权限')
  }
})

// 拍照并转base64
function capturePhoto() {
  const canvas = canvasRef.value
  const video = videoRef.value
  const context = canvas.getContext('2d')
  context.drawImage(video, 0, 0, 400, 300)
  const imageData = canvas.toDataURL('image/jpeg', 0.8)
  // 去掉 "data:image/jpeg;base64," 前缀
  return imageData.split(',')[1]
}

// 刷脸签到
async function handleCheckin() {
  if (checking.value) return
  checking.value = true
  result.value = null
  
  try {
    const imageBase64 = capturePhoto()
    const response = await axios.post(`${API_BASE}/checkin`, {
      image_base64: imageBase64
    })
    
    result.value = {
      success: true,
      message: response.data.message
    }
    // 刷新签到历史
    searchHistory()
  } catch (err) {
    result.value = {
      success: false,
      message: err.response?.data?.detail || '签到失败，请重试'
    }
  } finally {
    checking.value = false
  }
}

// 查询签到历史
async function searchHistory() {
  try {
    const params = searchPhone.value ? { member_id: searchPhone.value } : {}
    const response = await axios.get(`${API_BASE}/checkins`, { params })
    history.value = response.data
  } catch (err) {
    console.error('查询签到历史失败:', err)
  }
}
</script>

<style scoped>
.checkin-container {
  max-width: 600px;
  margin: 0 auto;
  text-align: center;
  padding: 20px;
}
.camera-box {
  margin: 20px 0;
  border: 2px solid #ddd;
  border-radius: 10px;
  overflow: hidden;
  display: inline-block;
}
.checkin-btn {
  padding: 12px 40px;
  font-size: 18px;
  background: #409eff;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  margin: 10px 0;
}
.checkin-btn:disabled {
  background: #999;
  cursor: not-allowed;
}
.result-box {
  padding: 10px;
  margin: 10px 0;
  border-radius: 5px;
  font-size: 16px;
}
.result-box.success {
  background: #f0f9eb;
  color: #67c23a;
}
.result-box.error {
  background: #fef0f0;
  color: #f56c6c;
}
.history-section {
  margin-top: 30px;
}
.history-section table {
  width: 100%;
  border-collapse: collapse;
}
.history-section th, .history-section td {
  border: 1px solid #ddd;
  padding: 8px;
}
</style>