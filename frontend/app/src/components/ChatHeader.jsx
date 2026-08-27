import { RotateCcw } from "lucide-react";
import Orb from "./Orb";
import { TOKENS } from "../styles/tokens";

export default function ChatHeader({ started, onReset }) {
  return (
    <div className="flex items-center justify-between px-1 sm:px-2 py-4 shrink-0">
      <div className="flex items-center gap-2.5 pl-1.5 pr-4 py-1.5 rounded-full" style={{ background: "rgba(255,255,255,0.04)", backdropFilter: "blur(14px)" }}>
        <Orb size={34} />
        <div className="leading-tight">
          <p className="brand-font text-[14px] font-semibold" style={{ color: TOKENS.textPrimary }}>Assistant ISPM</p>
          <div className="flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full" style={{ background: TOKENS.emerald }} />
            <span className="text-[11px]" style={{ color: TOKENS.textMuted }}>En ligne</span>
          </div>
        </div>
      </div>
      {started && (
        <button
          onClick={onReset}
          className="flex items-center gap-1.5 px-3.5 py-2 rounded-full text-[12px] transition-transform hover:scale-[1.03]"
          style={{ color: TOKENS.textMuted, background: TOKENS.glass, border: `1px solid ${TOKENS.glassBorder}`, backdropFilter: "blur(14px)" }}
        >
          <RotateCcw size={13} />
          Nouvelle conversation
        </button>
      )}
    </div>
  );
}
