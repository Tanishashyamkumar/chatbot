import { useEffect, useState } from "react";
import "./Chat.css";

function Chat({ user }) {
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  // 🔁 Load chat history
  useEffect(() => {
    fetch(`http://127.0.0.1:5000/history/${user}`)
      .then((res) => res.json())
      .then((data) => setHistory(data || []));
  }, [user]);

  const sendMessage = async () => {
    if (!message) return;

    const userMsg = message;
    setMessage("");
    setLoading(true);

    setMessages((prev) => [...prev, { role: "user", text: userMsg }]);

    const res = await fetch("http://127.0.0.1:5000/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        username: user,
        message: userMsg,
      }),
    });

    const data = await res.json();

    setMessages((prev) => [
      ...prev,
      { role: "bot", text: data.reply },
    ]);

    setLoading(false);
  };

  return (
    <div className="app-layout">
      {/* SIDEBAR */}
      <div className="sidebar">
        <h3>{user}</h3>

        <button className="new-chat" onClick={() => setMessages([])}>
          + New Chat
        </button>

        <div className="history">
          {history.map((h, i) => (
            <div key={i} className="history-item">
              {h.user.slice(0, 25)}...
            </div>
          ))}
        </div>
      </div>

      {/* CHAT AREA */}
      <div className="chat-container">
        <div className="chat-header">AI Chatbot</div>

        <div className="chat-box">
          {messages.map((m, i) => (
            <div key={i} className={`msg ${m.role}`}>
              {m.text}
            </div>
          ))}
          {loading && <div className="msg bot">Bot typing...</div>}
        </div>

        <div className="chat-input">
          <input
            placeholder="Type a message..."
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && sendMessage()}
          />
          <button onClick={sendMessage}>Send</button>
        </div>
      </div>
    </div>
  );
}

export default Chat;
