import React from 'react';

// 这是我们100%可控的工具栏
export const CustomToolbar = () => (
  <div id="toolbar-container" className="custom-quill-toolbar">
    <span className="ql-formats">
      <select className="ql-header" defaultValue="">
        <option value="1">标题 1</option>
        <option value="2">标题 2</option>
        <option value="3">标题 3</option>
        <option value="">正文</option>
      </select>
    </span>
    <span className="ql-formats">
      <button className="ql-bold"><i className="bi bi-type-bold"></i></button>
      <button className="ql-italic"><i className="bi bi-type-italic"></i></button>
      <button className="ql-underline"><i className="bi bi-type-underline"></i></button>
      <button className="ql-strike"><i className="bi bi-type-strikethrough"></i></button>
    </span>
    <span className="ql-formats">
      <button className="ql-list" value="ordered"><i className="bi bi-list-ol"></i></button>
      <button className="ql-list" value="bullet"><i className="bi bi-list-ul"></i></button>
      <button className="ql-indent" value="-1"><i className="bi bi-text-indent-left"></i></button>
      <button className="ql-indent" value="+1"><i className="bi bi-text-indent-right"></i></button>
    </span>
    <span className="ql-formats">
      <button className="ql-link"><i className="bi bi-link-45deg"></i></button>
      <button className="ql-blockquote"><i className="bi bi-quote"></i></button>
      <button className="ql-code-block"><i className="bi bi-code-slash"></i></button>
    </span>
    <span className="ql-formats">
      <button className="ql-clean"><i className="bi bi-eraser"></i></button>
    </span>
  </div>
);

export default CustomToolbar;