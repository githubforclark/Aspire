import React from 'react';

const WelcomeGarden = () => {
  return (
    <div className="welcome-garden-container">
      <h1 className="garden-title">欢迎来到您的知识库</h1>
      <p className="garden-subtitle">
        以各种形式记录你的所学、所想
      </p>
      <div className="garden-steps">
        <div className="step-card">
          <div className="step-icon">
            <i className="bi bi-cloud-upload"></i>
          </div>
          <div className="step-title">步骤 1: 创建知识库</div>
          <div className="step-description">为你的知识命名</div>
        </div>
        <div className="step-card">
          <div className="step-icon">
            <i className="bi bi-cpu"></i>
          </div>
          <div className="step-title">步骤 2: 添加知识卡片</div>
          <div className="step-description">记录你的知识</div>
        </div>
        <div className="step-card">
          <div className="step-icon">
            <i className="bi bi-chat-quote"></i>
          </div>
          <div className="step-title">步骤 3: 卡片堆砌</div>
          <div className="step-description">各种知识相互堆砌</div>
        </div>
      </div>
    </div>
  );
};

export default WelcomeGarden;