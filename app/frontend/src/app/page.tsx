
"use client";

import { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { BookOpen, MessageSquare, Send, ChevronRight, ChevronLeft, Menu } from 'lucide-react';

// Types
type Verse = {
  book: string;
  chapter: number;
  verse: number;
  kjv: string;
  cuv: string;
};

type ChatMessage = {
  role: 'user' | 'assistant';
  content: string;
  sources?: any[];
};

export default function Home() {
  const [book, setBook] = useState("Genesis");
  const [chapter, setChapter] = useState(1);
  const [verses, setVerses] = useState<Verse[]>([]);
  const [chatOpen, setChatOpen] = useState(false);

  // Chat State
  const [messages, setMessages] = useState<ChatMessage[]>([{ role: 'assistant', content: 'Hello! I am your AI Bible Assistant. Ask me anything about the scripture.' }]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  // Fetch Chapter
  useEffect(() => {
    axios.get(`/api/bible/${book}/${chapter}`)
      .then(res => setVerses(res.data))
      .catch(err => console.error("Failed to fetch chapter", err));
  }, [book, chapter]);

  // Scroll Chat
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMsg: ChatMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const res = await axios.post('/api/chat', { question: userMsg.content });
      const aiMsg: ChatMessage = {
        role: 'assistant',
        content: res.data.answer,
        sources: res.data.sources
      };
      setMessages(prev => [...prev, aiMsg]);
    } catch (error) {
      setMessages(prev => [...prev, { role: 'assistant', content: "Sorry, I encountered an error. Is the backend running?" }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex h-screen bg-slate-50 text-slate-900 font-sans overflow-hidden">

      {/* Sidebar / Navigation (Simple for MVP) */}
      <div className="w-64 bg-slate-900 text-white flex-col hidden md:flex border-r border-slate-800">
        <div className="p-4 font-bold text-xl flex items-center gap-2">
          <BookOpen className="text-yellow-500" />
          Bible AI
        </div>
        <div className="flex-1 overflow-y-auto p-4">
          <div className="text-xs font-semibold text-slate-400 uppercase mb-2">Navigation</div>
          {/* Mock Book List - in real app would generate from data */}
          <div className="space-y-1">
            {['Genesis', 'Exodus', 'Psalms', 'John', 'Romans', 'Revelation'].map(b => (
              <button
                key={b}
                onClick={() => { setBook(b); setChapter(1); }}
                className={`w-full text-left px-3 py-2 rounded ${book === b ? 'bg-slate-800 text-yellow-400' : 'hover:bg-slate-800'}`}
              >
                {b}
              </button>
            ))}
            <div className="text-xs text-slate-600 mt-2 px-3">...more books would comply here</div>
          </div>
        </div>
      </div>

      {/* Main Content: Bible Reader */}
      <div className="flex-1 flex flex-col h-full overflow-hidden relative">
        {/* Header */}
        <div className="h-16 border-b bg-white flex items-center justify-between px-6 shadow-sm z-10">
          <div className="flex items-center gap-4">
            <h1 className="text-2xl font-serif font-bold text-slate-800">{book} {chapter}</h1>
            <div className="flex gap-1">
              <button
                onClick={() => setChapter(Math.max(1, chapter - 1))}
                className="p-1 hover:bg-slate-100 rounded"
              >
                <ChevronLeft size={20} />
              </button>
              <button
                onClick={() => setChapter(chapter + 1)}
                className="p-1 hover:bg-slate-100 rounded"
              >
                <ChevronRight size={20} />
              </button>
            </div>
          </div>
          <button
            onClick={() => setChatOpen(!chatOpen)}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-full shadow hover:bg-blue-700 transition"
          >
            <MessageSquare size={18} />
            {chatOpen ? 'Hide AI' : 'Ask AI'}
          </button>
        </div>

        {/* Reader Area */}
        <div className="flex-1 overflow-y-auto p-6 md:p-12 bg-[#FDFBF7]">
          <div className="max-w-3xl mx-auto space-y-6">
            {verses.length > 0 ? verses.map((v) => (
              <div key={v.verse} className="group relative">
                <span className="absolute -left-8 text-xs text-slate-400 font-mono mt-1 w-6 text-right">{v.verse}</span>
                <div className="space-y-1">
                  {/* KJV */}
                  <p className="text-lg leading-relaxed font-serif text-slate-800">{v.kjv}</p>
                  {/* CUV */}
                  <p className="text-base leading-relaxed text-slate-600 font-light">{v.cuv}</p>
                </div>
              </div>
            )) : (
              <div className="text-center py-20 text-slate-400">Loading scripture...</div>
            )}
          </div>
        </div>
      </div>

      {/* AI Chat Sidebar (Overlay/Panel) */}
      {chatOpen && (
        <div className="w-96 bg-white border-l shadow-2xl flex flex-col z-20 absolute right-0 top-0 bottom-0 md:relative">
          <div className="p-4 border-b bg-slate-50 flex justify-between items-center">
            <h2 className="font-bold flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-green-500"></span>
              AI Pastor
            </h2>
            <button onClick={() => setChatOpen(false)} className="md:hidden text-slate-400">Close</button>
          </div>

          <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-slate-50">
            {messages.map((m, i) => (
              <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-[85%] rounded-2xl px-4 py-3 ${m.role === 'user'
                    ? 'bg-blue-600 text-white rounded-br-none'
                    : 'bg-white border shadow-sm rounded-bl-none text-slate-700'
                  }`}>
                  <div className="whitespace-pre-wrap text-sm">{m.content}</div>

                  {/* Sources Preview */}
                  {m.sources && m.sources.length > 0 && (
                    <div className="mt-3 pt-3 border-t border-slate-100 text-xs">
                      <div className="font-semibold text-slate-500 mb-1">Sources:</div>
                      {m.sources.map((s, idx) => (
                        <div key={idx} className="mb-2 last:mb-0">
                          <span className="font-medium text-blue-600">{s.book} {s.chapter}:{s.verse}</span>
                          <div className="text-slate-400 truncate">{s.text}</div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}
            {loading && (
              <div className="flex justify-start">
                <div className="bg-white border px-4 py-3 rounded-2xl rounded-bl-none text-slate-400 text-sm italic">
                  Thinking...
                </div>
              </div>
            )}
            <div ref={chatEndRef} />
          </div>

          <div className="p-4 border-t bg-white">
            <div className="flex gap-2">
              <input
                value={input}
                onChange={e => setInput(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && sendMessage()}
                placeholder="Ask about this chapter..."
                className="flex-1 px-4 py-2 border rounded-full focus:outline-none focus:ring-2 focus:ring-blue-100 bg-slate-50"
              />
              <button
                onClick={sendMessage}
                disabled={loading}
                className="p-2 bg-blue-600 text-white rounded-full hover:bg-blue-700 disabled:opacity-50"
              >
                <Send size={18} />
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
