import React, { useState } from 'react';
import { Tab } from '@headlessui/react';
import { motion } from 'framer-motion';

// 添加图标组件
const CloseIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-5 h-5 text-gray-600">
    <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
  </svg>
);

const StrategySetPanel = () => {
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [strategies, setStrategies] = useState([]);

  return (
    <div className="space-y-4">
      {/* 策略集类别 */}
      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        <div className="flex overflow-x-auto py-2 px-4 space-x-2">
          {['全部', '交通', '环境', '经济'].map((category) => (
            <button
              key={category}
              onClick={() => setSelectedCategory(category)}
              className={`px-3 py-1.5 rounded-md text-sm font-medium whitespace-nowrap
                ${selectedCategory === category 
                  ? 'bg-blue-50 text-blue-600' 
                  : 'text-gray-600 hover:bg-gray-50'}`}
            >
              {category}
            </button>
          ))}
        </div>
      </div>

      {/* 策略列表 */}
      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        <div className="divide-y divide-gray-200">
          {['城市交通优化', '环境保护策略', '经济发展规划'].map((strategy) => (
            <div key={strategy} className="flex items-center p-3 hover:bg-gray-50">
              <input
                type="checkbox"
                className="h-4 w-4 text-blue-600 rounded border-gray-300 focus:ring-blue-500"
              />
              <span className="ml-3 text-sm text-gray-700">{strategy}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

const DataSelectionPanel = () => {
  return (
    <div className="space-y-4">
      {/* 搜索和上传 */}
      <div className="flex space-x-2">
        <div className="relative flex-1">
          <input
            type="text"
            placeholder="搜索数据文件..."
            className="w-full pl-9 pr-3 py-2 text-sm border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
          <svg className="absolute left-3 top-2.5 h-4 w-4 text-gray-400" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z" />
          </svg>
        </div>
        <button className="px-3 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-200 rounded-lg hover:bg-gray-50">
          上传文件
        </button>
      </div>

      {/* 文件列表 */}
      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        <div className="divide-y divide-gray-200">
          {['traffic_data.csv', 'environment_metrics.json', 'economic_indicators.xlsx'].map((file) => (
            <div key={file} className="flex items-center justify-between p-3 hover:bg-gray-50">
              <div className="flex items-center">
                <input
                  type="checkbox"
                  className="h-4 w-4 text-blue-600 rounded border-gray-300 focus:ring-blue-500"
                />
                <span className="ml-3 text-sm text-gray-700">{file}</span>
              </div>
              <span className="text-xs text-gray-500">2024-03-15</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export const FormPanel = ({ onClose }) => {
  const [selectedTab, setSelectedTab] = useState(0);

  return (
    <div className="h-full flex flex-col">
      {/* 面板头部 */}
      <div className="flex items-center justify-between p-4 border-b border-gray-200">
        <div className="flex items-center space-x-3">
          <button 
            onClick={onClose}
            className="p-1.5 hover:bg-gray-100 rounded-md transition-colors"
          >
            <CloseIcon />
          </button>
          <h2 className="font-medium text-gray-900">推演设置</h2>
        </div>
      </div>

      {/* 标签页导航 */}
      <Tab.Group onChange={setSelectedTab}>
        <Tab.List className="flex p-1 space-x-1 bg-gray-50/80 m-4 rounded-xl">
          {['推演参数', '场景设置', '重新分配'].map((category) => (
            <Tab
              key={category}
              className={({ selected }) =>
                `w-full py-2.5 text-sm font-medium leading-5 rounded-lg transition-colors
                 ${
                   selected
                     ? 'bg-white text-blue-600 shadow'
                     : 'text-gray-600 hover:bg-white/[0.12] hover:text-gray-900'
                 }
                `
              }
            >
              {category}
            </Tab>
          ))}
        </Tab.List>

        <Tab.Panels className="flex-1 overflow-y-auto">
          <Tab.Panel className="p-4 space-y-6">
            {/* 策略集选择 */}
            <section className="space-y-4">
              <h3 className="text-sm font-medium text-gray-900">策略集选择</h3>
              <StrategySetPanel />
            </section>

            {/* 实时数据选择 */}
            <section className="space-y-4">
              <h3 className="text-sm font-medium text-gray-900">实时数据选择</h3>
              <DataSelectionPanel />
            </section>
          </Tab.Panel>

          {/* 其他标签页面板 */}
          <Tab.Panel className="p-4">
            {/* 场景设置内容 */}
          </Tab.Panel>
          <Tab.Panel className="p-4">
            {/* 重新分配内容 */}
          </Tab.Panel>
        </Tab.Panels>
      </Tab.Group>

      {/* 底部操作栏 */}
      <div className="border-t border-gray-200 p-4 bg-white/80 backdrop-blur-sm">
        <button
          className="w-full py-2 px-4 bg-blue-600 text-white rounded-lg font-medium
                     hover:bg-blue-700 focus:ring-4 focus:ring-blue-200 transition-colors
                     disabled:opacity-50 disabled:cursor-not-allowed"
        >
          开始推演
        </button>
      </div>
    </div>
  );
}; 