
import React, { useState } from "react";
import "./index.css";

import Sidebar from "./components/Sidebar";
import ChatWindow from "./components/ChatWindow";
import CreateIndexModal from "./components/CreateIndexModal";

const BACKEND_URL = "http://localhost:8000";

export default function App() {
  const [showModal, setShowModal] = useState(false);
  const [indexName, setIndexName] = useState("");
  const [currentChat, setCurrentChat] = useState(null);
  const [history, setHistory] = useState([]);
  const [messages, setMessages] = useState([]);
  const [uploading, setUploading] = useState(false);
  // uploaded state is stored per-chat inside history items (chat.uploaded)
  const [question, setQuestion] = useState("");
  const [loadingAnswer, setLoadingAnswer] = useState(false);
  const [loadingChat, setLoadingChat] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  // Load history on mount
  React.useEffect(() => {
    const saved = JSON.parse(localStorage.getItem("rag_chat_history")) || [];
    setHistory(saved);

    if (saved.length > 0) {
      const last = saved[saved.length - 1];
      setCurrentChat(last.id);
      setMessages(last.messages || []);
    }
  }, []);

  const saveHistory = (updated) => {
    setHistory(updated);
    localStorage.setItem("rag_chat_history", JSON.stringify(updated));
  };

  const getChatById = (id) => history.find((c) => c.id === id);

  const updateChat = (id, changes) => {
    const updated = history.map((c) => (c.id === id ? { ...c, ...changes } : c));
    saveHistory(updated);
    return updated;
  };

  const selectChat = async (chat) => {
    setLoadingChat(true); // Start loading
    setCurrentChat(chat.id);
    setMessages(chat.messages || []);
    setQuestion("");
    
    // Set the index on the backend when switching chats
    if (chat.title) {
      try {
        await fetch(`${BACKEND_URL}/set-index`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ index_name: chat.title }),
        });
      } catch (err) {
        console.error("Failed to set index:", err);
      }
    }
    
    setLoadingChat(false); // Stop loading
  };

  const handleNewChat = () => setShowModal(true);

  const deleteChat = (chatId) => {
    const updated = history.filter((c) => c.id !== chatId);

    saveHistory(updated);

    if (currentChat === chatId) {
      if (updated.length > 0) {
        const last = updated[updated.length - 1];
        setCurrentChat(last.id);
        setMessages(last.messages || []);
      } else {
        setCurrentChat(null);
        setMessages([]);
      }
    }
  };

  const createIndex = async () => {
    if (!indexName.trim()) return;

    setUploading(true);

    try {
      const res = await fetch(`${BACKEND_URL}/create-index`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ index_name: indexName }),
      });

      const data = await res.json();

      // If index already exists or is newly created, both are acceptable
      if (data.status === "success" || data.status === "error") {
        const chat = {
          id: Date.now(),
          title: indexName,
          messages: [],
          uploaded: false,
          indexReady: true, // Mark that index is ready (created or exists)
        };

        const updated = [...history, chat];
        saveHistory(updated);

        setCurrentChat(chat.id);
        setMessages([]);
        setIndexName("");
        setShowModal(false);

        alert(data.message);
      }
    } catch (err) {
      console.error(err);
      alert("Failed to create index!");
    } finally {
      setUploading(false);
    }
  };

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    if (!currentChat) {
      alert("Please create/select a chat (index) first.");
      return;
    }

    setUploading(true);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const chat = getChatById(currentChat);
      if (chat && chat.title) formData.append("index_name", chat.title);

      const res = await fetch(`${BACKEND_URL}/upload`, {
        method: "POST",
        body: formData,
      });

      await res.json();

      updateChat(currentChat, { uploaded: true });

      setUploading(false);
      alert("Upload Successful!");
    } catch (err) {
      console.error(err);
      setUploading(false);
      alert("Upload failed!");
    }
  };

  const sendMessage = async () => {
    if (!question.trim()) return;

    const chat = getChatById(currentChat);
    if (!currentChat || !chat) {
      alert("Please create/select a chat first.");
      return;
    }
    if (!chat.uploaded) {
      alert("Please upload a file for this chat before asking questions.");
      return;
    }

    const userMsg = { role: "user", content: question };

    setMessages((prev) => {
      const afterUser = [...prev, userMsg];
      const updatedHistory = history.map((c) =>
        c.id === currentChat ? { ...c, messages: afterUser } : c
      );
      saveHistory(updatedHistory);
      return afterUser;
    });

    setLoadingAnswer(true);

    try {
      const res = await fetch(`${BACKEND_URL}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: question, top_k: 5, index_name: chat.title }),
      });

      const data = await res.json();

      const botMsg = {
        role: "assistant",
        content: data.answer,
        chunks: data.chunks,
      };

      setMessages((prev) => {
        const updated = [...prev, botMsg];
        const updatedHistory = history.map((c) =>
          c.id === currentChat ? { ...c, messages: updated } : c
        );
        saveHistory(updatedHistory);
        return updated;
      });

      setQuestion("");
    } catch (err) {
      console.error(err);
    }

    setLoadingAnswer(false);
  };

  const activeChat = getChatById(currentChat);

  return (
    <div className={`layout ${!sidebarOpen ? 'sidebar-hidden' : ''}`}>
      <button className="sidebar-toggle" onClick={() => setSidebarOpen(!sidebarOpen)}>
        {sidebarOpen ? "←" : "→"}
      </button>

      {sidebarOpen && (
        <Sidebar
          history={history}
          currentChat={currentChat}
          onSelectChat={selectChat}
          onDeleteChat={deleteChat}
          onNewChat={handleNewChat}
        />
      )}

      <div className="main-area">
        <div className="upload-hint">
          {!currentChat && (
            <div className="section small">Create a new chat (index) to upload files.</div>
          )}
          {currentChat && <div className="section small">Index: {activeChat?.title}</div>}
        </div>

        <ChatWindow
          messages={messages}
          loadingAnswer={loadingAnswer}
          question={question}
          setQuestion={setQuestion}
          onSend={sendMessage}
          onUpload={handleUpload}
          uploadState={{ uploading, uploaded: activeChat?.uploaded }}
          activeIndexTitle={activeChat?.title}
          loadingChat={loadingChat}
        />
      </div>

      <CreateIndexModal
        visible={showModal}
        indexName={indexName}
        setIndexName={setIndexName}
        onCancel={() => setShowModal(false)}
        onCreate={createIndex}
        creating={uploading}
      />
    </div>
  );
}
