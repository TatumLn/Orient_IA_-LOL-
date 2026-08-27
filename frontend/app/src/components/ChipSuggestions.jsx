import { Calendar, GraduationCap, BookOpen, ClipboardList, LifeBuoy } from "lucide-react";
import { TOKENS } from "../styles/tokens";

const CHIPS = [
  { icon: Calendar, label: "Emploi du temps" },
  { icon: GraduationCap, label: "Résultats & notes" },
  { icon: BookOpen, label: "Bibliothèque" },
  { icon: ClipboardList, label: "Inscription" },
  { icon: LifeBuoy, label: "Support technique" },
];

export default function ChipSuggestions({ onSend }) {
  return (
    <div className="chip-scroll flex items-center gap-2 overflow-x-auto mb-3 pb-1">
      {CHIPS.map(({ icon: Icon, label }) => (
        <button
          key={label}
          onClick={() => onSend(label)}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-full text-[12px] whitespace-nowrap transition-transform hover:scale-[1.03]"
          style={{ background: TOKENS.glass, border: `1px solid ${TOKENS.glassBorder}`, color: TOKENS.textMuted, backdropFilter: "blur(14px)" }}
        >
          <Icon size={12} style={{ color: TOKENS.mint }} />
          {label}
        </button>
      ))}
    </div>
  );
}
