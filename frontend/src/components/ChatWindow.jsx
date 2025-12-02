import React, { useRef, useEffect } from "react";
import UploadIcon from "./UploadIcon";

export default function ChatWindow({
  messages,
  loadingAnswer,
  question,
  setQuestion,
  onSend,
  onUpload,
  uploadState,
  activeIndexTitle,
  loadingChat,
}) {
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <div className="chat-window">
      <div className="messages">
        {loadingChat && (
          <div className="bubble bot">
            <div className="loader small"></div> Loading chat...
          </div>
        )}

        {messages.length === 0 && !loadingChat && (
          <div className="empty-chat">Start by uploading a file or asking a question</div>
        )}

        {messages.map((m, i) => (
          <div key={i} className={`bubble ${m.role === "user" ? "user" : "bot"}`}>
            {m.content}

            {m.chunks && (
              <details className="chunk-list">
                <summary>Retrieved Chunks</summary>

                {m.chunks.map((c, idx) => (
                  <div key={idx} className="chunk-box">
                    <b>
                      Page {c.page} • Score {c.score.toFixed(3)}
                    </b>
                    <p>{c.content}</p>
                  </div>
                ))}
              </details>
            )}
          </div>
        ))}

        {loadingAnswer && (
          <div className="bubble bot">
            <div className="loader small"></div> Thinking...
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-area">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyPress={(e) => e.key === "Enter" && onSend()}
          disabled={!activeIndexTitle || !uploadState?.uploaded || loadingAnswer}
          placeholder={
            !activeIndexTitle
              ? "Create a chat first…"
              : !uploadState?.uploaded
              ? "Please upload a file for this chat first…"
              : "Ask something…"
          }
        />

        <UploadIcon
          onChange={onUpload}
          disabled={!activeIndexTitle || uploadState?.uploaded || uploadState?.uploading}
          uploading={uploadState?.uploading}
          uploaded={uploadState?.uploaded}
        />

        <button onClick={onSend} disabled={loadingAnswer || !activeIndexTitle || !uploadState?.uploaded || !question.trim()}>
          {loadingAnswer ? "..." : "Send"}
        </button>
      </div>
    </div>
  );
}
