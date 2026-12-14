<template>
  <main class="checkin-page">
    <div class="page-top"><span class="brand">KINETIC <em>CLUB</em></span><router-link to="/admin/login">Staff portal ↗</router-link></div>
    <div class="checkin-layout">
      <section class="visual"><div><span class="eyebrow">WELCOME IN</span><h1>Train with purpose.</h1><p>Check in. Find your space. Make today count.</p></div></section>
      <section class="checkin-panel"><span class="eyebrow">MEMBER ACCESS</span><h2>Face check-in</h2><p class="subtext">Look toward the camera. Check-in starts automatically.</p><div class="camera-box"><video ref="videoRef" @loadedmetadata="startScanning" autoplay muted playsinline width="640" height="480"></video><canvas ref="canvasRef" style="display:none" width="640" height="480"></canvas><span class="camera-indicator"><i></i>{{ cameraReady ? 'Camera ready' : 'Connecting camera' }}</span></div><p :class="['scan-status', statusTone]" role="status" aria-live="polite"><span class="scan-dot" aria-hidden="true"></span>{{ statusMessage }}</p><p class="help">First visit? Ask the front desk to register your face.</p></section>
    </div>
  </main>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { FaceDetector, FilesetResolver } from '@mediapipe/tasks-vision'
import { saveMemberSession } from '../memberSession'

const router = useRouter()
const videoRef = ref(null )
const canvasRef = ref(null)
const checking = ref(false)
const cameraReady = ref(false)
const statusMessage = ref('Starting camera…')
const statusTone = ref('neutral')
let active = false
let detectionTimer = null
let requestController = null
let detector = null
let stableFrames = 0
let previousCenter = null
let absentSince = null
let attempts = 0
let retryAt = 0
let stopped = false
let awaitingExit = false
let lastVideoTime = -1
let lastFaceSeenAt = 0
let scanCenter = null
let scanInterrupted = false

function scheduleDetection(delay = 250) {
  clearTimeout(detectionTimer)
  if (active && detector && !document.hidden && !stopped) {
    detectionTimer = setTimeout(detectFrame, delay)
  }
}

function onVisibilityChange() {
  if (document.hidden) {
    clearTimeout(detectionTimer)
    scanInterrupted = true
    requestController?.abort()
    stableFrames = 0
  } else if (detector && !stopped) {
    scheduleDetection(400)
  }
}

async function startScanning() {
  if (!active || cameraReady.value) return
  try {
    await videoRef.value.play()
    if (!active) return
    cameraReady.value = true
    statusMessage.value = 'Preparing face detection…'
    const vision = await FilesetResolver.forVisionTasks(`${import.meta.env.BASE_URL}mediapipe`)
    const loaded = await FaceDetector.createFromOptions(vision, {
      baseOptions: { modelAssetPath: `${import.meta.env.BASE_URL}models/blaze_face_short_range.tflite` },
      runningMode: 'VIDEO',
      minDetectionConfidence: 0.65
    })
    if (!active) { loaded.close(); return }
    detector = loaded
    statusMessage.value = 'Step in front of the camera.'
    scheduleDetection(250)
  } catch {
    statusMessage.value = 'Face detection could not start. Please ask staff for help.'
    statusTone.value = 'error'
  }
}

