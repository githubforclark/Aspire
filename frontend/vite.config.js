import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true, 
    host: true, 
    proxy: {
      // ✨ 核心升级：建立一个通用的代理规则 ✨
      '/api': {
        target: 'http://127.0.0.1:8111',
        changeOrigin: true,
        // ✨ 新的、唯一的、通用的重写规则 ✨
        // 它会简单地移除 /api 前缀，将剩下的路径完整地转发给 Django。
        // 例如: /api/Aspire/GetCategories/ -> /Aspire/GetCategories/
        // 例如: /api/Users/login/ -> /Users/login/
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    }
  }
})