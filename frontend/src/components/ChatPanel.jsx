import React, { useEffect, useRef, useState } from "react";
import { PaperPlaneTilt, Robot, User } from "@phosphor-icons/react";
import { API, getToken, api } from "@/lib/api";

export default function ChatPanel({ datasetId }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [streaming, setStreaming] = useState(false);
  const [streamBuf, setStreamBuf] = useState("");
  const esRef = useRef(null);
  const scrollRef = useRef(null);

  useEffect(() => {
    api.get(`/datasets/${datasetId}/chat-history`).then((r) => setMessages(r.data || []));
  }, [datasetId]);

  useEffect(() => {
    if (scrollRef.current) scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
  }, [messages, streamBuf]);

  function send(e) {
    e?.preventDefault?.();
    const text = input.trim();
    if (!text || streaming) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", content: text, id: `u-${Date.now()}` }]);
    setStreaming(true);
    setStreamBuf("");

    const url = `${API}/datasets/${datasetId}/chat/stream?token=${encodeURIComponent(getToken())}&message=${encodeURIComponent(text)}`;
    const es = new EventSource(url);
    esRef.current = es;
    let acc = "";
    es.onmessage = (ev) => {
      try {
        const data = JSON.parse(ev.data);
        if (data.chunk) {
          acc += data.chunk;
          setStreamBuf(acc);
        }
        if (data.done) {
          es.close();
          setMessages((m) => [...m, { role: "assistant", content: acc, id: data.id }]);
          setStreamBuf("");
          setStreaming(false);
        }
      } catch {}
    };
    es.onerror = () => {
      es.close();
      setStreaming(false);
      if (acc) setMessages((m) => [...m, { role: "assistant", content: acc, id: `a-${Date.now()}` }]);
      setStreamBuf("");
    };
  }

  return (
    <div className="border border-[#262626] bg-[#050505] flex flex-col h-full min-h-[480px]" data-testid="chat-panel">
      <header className="px-4 py-3 border-b border-[#262626] flex items-center justify-between">
        <div>
          <div className="text-[10px] font-mono uppercase tracking-[0.25em] text-[#FF4500]">conversation</div>
          <h3 className="font-display font-bold text-base tracking-tight">Chat with dataset</h3>
        </div>
        <span className="font-mono text-[10px] uppercase tracking-[0.2em] text-[#666]">gemini-2.5-flash</span>
      </header>

      <div ref={scrollRef} className="flex-1 overflow-y-auto px-4 py-4 space-y-4" data-testid="chat-messages">
        {messages.length === 0 && !streamBuf && (
          <div className="text-[#666] text-sm font-mono">
            <p className="text-[#FF4500] mb-2">[ READY ]</p>
            Ask anything about this dataset.
            <ul className="mt-3 space-y-1 text-[#888] text-xs">
              <li>· What are the top trends?</li>
              <li>· Where are the biggest anomalies?</li>
              <li>· Forecast the main metric for next month.</li>
            </ul>
          </div>
        )}
        {messages.map((m) => (
          <Bubble key={m.id} role={m.role} content={m.content} />
        ))}
        {streamBuf && <Bubble role="assistant" content={streamBuf + "▍"} />}
      </div>

      <form onSubmit={send} className="border-t border-[#262626] p-3 flex gap-2" data-testid="chat-form">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={streaming}
          placeholder={streaming ? "[ analyzing... ]" : "Ask DataSage…"}
          className="flex-1 bg-[#0a0a0a] border border-[#262626] focus:border-[#FF4500] px-3 py-2 text-sm font-mono text-white placeholder:text-[#555] outline-none"
          data-testid="chat-input"
        />
        <button
          type="submit"
          disabled={streaming || !input.trim()}
          className="bg-[#FF4500] hover:bg-white hover:text-[#FF4500] text-white px-4 disabled:opacity-40 disabled:cursor-not-allowed transition-colors flex items-center gap-2 text-sm font-mono uppercase tracking-[0.15em]"
          data-testid="chat-send"
        >
          <PaperPlaneTilt size={14} weight="bold" />
          Send
        </button>
      </form>
    </div>
  );
}

function Bubble({ role, content }) {
  const isUser = role === "user";
  return (
    <div className={`flex gap-3 ${isUser ? "justify-end" : "justify-start"}`}>
      {!isUser && (
        <div className="w-7 h-7 border border-[#262626] flex items-center justify-center shrink-0">
          <Robot size={14} weight="bold" className="text-[#FF4500]" />
        </div>
      )}
      <div
        className={`max-w-[85%] px-3 py-2 border ${
          isUser
            ? "bg-[#FF4500] text-white border-[#FF4500]"
            : "bg-[#0d0d0d] border-[#262626] text-[#e8e8e8]"
        }`}
      >
        <pre className={`whitespace-pre-wrap break-words text-sm leading-relaxed ${isUser ? "font-sans" : "font-mono"}`}>
          {content}
        </pre>
      </div>
      {isUser && (
        <div className="w-7 h-7 border border-[#262626] flex items-center justify-center shrink-0">
          <User size={14} weight="bold" />
        </div>
      )}
    </div>
  );
}
