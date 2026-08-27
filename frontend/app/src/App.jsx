import React, { useMemo } from "react";
import { TOKENS } from "./styles/tokens";
import "./styles/animations.css";
import useChat from "./hooks/useChat";
import ChatHeader from "./components/ChatHeader";
import HeroView from "./components/HeroView";
import MessageList from "./components/MessageList";
import ChipSuggestions from "./components/ChipSuggestions";
import InputBar from "./components/InputBar";

export default function App() {
  const {
    messages, setInput, input, isTyping,
    scrollRef, inputRef,
    sendMessage, handleFileUpload, resetChat, handleSubmit, started,
  } = useChat();

  const particles = useMemo(
    () =>
      Array.from({ length: 26 }).map(() => ({
        left: Math.random() * 100,
        size: 2 + Math.random() * 3.5,
        duration: 7 + Math.random() * 9,
        delay: Math.random() * 10,
        drift: (Math.random() - 0.5) * 60,
      })),
    []
  );

  return (
    <div
      className="relative w-full h-screen overflow-hidden flex items-center justify-center px-3 sm:px-6 py-4 sm:py-8"
      style={{ background: `radial-gradient(ellipse at 50% -10%, ${TOKENS.bgDeep2} 0%, ${TOKENS.bgDeep} 60%)`, fontFamily: "'Inter', ui-sans-serif, system-ui, sans-serif" }}
    >
      <div className="blob blob-1" />
      <div className="blob blob-2" />
      <div className="blob blob-3" />
      <div className="grid-overlay" />
      <div className="scan-beam scan-beam-1" />
      <div className="scan-beam scan-beam-2" />

      <div className="absolute inset-0 overflow-hidden pointer-events-none z-0">
        {particles.map((p, i) => (
          <span key={i} className="particle" style={{ left: `${p.left}%`, width: p.size, height: p.size, animationDuration: `${p.duration}s`, animationDelay: `${p.delay}s`, "--drift": `${p.drift}px` }} />
        ))}
      </div>

      <div className="vignette" />

      <div className="relative z-10 w-full max-w-2xl h-full flex flex-col">
        <ChatHeader started={started} onReset={resetChat} />

        {!started ? (
          <HeroView onSend={sendMessage} />
        ) : (
          <>
            <MessageList messages={messages} isTyping={isTyping} scrollRef={scrollRef} />
            <div className="px-1 sm:px-2 pb-5 sm:pb-8 pt-2 shrink-0">
              <ChipSuggestions onSend={sendMessage} />
              <InputBar
                input={input}
                setInput={setInput}
                onSubmit={handleSubmit}
                onFileUpload={handleFileUpload}
                inputRef={inputRef}
              />
            </div>
          </>
        )}
      </div>
    </div>
  );
}
