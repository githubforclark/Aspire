import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

// 添加发送图标组件
const SendIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" d="M6 12 3.269 3.125A59.769 59.769 0 0 1 21.485 12 59.768 59.768 0 0 1 3.27 20.875L5.999 12Zm0 0h7.5" />
  </svg>
);

export const ChatPanel = () => {
  const [message, setMessage] = useState('');
  
  const handleSubmit = () => {
    if (!message.trim()) return;
    // TODO: 处理消息发送
    setMessage('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };
  
  return (
    <motion.div 
      initial={{ y: 100 }}
      animate={{ y: 0 }}
      className="fixed bottom-0 left-0 right-0 mx-auto max-w-3xl px-4 pb-4"
    >
      <div className="relative">
        <div className="absolute inset-0 bg-gradient-to-r from-white via-transparent to-white pointer-events-none" />
        
        <div className="relative bg-white/80 backdrop-blur-md border border-gray-200 rounded-2xl shadow-lg">
          <div className="p-4">
            <textarea
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="推演指令..."
              className="w-full resize-none bg-transparent border-0 focus:ring-0 p-2 h-12
                       placeholder:text-gray-400 focus:outline-none"
              rows={1}
            />
            
            <div className="absolute right-4 bottom-4">
              <button 
                onClick={handleSubmit}
                disabled={!message.trim()}
                className="p-2 text-blue-600 hover:bg-blue-50 rounded-full transition-colors
                         disabled:opacity-50 disabled:cursor-not-allowed"
                title="发送消息"
              >
                <SendIcon />
              </button>
            </div>
          </div>
        </div>
      </div>
    </motion.div>
  );
}; 