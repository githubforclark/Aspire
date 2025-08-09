import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Sidebar } from './Sidebar';
import { FormPanel } from './FormPanel';
import { ChatPanel } from './ChatPanel';
import { useSimulationContext } from '../../contexts/SimulationContext';

// 添加图标组件
const MenuIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 6.75h16.5M3.75 12h16.5m-16.5 5.25h16.5" />
  </svg>
);

const PlayIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" d="M5.25 5.653c0-.856.917-1.398 1.667-.986l11.54 6.347a1.125 1.125 0 0 1 0 1.972l-11.54 6.347c-.75.412-1.667-.13-1.667-.986V5.653Z" />
  </svg>
);

export const SimulationPage = () => {
  const [isPanelOpen, setIsPanelOpen] = useState(true);
  const { simulationState } = useSimulationContext();

  return (
    <div className="flex h-screen bg-gray-50">
      {/* 左侧边栏 */}
      <Sidebar />

      {/* 主内容区 */}
      <main className="flex-1 overflow-hidden">
        {/* 顶部导航 */}
        <nav className="bg-white border-b border-gray-200 px-4 py-2.5">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2 text-sm text-gray-600">
              <a href="/parliament" className="hover:text-blue-600">Parliament</a>
              <span>/</span>
              <a href="/strategy" className="hover:text-blue-600">StrategyCenter</a>
              <span>/</span>
              <span className="text-gray-900">Simulation</span>
            </div>
          </div>
        </nav>

        {/* 主要内容区域 */}
        <div className="relative h-[calc(100vh-4rem)] flex">
          {/* 推演设置面板 */}
          <motion.div 
            className={`${
              isPanelOpen ? 'w-96' : 'w-0'
            } transition-all duration-300 ease-in-out bg-white border-r border-gray-200`}
            animate={{ width: isPanelOpen ? 384 : 0 }}
          >
            <FormPanel onClose={() => setIsPanelOpen(false)} />
          </motion.div>

          {/* 主视图区域 */}
          <div className="flex-1 relative">
            {/* 更新工具栏 */}
            <div className="absolute top-4 left-4 z-10 bg-white/80 backdrop-blur-sm rounded-lg shadow-sm border border-gray-200">
              <div className="flex items-center p-2 space-x-2">
                <button 
                  onClick={() => setIsPanelOpen(true)}
                  className="p-2 hover:bg-gray-100 rounded-md transition-colors"
                  title="打开设置面板"
                >
                  <MenuIcon />
                </button>
                <div className="w-px h-6 bg-gray-200" />
                <button 
                  className="p-2 hover:bg-gray-100 rounded-md transition-colors"
                  title="开始推演"
                >
                  <PlayIcon />
                </button>
              </div>
            </div>

            {/* 添加可视化区域的占位内容 */}
            <div className="h-full p-6">
              <div className="h-full rounded-xl border-2 border-dashed border-gray-200 flex items-center justify-center">
                <div className="text-center text-gray-500">
                  <p className="text-sm">可视化区域</p>
                  <p className="text-xs mt-1">推演内容将在此处显示</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* 底部聊天面板 */}
        <ChatPanel />
      </main>
    </div>
  );
}; 