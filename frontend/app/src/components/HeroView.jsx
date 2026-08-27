import { Calendar, GraduationCap, BookOpen, ClipboardList, LifeBuoy } from "lucide-react";
import Orb from "./Orb";
import { TOKENS } from "../styles/tokens";

const CHIPS = [
  { icon: Calendar, label: "Emploi du temps" },
  { icon: GraduationCap, label: "Résultats & notes" },
  { icon: BookOpen, label: "Bibliothèque" },
  { icon: ClipboardList, label: "Inscription" },
  { icon: LifeBuoy, label: "Support technique" },
];

export default function HeroView({ onSend }) {
  return (
    <div className="flex-1 flex flex-col items-center justify-center px-6 sm:px-10 text-center gap-7">
      <Orb size={96} floating />
      <div>
        <h1 className="brand-font text-3xl sm:text-[34px] font-semibold tracking-tight" style={{ color: TOKENS.textPrimary }}>
          ORIENT'IA{" "}
          <span style={{ backgroundImage: `linear-gradient(90deg, ${TOKENS.mint}, ${TOKENS.emerald})`, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>
            ISPM
          </span>
        </h1>
        <p className="mt-2.5 text-[14.5px]" style={{ color: TOKENS.textMuted }}>
          Ton assistant pour l'orientation, les filières et la vie étudiante.
        </p>
      </div>
      <div className="chip-scroll flex flex-wrap items-center justify-center gap-2 max-w-lg">
        {CHIPS.map(({ icon: Icon, label }) => (
          <button
            key={label}
            onClick={() => onSend(label)}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-full text-[12.5px] transition-transform hover:scale-[1.03]"
            style={{ background: TOKENS.glass, border: `1px solid ${TOKENS.glassBorder}`, color: TOKENS.textPrimary, backdropFilter: "blur(14px)" }}
          >
            <Icon size={14} style={{ color: TOKENS.mint }} />
            {label}
          </button>
        ))}
      </div>
    </div>
  );
}
