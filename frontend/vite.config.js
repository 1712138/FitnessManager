// frontend/vite.config.js
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    host: '0.0.0.0',  // 添加这一行，监听所有网络接口
    port: 5173,
    strictPort: true,
    // 代理配置: 将 /api 请求转发到后端 FastAPI 服务（避免跨域问题）
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
} )
