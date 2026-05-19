"use client";

import { useState, useRef, useEffect } from "react";
import { chatWithAstrologer } from "@/lib/api";

interface Message {
  role: "user" | "assistant";
  content: string;
}

const SUGGESTIONS = [
  "What does my Moon in Kanya mean?",
  "Tell me about Rahu in the 7th house",
  "What remedies help during Sade Sati?",
  "How does Saturn Mahadasha affect career?",
];

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async (text: string) => {
    if (!text.trim() || loading) return;

    const userMsg: Message = { role: "user", content: text.trim() };
    const updated = [...messages, userMsg];
    setMessages(updated);
    setInput("");
    setLoading(true);

    try {
      const res = await chatWithAstrologer({
        message: text.trim(),
        history: updated.slice(-10).map((m) => ({
          role: m.role,
          content: m.content,
        })),
      });
      setMessages([...updated, { role: "assistant", content: res.reply }]);
    } catch {
      setMessages([
        ...updated,
        {
          role: "assistant",
          content: "I apologize, but I'm unable to respond right now. Please try again in a moment.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    sendMessage(input);
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-8 flex flex-col" style={{ height: "calc(100vh - 8rem)" }}>
      <div className="text-center mb-6">
        <h1 className="font-heading text-3xl font-bold">
          AI <span className="text-purple-soft">Astrologer</span>
        </h1>
        <p className="text-gray-600 text-sm mt-1">
          Ask about your chart, dashas, remedies, and Vedic guidance.
        </p>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-4 mb-4 pr-1">
        {messages.length === 0 && (
          <div className="text-center py-12">
            <span className="text-6xl block mb-4">🔮</span>
            <p className="text-gray-500 mb-6">Begin your consultation with the AI Vedic Astrologer</p>
            <div className="flex flex-wrap justify-center gap-2">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  onClick={() => sendMessage(s)}
                  className="text-sm bg-purple-soft/10 text-purple-soft px-4 py-2 rounded-full hover:bg-purple-soft/20 transition-colors"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
            <div
              className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                msg.role === "user"
                  ? "bg-purple-soft text-white rounded-br-sm"
                  : "card-sacred rounded-bl-sm"
              }`}
            >
              <p className="text-sm leading-relaxed whitespace-pre-line">{msg.content}</p>
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="card-sacred rounded-2xl rounded-bl-sm px-4 py-3">
              <div className="flex gap-1">
                <span className="w-2 h-2 bg-purple-soft/40 rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                <span className="w-2 h-2 bg-purple-soft/40 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                <span className="w-2 h-2 bg-purple-soft/40 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
              </div>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <form onSubmit={handleSubmit} className="flex gap-3">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask the AI Astrologer..."
          className="flex-1 border rounded-full px-5 py-3 focus:ring-2 focus:ring-purple-soft focus:border-transparent"
          disabled={loading}
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="bg-gold-warm text-indigo-sacred font-bold px-6 py-3 rounded-full hover:bg-yellow-400 transition-all disabled:opacity-50"
        >
          Send
        </button>
      </form>
    </div>
  );
}
