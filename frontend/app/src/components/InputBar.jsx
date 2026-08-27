import { useRef } from "react";
import { Send, Plus, Paperclip, Mic, Sparkles } from "lucide-react";
import { TOKENS } from "../styles/tokens";

export default function InputBar({ input, setInput, onSubmit, onFileUpload, inputRef }) {
  const fileInputRef = useRef(null);

  return (
    <div className="px-1 sm:px-2 pb-5 sm:pb-8 pt-2 shrink-0">
      <form
        onSubmit={onSubmit}
        className="flex items-center gap-2 rounded-full px-3 py-2"
        style={{ background: "rgba(255,255,255,0.05)", border: `1px solid ${TOKENS.glassBorder}`, backdropFilter: "blur(18px)" }}
      >
        <input type="file" ref={fileInputRef} onChange={onFileUpload} accept="image/*" className="hidden" />
        <button type="button" onClick={() => fileInputRef.current?.click()} className="p-2 rounded-full transition-colors shrink-0" style={{ color: TOKENS.textMuted }} aria-label="Ajouter une pièce jointe">
          <Plus size={18} />
        </button>
        <input
          ref={inputRef}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Pose ta question à l'assistant ISPM ou scanne ton bulletin..."
          className="flex-1 bg-transparent outline-none text-[14px]"
          style={{ color: TOKENS.textPrimary }}
        />
        <button type="button" onClick={() => fileInputRef.current?.click()} className="p-2 rounded-full shrink-0 hidden sm:block" style={{ color: TOKENS.textMuted }} aria-label="Joindre un fichier">
          <Paperclip size={16} />
        </button>
        <button type="button" className="p-2 rounded-full shrink-0 hidden sm:block" style={{ color: TOKENS.textMuted }} aria-label="Message vocal">
          <Mic size={16} />
        </button>
        <button
          type="submit"
          disabled={!input.trim()}
          className="flex items-center justify-center w-9 h-9 rounded-full shrink-0 transition-opacity"
          style={{ background: `linear-gradient(135deg, ${TOKENS.emerald}, ${TOKENS.teal})`, opacity: input.trim() ? 1 : 0.4 }}
          aria-label="Envoyer"
        >
          <Send size={15} color="#06150F" />
        </button>
      </form>
      <p className="flex items-center justify-center gap-1.5 mt-3 text-[10.5px]" style={{ color: TOKENS.textMuted }}>
        <Sparkles size={11} />
        Réponses générées automatiquement — vérifie les infos sensibles auprès de la scolarité.
      </p>
    </div>
  );
}
