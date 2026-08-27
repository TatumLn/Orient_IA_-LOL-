import TypingDots from "./TypingDots";
import { TOKENS } from "../styles/tokens";

function formatTime(date) {
  return date.toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" });
}

export default function Bubble({ msg }) {
  const isUser = msg.role === "user";
  return (
    <div className={`w-full flex ${isUser ? "justify-end" : "justify-start"} fade-in-up`}>
      <div
        className={`max-w-[80%] sm:max-w-[70%] px-4 py-3 text-[14px] leading-relaxed ${isUser ? "rounded-2xl rounded-br-md" : "rounded-2xl rounded-bl-md"}`}
        style={
          isUser
            ? { background: `linear-gradient(135deg, ${TOKENS.emerald}, ${TOKENS.teal})`, color: "#06150F", fontWeight: 500 }
            : { background: TOKENS.glass, border: `1px solid ${TOKENS.glassBorder}`, color: TOKENS.textPrimary, backdropFilter: "blur(16px)" }
        }
      >
        {msg.typing ? (
          <TypingDots />
        ) : (
          <>
            <p className="whitespace-pre-wrap">{msg.text}</p>
            {msg.sources && msg.sources.length > 0 && (
              <div className="mt-2 flex flex-wrap gap-1">
                {msg.sources.map((s) => (
                  <span key={s} className="text-[10px] px-1.5 py-0.5 rounded-full" style={{ background: "rgba(110,231,183,0.15)", color: TOKENS.mint }}>
                    {s}
                  </span>
                ))}
              </div>
            )}
            <span className="block mt-1.5 text-[10px] tracking-wide" style={{ color: isUser ? "rgba(6,21,15,0.55)" : TOKENS.textMuted }}>
              {formatTime(msg.time)}
            </span>
          </>
        )}
      </div>
    </div>
  );
}
