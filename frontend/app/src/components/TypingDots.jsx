export default function TypingDots() {
  return (
    <div className="flex items-center gap-1.5 px-1 py-1">
      <span className="typing-dot" style={{ animationDelay: "0ms" }} />
      <span className="typing-dot" style={{ animationDelay: "160ms" }} />
      <span className="typing-dot" style={{ animationDelay: "320ms" }} />
    </div>
  );
}
