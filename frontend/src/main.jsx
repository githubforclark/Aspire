import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

// ======================= 观察哨 1 =======================
console.log("--- [线索 1] main.jsx 已成功执行！---");
console.log("即将渲染 App 组件...");
// ========================================================

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)