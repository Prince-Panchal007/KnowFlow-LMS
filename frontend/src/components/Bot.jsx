// src/components/Bot.jsx
import React, { useState } from "react";
import { useSelector } from "react-redux";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { FaRobot, FaTimes, FaPaperPlane, FaUserCircle } from "react-icons/fa";

export default function Bot() {
  let { userData } = useSelector((state) => state.user);
  const navigate = useNavigate();

  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    { from: "bot", text: "Hello! I’m your KnowFlow assistant. How can I help you today?" }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const toggleChat = () => {
    if (userData) {
      setIsOpen(!isOpen);
    } else {
      navigate("/signup");
    }
  };

  const sendMessage = async () => {
    if (!input.trim()) return;
    setMessages([...messages, { from: "user", text: input }]);
    setInput("");

    // Show loading dots
    setLoading(true);

    await axios
      .post("http://127.0.0.1:5000/bot/", { message: input })
      .then((res) => {
        console.log(res.data.message);
        setLoading(false);
        setMessages((prev) => [...prev, { from: "bot", text: res.data.message }]);
      })
      .catch((err) => {
        console.log(err);
      })
    // setTimeout(() => {
    //   setLoading(false);
    //   setMessages((prev) => [
    //     ...prev,
    //     { from: "bot", text: "Got it! I’ll get back to you soon." }
    //   ]);
    // }, 15000);
  };

  return (
    <>
      {!isOpen && (
        <button
          onClick={toggleChat}
          className="fixed bottom-6 right-6 bg-gray-600 hover:bg-purple-700 text-white p-4 rounded-full shadow-lg transition-all duration-300"
        >
          <FaRobot size={24} />
        </button>
      )}
      {isOpen && (
        <div className="fixed bottom-6 right-6 w-80 bg-gray-900 text-white rounded-lg shadow-2xl flex flex-col overflow-hidden border border-gray-700">
          <div className="bg-purple-600 p-3 flex justify-between items-center">
            <span className="font-bold">KnowFlow Assistant</span>
            <button onClick={toggleChat} className="hover:text-gray-300">
              <FaTimes />
            </button>
          </div>
          <div className="flex-1 overflow-y-auto p-3 space-y-3 max-h-96">
            {messages.map((msg, idx) => (
              <div
                key={idx}
                className={`p-2 rounded-lg max-w-xs flex items-center space-x-2 ${msg.from === "bot"
                    ? "bg-gray-800 self-start"
                    : "bg-purple-600 self-end ml-auto"
                  }`}
              >
                {msg.from === "bot" && (
                  <>
                    <FaRobot className="text-white w-5 h-5 flex-shrink-0" />
                    <span className="text-white font-semibold">Bot:</span>
                  </>
                )}
                {msg.from === "user" && (
                  <>
                    <FaUserCircle className="text-purple-300 w-5 h-5 flex-shrink-0" />
                    <span className="text-purple-200 font-semibold">You:</span>
                  </>
                )}
                <span>{msg.text}</span>
              </div>
            ))}
            {loading && (
              <div className="bg-gray-800 p-2 rounded-lg max-w-xs self-start flex space-x-1">
                <span className="dot bg-white w-2 h-2 rounded-full animate-bounce" style={{ animationDelay: "0s" }}></span>
                <span className="dot bg-white w-2 h-2 rounded-full animate-bounce" style={{ animationDelay: "0.2s" }}></span>
                <span className="dot bg-white w-2 h-2 rounded-full animate-bounce" style={{ animationDelay: "0.4s" }}></span>
              </div>
            )}
          </div>
          <div className="p-3 bg-gray-800 flex">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && sendMessage()}
              placeholder="Type your message..."
              className="flex-1 px-3 py-2 rounded-lg bg-gray-700 text-white focus:outline-none"
            />
            <button
              onClick={sendMessage}
              className="ml-2 bg-purple-600 hover:bg-purple-700 p-2 rounded-lg"
            >
              <FaPaperPlane />
            </button>
          </div>
        </div>
      )}
    </>
  );
}