function detectFrame() {
  if (!active || !detector || stopped || document.hidden) return
  try {
    const video = videoRef.value
    if (!video || video.readyState < 2 || video.videoWidth === 0 || video.currentTime === lastVideoTime) {
      scheduleDetection()
      return
    }
    lastVideoTime = video.currentTime
    const faces = detector.detectForVideo(video, performance.now()).detections
    if (faces.length === 0) {
      stableFrames = 0
      previousCenter = null
      if (absentSince === null) absentSince = Date.now()
      if (checking.value && Date.now() - absentSince > 750) {
        scanInterrupted = true
        requestController?.abort()
      }
      if (Date.now() - absentSince >= 1200) {
        attempts = 0
        retryAt = 0
        awaitingExit = false
      }
      if (!checking.value && !awaitingExit) { statusMessage.value = 'Step in front of the camera.'; statusTone.value = 'neutral' }
    } else {
      absentSince = null
      if (faces.length > 1) {
        if (checking.value) { scanInterrupted = true; requestController?.abort() }
        stableFrames = 0
        previousCenter = null
        if (!checking.value && !awaitingExit) statusMessage.value = 'One person at a time, please.'
      } else {
        const box = faces[0].boundingBox
        const width = (box?.width || 0) / video.videoWidth * 640
        const height = (box?.height || 0) / video.videoHeight * 480
        if (width < 100 || height < 100) {
          stableFrames = 0
          if (!checking.value && !awaitingExit) statusMessage.value = 'Move closer to the camera.'
        } else {
          const center = { x: (box.originX + box.width / 2) / video.videoWidth,
            y: (box.originY + box.height / 2) / video.videoHeight }
          lastFaceSeenAt = Date.now()
          if (checking.value && scanCenter && Math.hypot(center.x - scanCenter.x, center.y - scanCenter.y) > 0.18) {
            scanInterrupted = true
            requestController?.abort()
          }
          stableFrames = previousCenter && Math.hypot(center.x - previousCenter.x, center.y - previousCenter.y) < 0.1
            ? stableFrames + 1 : 1
          previousCenter = center
          if (!checking.value && !awaitingExit && Date.now() < retryAt) {
            statusMessage.value = 'Hold still for another scan.'
          } else if (!checking.value && !awaitingExit && stableFrames < 4) {
            statusMessage.value = 'Hold still and look at the camera.'
          } else if (!checking.value && !awaitingExit && Date.now() >= retryAt) {
            scan()
          }
        }
      }
    }
  } catch (err) {
    console.error('Local face detection failed:', err)
    stopped = true
    statusMessage.value = 'Camera scanning stopped. Please ask staff for help.'
    statusTone.value = 'error'
  }
  scheduleDetection()
}

onMounted(async () => {
  active = true
  document.addEventListener('visibilitychange', onVisibilityChange)
  try {
    if (!navigator.mediaDevices?.getUserMedia) throw new Error('Camera unavailable')
    const stream = await navigator.mediaDevices.getUserMedia({ video: { width: { ideal: 640 }, height: { ideal: 480 }, facingMode: 'user' } })
    if (!active) {
      stream.getTracks().forEach(track => track.stop())
      return
    }
    videoRef.value.srcObject = stream
  } catch (err) {
    console.error('Failed to open camera:', err)
    statusMessage.value = 'Allow camera access to check in, or ask staff for help.'
    statusTone.value = 'error'
  }
})

onUnmounted(() => {
  active = false
  clearTimeout(detectionTimer)
  requestController?.abort()
  detector?.close()
  document.removeEventListener('visibilitychange', onVisibilityChange)
  videoRef.value?.srcObject?.getTracks().forEach(track => track.stop())
})

function capturePhoto() {
  const canvas = canvasRef.value
  const video = videoRef.value
  if (!video || video.readyState < 2) throw new Error('Camera frame unavailable')
  const context = canvas.getContext('2d')
  context.drawImage(video, 0, 0, 640, 480)
  const imageData = canvas.toDataURL('image/jpeg', 0.8)
  return imageData.split(',')[1]
}

async function scan() {
  if (!active || document.hidden || checking.value || !cameraReady.value || stopped || awaitingExit) return
  checking.value = true
  scanCenter = previousCenter
  scanInterrupted = false
  statusMessage.value = 'Recognizing… please hold still.'
  statusTone.value = 'neutral'

  try {
    const imageBase64 = capturePhoto()
    requestController = new AbortController()
    const response = await api.post(`/checkin`, {
      image_base64: imageBase64
    }, {
      signal: requestController.signal,
      timeout: 15000
    })
    if (!active) return
    if (document.hidden || scanInterrupted || absentSince !== null || Date.now() - lastFaceSeenAt > 700) return
    statusMessage.value = response.data.message
    statusTone.value = 'success'
    saveMemberSession({
      name: response.data.member_name,
      time: response.data.checkin_time,
      workout_days: response.data.workout_days,
      current_streak: response.data.current_streak,
      daily_quote: response.data.daily_quote
    })
    stopped = true
    videoRef.value?.srcObject?.getTracks().forEach(track => track.stop())
    await router.push('/member')
  } catch (err) {
    if (!active) return
    if (err.code === 'ERR_CANCELED' || document.hidden) {
      statusMessage.value = 'Step in front of the camera.'
      return
    }
    const detail = err.response?.data?.detail || ''
    if (err.response?.status === 400 && detail === 'No matching face recognized') {
      attempts += 1
      if (attempts >= 3) {
        awaitingExit = true
        statusMessage.value = 'No match after three attempts. Step away and return, or ask staff.'
      } else {
        retryAt = Date.now() + 3500
        statusMessage.value = 'No match yet. Hold still for another scan.'
      }
    } else if (err.response?.status === 400 && detail === 'Membership has expired') {
      statusMessage.value = 'Membership has expired. Please ask staff for help.'
      statusTone.value = 'error'
      awaitingExit = true
    } else if (err.response?.status === 403) {
      statusMessage.value = 'Could not verify a live face. Please ask staff for help.'
      statusTone.value = 'error'
      awaitingExit = true
    } else if (err.response?.status === 404) {
      statusMessage.value = 'Member not found. Please ask staff for help.'
      statusTone.value = 'error'
      awaitingExit = true
    } else if (/Tencent Cloud|Face group|No faces are registered/i.test(detail)) {
      statusMessage.value = 'Check-in needs staff assistance. Please ask at the front desk.'
      statusTone.value = 'error'
      stopped = true
    } else {
      statusMessage.value = 'Check-in service unavailable. Please ask staff for help.'
      statusTone.value = 'error'
      stopped = true
    }
  } finally {
    checking.value = false
    scanCenter = null
    requestController = null
  }
}

