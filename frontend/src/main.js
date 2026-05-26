// frontend/src/main.js
import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

// 可选：引入 Element Plus 组件库（如果后续想用，取消下面注释）
// import ElementPlus from 'element-plus'
// import 'element-plus/dist/index.css'

const app = createApp(App)

// 注册路由
app.use(router)

// 如果使用 Element Plus
// app.use(ElementPlus)

// 全局挂载（可选：方便在组件中直接用 $axios 等）
// import axios from 'axios'
// app.config.globalProperties.$axios = axios

app.mount('#app')