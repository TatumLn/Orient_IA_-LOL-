import { TOKENS, LOGO_SRC } from "../styles/tokens";

export default function Orb({ size = 64, floating = false }) {
  return (
    <div className={`relative flex flex-col items-center shrink-0 ${floating ? "orb-float" : ""}`} style={{ width: size }}>
      <div
        className="relative flex items-center justify-center rounded-full"
        style={{
          width: size,
          height: size,
          background: `radial-gradient(circle at 32% 26%, rgba(255,255,255,0.95), ${TOKENS.mint} 32%, ${TOKENS.emerald} 62%, ${TOKENS.teal} 100%)`,
          boxShadow: "0 18px 40px -8px rgba(16,185,129,0.55), inset 0 2px 8px rgba(255,255,255,0.55), inset 0 -12px 20px rgba(6,21,15,0.35)",
        }}
      >
        <div
          className="absolute inset-0 rounded-full orb-pulse"
          style={{ boxShadow: `0 0 ${size * 0.7}px ${size * 0.1}px rgba(52,211,153,0.35)` }}
        />
        <div
          className="absolute rounded-full pointer-events-none"
          style={{
            width: size * 0.4, height: size * 0.26, top: size * 0.12, left: size * 0.16,
            background: "rgba(255,255,255,0.6)", filter: "blur(2px)", transform: "rotate(-20deg)",
          }}
        />
        <div
          className="relative rounded-full flex items-center justify-center overflow-hidden"
          style={{ width: size * 0.7, height: size * 0.7, background: "rgba(255,255,255,0.92)", boxShadow: "inset 0 1px 3px rgba(0,0,0,0.12)" }}
        >
          <img src={LOGO_SRC} alt="Logo ISPM" style={{ width: "100%", height: "100%", objectFit: "contain", padding: size * 0.07 }} draggable={false} />
        </div>
      </div>
      {floating && (
        <div className="rounded-full mt-2" style={{ width: size * 0.75, height: size * 0.16, background: "radial-gradient(ellipse, rgba(110,231,183,0.4), transparent 72%)", filter: "blur(3px)" }} />
      )}
    </div>
  );
}
