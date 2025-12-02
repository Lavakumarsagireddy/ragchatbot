import React from "react";

export default function Sidebar({ history, currentChat, onSelectChat, onDeleteChat, onNewChat }) {
  return (
    <div className="sidebar">
      <div className="logo">RAG Chatbot</div>

      <button className="new-chat-btn" onClick={onNewChat}>
        + New Chat
      </button>

      <div className="section small">History</div>

      <div className="chat-history">
        {history.map((chat) => (
          <div
            key={chat.id}
            className={`chat-item ${currentChat === chat.id ? "active" : ""}`}
          >
            <span className="chat-title" onClick={() => onSelectChat(chat)}>
              {chat.title}
            </span>

            <span
              className="delete-icon"
              onClick={() => onDeleteChat(chat.id)}
              title="Delete Chat"
            >
              🗑️
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
