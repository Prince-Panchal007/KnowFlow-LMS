import React, { useState } from "react";
import axios from "axios";

const TextAnswer = () => {
  const [inputText, setInputText] = useState("");
  const [generated, setGenerated] = useState(false);
  const [retrievedChunks, setRetrievedChunks] = useState([]);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");

  const handleGenerate = async () => {
    if (!inputText.trim()) return;

    try {
      const response = await axios.post("http://localhost:5000/generate/", {
        text: inputText,
      });
      console.log(response.data);
      setGenerated(true);
      setRetrievedChunks([]);
      setAnswer("");
    } catch (error) {
      console.error(error);
      alert("Error generating chunks");
    }
  };

  const handleAsk = async () => {
    if (!question.trim()) return;

    try {
      const response = await axios.post("http://localhost:5000/ask/", {
        question: question,
      });
      console.log(response.data);
      setRetrievedChunks(response.data.retrieved_chunks);
      setAnswer(`Generating......`);
      await axios.post("http://localhost:5000/summarize/", {question:question, chunks:response.data.retrieved_chunks})
      .then((res) => {
        setAnswer(res.data.message);
      })
    } catch (error) {
      console.error(error);
      alert("Error asking question");
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-tr from-gray-900 via-gray-800 to-black flex flex-col items-center p-6 font-sans">
      <h1 className="text-4xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-600 mb-8">
        {/* Smart Q&A Builder */}
        Study Helper: Ask from Text
      </h1>

      {/* Text Input */}
      <textarea
        value={inputText}
        onChange={(e) => setInputText(e.target.value)}
        placeholder="Paste your text here..."
        className="w-full max-w-3xl h-40 p-4 rounded-xl bg-gray-800 text-white placeholder-gray-400 shadow-lg focus:outline-none focus:ring-2 focus:ring-purple-500 mb-6 resize-none"
      />

      <button
        onClick={handleGenerate}
        className="px-6 py-3 rounded-xl bg-gradient-to-r from-purple-500 to-pink-500 hover:from-pink-500 hover:to-purple-500 transition-all text-white font-bold shadow-lg mb-8"
      >
        Generate
      </button>

      {/* Question Section */}
      {generated && (
        <div className="w-full max-w-3xl flex flex-col items-center">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question..."
            className="w-full p-4 rounded-xl bg-gray-700 text-white placeholder-gray-300 shadow-inner focus:outline-none focus:ring-2 focus:ring-pink-500 mb-4"
          />
          <button
            onClick={handleAsk}
            className="px-6 py-3 rounded-xl bg-gradient-to-r from-green-400 to-blue-500 hover:from-blue-500 hover:to-green-400 transition-all text-white font-bold shadow-lg mb-6"
          >
            Ask
          </button>
        </div>
      )}

      {/* Display Answer & Chunks */}
      {retrievedChunks.length > 0 && (
        <div className="w-full max-w-3xl flex flex-col mb-8">
          <div className="bg-gray-700 p-6 rounded-2xl shadow-lg mb-4 text-white">
            <p className="font-semibold mb-2">{answer}</p>
          </div>
          {retrievedChunks.map((chunk, idx) => (
            <div
              key={idx}
              className="bg-gray-800 p-4 rounded-xl shadow-inner mb-3 text-white"
            >
              {chunk}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default TextAnswer