</script>

<style scoped>
.checkin-page{min-height:100vh;background:#f4f6f4;color:#1d383b}.page-top{height:70px;display:flex;justify-content:space-between;align-items:center;padding:0 max(4vw,24px);background:#fff;border-bottom:1px solid #e3eae8}.brand{font-size:14px;letter-spacing:.18em;font-weight:900}.brand em{font-style:normal;color:#60a59b;font-weight:400}.page-top a{text-decoration:none;color:#526d6b;font-size:12px;font-weight:700}.checkin-layout{max-width:1240px;margin:clamp(25px,5vh,55px) auto;min-height:570px;display:grid;grid-template-columns:1fr minmax(360px,.8fr);background:#fff;border-radius:20px;overflow:hidden;box-shadow:0 18px 55px #1c383216}.visual{background:linear-gradient(180deg,#102a2c18,#0d2529de),url('/gym-interior.png') center/cover;display:flex;align-items:end;color:white;padding:45px}.eyebrow{font-size:11px;letter-spacing:.17em;font-weight:800;color:#5ca79a}.visual .eyebrow{color:#b4e2d5}.visual h1{font-size:clamp(32px,4vw,56px);margin:12px 0;letter-spacing:-.04em}.visual p{color:#deeeea;font-size:14px}.checkin-panel{padding:clamp(25px,4vw,55px);display:flex;flex-direction:column;align-items:start}.checkin-panel h2{font-size:32px;letter-spacing:-.04em;margin:9px 0 3px}.subtext{color:#758782;font-size:13px}.camera-box{width:100%;position:relative;background:#1b2f33;border-radius:13px;overflow:hidden;margin:25px 0 17px;aspect-ratio:4/3}.camera-box video{width:100%;height:100%;object-fit:cover;display:block}.camera-indicator{position:absolute;bottom:12px;left:12px;background:#172f32d9;border-radius:20px;color:#fff;padding:7px 10px;font-size:10px}.camera-indicator i{display:inline-block;width:7px;height:7px;background:#79cfad;border-radius:50%;margin-right:6px}.scan-status{width:100%;display:flex;align-items:center;gap:10px;min-height:52px;padding:13px 15px;border-radius:9px;background:#eaf4f0;color:#245b59;font-size:13px;font-weight:700}.scan-status.error{background:#fff1ef;color:#ae4e43}.scan-status.success{background:#e6f5eb;color:#237051}.scan-dot{flex:none;width:10px;height:10px;border-radius:50%;background:currentColor;box-shadow:0 0 0 0 currentColor;animation:scan-pulse 1.8s ease-out infinite}.scan-status.error .scan-dot,.scan-status.success .scan-dot{animation:none}.help{font-size:11px;color:#899a94;margin:18px auto 0}@keyframes scan-pulse{50%{box-shadow:0 0 0 7px #5ca79a28}}@media(prefers-reduced-motion:reduce){.scan-dot{animation:none}}@media(max-width:800px){.checkin-layout{margin:20px;grid-template-columns:1fr}.visual{min-height:180px;padding:25px}.checkin-panel{padding:26px}.camera-box{max-width:450px}}@media(max-width:480px){.checkin-layout{margin:12px}.visual{min-height:150px}.visual h1{font-size:31px}}
</style>
