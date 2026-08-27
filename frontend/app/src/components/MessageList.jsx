import Bubble from "./Bubble";

export default function MessageList({ messages, isTyping, scrollRef }) {
  return (
    <div ref={scrollRef} className="msg-scroll flex-1 overflow-y-auto px-2 sm:px-4 py-5 flex flex-col gap-3">
      {messages.map((m) => (
        <Bubble key={m.id} msg={m} />
      ))}
      {isTyping && <Bubble msg={{ id: "typing", role: "bot", typing: true }} />}
    </div>
  );
}
