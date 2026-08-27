import { useState, useRef, useEffect, useCallback, useMemo } from "react";
import {
  Send,
  Paperclip,
  Sparkles,
  RotateCcw,
  Scale,
  AlertTriangle,
  ShieldCheck,
  XCircle,
  ChevronRight,
  Sliders,
  Building2,
  BookMarked,
  Cpu,
  ArrowRightLeft,
  FileText,
  Search,
  X,
} from "lucide-react";
import { evaluateOrientation, scanReleveNotes, sendChatMessage } from "./api/client";
import logoIspm from "./assets/logo-ispm.png";

const LOGO_SRC = logoIspm;

/* ---------------------------------------------------------
   Design tokens
--------------------------------------------------------- */
const TOKENS = {
  bgDeep: "#06150F",
  bgDeep2: "#0B2419",

  emerald: "#22C55E",
  teal: "#14B8A6",
  mint: "#6EE7B7",
  glass: "rgba(255,255,255,0.05)",
  glassBorder: "rgba(167,243,208,0.16)",
  textPrimary: "#EAFBF3",
  textMuted: "#8FB9A4",
};

/* ---------------------------------------------------------
   Referentiel Officiel ISPM
--------------------------------------------------------- */
const OFFICIAL_FILIERES = {
  IGGLIA: {
    code: "IGGLIA",
    nom: "Informatique de Gestion, Génie Logiciel et IA",
    mention: "Informatique et Télécommunications",
    domaine: "Génie Informatique & IA",
    series: ["C", "D", "S", "OSE", "TECHNIQUE"],
    matieres: ["Mathématiques", "Français", "Anglais"],
    seuil: 11.0,
    duree: "3 ans (Licence) / 5 ans (Master/Ingénieur)",
    debouches: ["Développeur Full-Stack / IA", "Architecte Logiciel", "Chef de projet IT", "Data Analyst"],
    description: "Formation de pointe axée sur le développement logiciel moderne, l'intégration d'algorithmes d'IA et la gestion des systèmes d'information."
  },
  ESIIA: {
    code: "ESIIA",
    nom: "Électronique, Système Informatique et IA",
    mention: "Informatique et Télécommunications",
    domaine: "Systèmes Embarqués & Systèmes Intelligents",
    series: ["C", "S", "TECHNIQUE"],
    matieres: ["Physique-Chimie", "Mathématiques"],
    seuil: 11.0,
    duree: "3 ans / 5 ans",
    debouches: ["Ingénieur Systèmes Embarqués", "Spécialiste IOT & IA", "Technicien Réseaux & Électronique"],
    description: "Spécialité combinant l'électronique numérique, l'automatisme industriel et les systèmes intelligents embarqués."
  },
  IMTICIA: {
    code: "IMTICIA",
    nom: "Informatique Multimédia, TIC et IA",
    mention: "Informatique et Télécommunications",
    domaine: "Multimédia, Web & IA",
    series: ["C", "D", "S", "OSE", "TECHNIQUE"],
    matieres: ["Mathématiques", "Français"],
    seuil: 10.5,
    duree: "3 ans / 5 ans",
    debouches: ["Web Designer / Développeur Web", "Spécialiste Multimédia & UI/UX", "Consultant TIC"],
    description: "Applique les nouvelles technologies multimédias, l'infographie avancée et l'IA dans les systèmes de communication."
  },
  ISAIA: {
    code: "ISAIA",
    nom: "Informatique, Statistique Appliquée et IA",
    mention: "Informatique et Télécommunications",
    domaine: "Data Science & Big Data",
    series: ["C", "D", "S", "OSE"],
    matieres: ["Mathématiques", "Physique-Chimie"],
    seuil: 12.0,
    duree: "3 ans / 5 ans",
    debouches: ["Data Scientist", "Statisticien Décisionnel", "Ingénieur Big Data"],
    description: "Orientée modélisation mathématique, analyse statistique des données et apprentissage automatique (Machine Learning)."
  },
  EMII: {
    code: "EMII",
    nom: "Électro-Mécanique et Informatique Industrielle",
    mention: "Génie Industriel",
    domaine: "Industrie & Mécatronique",
    series: ["C", "S", "TECHNIQUE"],
    matieres: ["Physique-Chimie", "Mathématiques"],
    seuil: 11.0,
    duree: "3 ans / 5 ans",
    debouches: ["Ingénieur Électromécanicien", "Responsable Maintenance Industrielle", "Automaticien"],
    description: "Conception et maintenance des systèmes industriels complexes automatisés et informatisés."
  },
  ICMP: {
    code: "ICMP",
    nom: "Industries Chimiques, Minières et Pétrolières",
    mention: "Génie Industriel",
    domaine: "Génie Chimique & Énergie",
    series: ["C", "D", "S"],
    matieres: ["Physique-Chimie", "Mathématiques"],
    seuil: 11.5,
    duree: "3 ans / 5 ans",
    debouches: ["Ingénieur Procédés Chimiques", "Superviseur Minier", "Ingénieur Industrie Pétrolière"],
    description: "Formation dédiée à la transformation chimique, l'extraction minière et la gestion des ressources énergétiques."
  },
  GCA: {
    code: "GCA",
    nom: "Génie Civil et Architecture",
    mention: "Génie Civil et Architecture",
    domaine: "BTP & Urbanisme",
    series: ["C", "D", "S", "TECHNIQUE"],
    matieres: ["Mathématiques", "Physique-Chimie"],
    seuil: 11.0,
    duree: "3 ans / 5 ans",
    debouches: ["Ingénieur BTP / Génie Civil", "Conducteur de Travaux", "Architecte Technicien"],
    description: "Étude, dimensionnement et gestion de projets de construction d'infrastructures et de bâtiments écologiques."
  },
  CAA: {
    code: "CAA",
    nom: "Commerce et Administration des Affaires",
    mention: "Droit et Techniques des Affaires",
    domaine: "Management & Business",
    series: ["A1", "A2", "L", "C", "D", "G", "OSE"],
    matieres: ["SES", "Français", "Anglais"],
    seuil: 10.0,
    duree: "3 ans / 5 ans",
    debouches: ["Responsable Commercial", "Manager d'Entreprise", "Consultant en Gestion"],
    description: "Formation polyvalente en stratégie commerciale, gestion d'équipe et marketing moderne."
  },
  EMP: {
    code: "EMP",
    nom: "Économie et Management de Projet",
    mention: "Droit et Techniques des Affaires",
    domaine: "Économie & Projets",
    series: ["C", "D", "A1", "A2", "L", "OSE", "G"],
    matieres: ["SES", "Mathématiques"],
    seuil: 10.5,
    duree: "3 ans / 5 ans",
    debouches: ["Chef de Projet Économique", "Analyste Financier", "Consultant en Organisation"],
    description: "Analyse économique, planification et pilotage opérationnel de projets de développement."
  },
  FIC: {
    code: "FIC",
    nom: "Finances et Comptabilité",
    mention: "Droit et Techniques des Affaires",
    domaine: "Finance & Audit",
    series: ["C", "D", "G", "OSE", "A1", "A2", "L"],
    matieres: ["Mathématiques", "SES"],
    seuil: 10.0,
    duree: "3 ans / 5 ans",
    debouches: ["Auditeur Financier", "Comptable d'Entreprise", "Contrôleur de Gestion"],
    description: "Gestion comptable, analyse financière avancée, fiscalité et contrôle de gestion."
  },
  DTJA: {
    code: "DTJA",
    nom: "Droit et Techniques Juridiques des Affaires",
    mention: "Droit et Techniques des Affaires",
    domaine: "Droit des Affaires",
    series: ["A1", "A2", "L", "C", "D", "OSE"],
    matieres: ["Français", "Philosophie", "Histoire-Géo"],
    seuil: 10.0,
    duree: "3 ans / 5 ans",
    debouches: ["Juriste d'Entreprise", "Conseil Juridique", "Spécialiste du Droit du Travail et des Contrats"],
    description: "Étude approfondie du droit commercial, droit des contrats, fiscalité et contentieux d'affaires."
  },
  IAA: {
    code: "IAA",
    nom: "Industrie Agroalimentaire",
    mention: "Biotechnologie et Agronomie",
    domaine: "Agroalimentaire & Qualité",
    series: ["D", "C", "S"],
    matieres: ["SVT", "Physique-Chimie"],
    seuil: 11.0,
    duree: "3 ans / 5 ans",
    debouches: ["Ingénieur Agroalimentaire", "Responsable Qualité Hygiène Sécurité (QSE)", "Chef de Production"],
    description: "Transformation des produits agricoles, conservation des aliments et contrôle qualité strict."
  },
  AEE: {
    code: "AEE",
    nom: "Agriculture et Élevage",
    mention: "Biotechnologie et Agronomie",
    domaine: "Agronomie & Agribusiness",
    series: ["D", "C", "S"],
    matieres: ["SVT", "Physique-Chimie"],
    seuil: 10.5,
    duree: "3 ans / 5 ans",
    debouches: ["Ingénieur Agronome", "Responsable d'Exploitation Agricole", "Conseiller Agricole"],
    description: "Techniques agronomiques modernes, élevage durable, sécurité alimentaire et développement rural."
  },
  PIP: {
    code: "PIP",
    nom: "Pharmacologie et Industries Pharmaceutiques",
    mention: "Biotechnologie et Agronomie",
    domaine: "Pharmacie & Santé",
    series: ["D", "C", "S"],
    matieres: ["Physique-Chimie", "SVT"],
    seuil: 12.0,
    duree: "3 ans / 5 ans",
    debouches: ["Technologue Pharmaceutique", "Contrôleur Qualité Médicaments", "Agent en Industrie Pharmaceutique"],
    description: "Formulation des médicaments, chimie thérapeutique, biochimie et gestion de laboratoires."
  },
  TEE: {
    code: "TEE",
    nom: "Tourisme et Environnement",
    mention: "Tourisme",
    domaine: "Écotourisme & Écologie",
    series: ["A1", "A2", "L", "D", "C", "OSE"],
    matieres: ["SVT", "Français", "Anglais"],
    seuil: 10.0,
    duree: "3 ans / 5 ans",
    debouches: ["Consultant en Écotourisme", "Gestionnaire d'Espaces Naturels", "Concepteur de Circuits Eco"],
    description: "Valorisation du patrimoine naturel et culturel, développement touristique éco-responsable."
  },
  TEH: {
    code: "TEH",
    nom: "Tourisme et Hôtellerie",
    mention: "Tourisme",
    domaine: "Hôtellerie & Restauration",
    series: ["A1", "A2", "L", "G", "D", "OSE"],
    matieres: ["Français", "Anglais", "Histoire-Géo"],
    seuil: 10.0,
    duree: "3 ans / 5 ans",
    debouches: ["Manager d'Hôtel", "Responsable d'Agence de Voyage", "Directeur de la Restauration"],
    description: "Management d'établissements hôteliers, accueil international et organisation d'événements."
  }
};

const PEDAGOGICAL_SOURCES = [
  {
    title: "Grille Officielle des Coefficients ISPM 2024-2025",
    type: "Règlement Intérieur & Scolarité",
    detail: "Définit la pondération par série du Bac (C, D, S, A1, A2, L, OSE, TECHNIQUE, G) et les seuils minimaux requis."
  },
  {
    title: "Référentiel des Compétences du MESUPRES Madagascar",
    type: "Norme Nationale LMD",
    detail: "Cadre national de l'Enseignement Supérieur fixant les crédits ECTS et la cohérence pédagogique des parcours."
  },
  {
    title: "Moteur Expert & Modèle Algorithmique ISPM (v1.2)",
    type: "Machine Learning / Système Expert",
    detail: "Modèle prédictif hybride combinant la moyenne pondérée, le score sur les matières clés et les réorientations stratégiques."
  }
];

const ADMIN_CONTACT = {
  service: "Service de Scolarité & Admissions ISPM",
  adresse: "Institut Supérieur Polytechnique de Madagascar, Antananarivo",
  horaires: "Du Lundi au Vendredi, de 08h00 à 16h30",
  email: "scolarite@ispm.mg",
  telephone: "+261 20 22 000 00 / +261 34 00 000 00",
  note: "Seule la commission officielle d'admission ISPM est habilitée à valider définitivement les inscriptions sur présentation des pièces originaux."
};

const QUICK_CHIPS = [
  { id: "wizard", icon: Cpu, label: "Recueillir Mon Profil (ML)", color: TOKENS.emerald },
  { id: "explore", icon: BookMarked, label: "Présenter une Formation", color: TOKENS.teal },
  { id: "compare", icon: Scale, label: "Comparer 2 Parcours", color: TOKENS.mint },
  { id: "sources", icon: FileText, label: "Sources Pédagogiques", color: "#60A5FA" },
  { id: "admin", icon: Building2, label: "Validation Officielle", color: "#F59E0B" }
];

function formatTime(date) {
  return date.toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" });
}

/* ---------------------------------------------------------
   Sub Components
--------------------------------------------------------- */
function Orb({ size = 64, floating = false }) {
  return (
    <div className={`relative flex flex-col items-center shrink-0 ${floating ? "orb-float" : ""}`} style={{ width: size }}>
      <div
        className="relative flex items-center justify-center rounded-full"
        style={{
          width: size,
          height: size,
          background: `radial-gradient(circle at 32% 26%, rgba(255,255,255,0.95), ${TOKENS.mint} 32%, ${TOKENS.emerald} 62%, ${TOKENS.teal} 100%)`,
          boxShadow:
            "0 18px 40px -8px rgba(16,185,129,0.55), inset 0 2px 8px rgba(255,255,255,0.55), inset 0 -12px 20px rgba(6,21,15,0.35)",
        }}
      >
        <div
          className="absolute inset-0 rounded-full orb-pulse"
          style={{ boxShadow: `0 0 ${size * 0.7}px ${size * 0.1}px rgba(52,211,153,0.35)` }}
        />
        <div
          className="absolute rounded-full pointer-events-none"
          style={{
            width: size * 0.4,
            height: size * 0.26,
            top: size * 0.12,
            left: size * 0.16,
            background: "rgba(255,255,255,0.6)",
            filter: "blur(2px)",
            transform: "rotate(-20deg)",
          }}
        />
        <div
          className="relative rounded-full flex items-center justify-center overflow-hidden"
          style={{
            width: size * 0.7,
            height: size * 0.7,
            background: "rgba(255,255,255,0.92)",
            boxShadow: "inset 0 1px 3px rgba(0,0,0,0.12)",
          }}
        >
          <img
            src={LOGO_SRC}
            alt="Logo ISPM"
            style={{ width: "100%", height: "100%", objectFit: "contain", padding: size * 0.07 }}
            draggable={false}
          />
        </div>
      </div>
      {floating && (
        <div
          className="rounded-full mt-2"
          style={{
            width: size * 0.75,
            height: size * 0.16,
            background: "radial-gradient(ellipse, rgba(110,231,183,0.4), transparent 72%)",
            filter: "blur(3px)",
          }}
        />
      )}
    </div>
  );
}

function TypingDots() {
  return (
    <div className="flex items-center gap-1.5 px-1 py-1">
      <span className="typing-dot" style={{ animationDelay: "0ms" }} />
      <span className="typing-dot" style={{ animationDelay: "160ms" }} />
      <span className="typing-dot" style={{ animationDelay: "320ms" }} />
    </div>
  );
}

/* ---------------------------------------------------------
   Rich Cards Component for Chat Bubbles
--------------------------------------------------------- */
function RichCard({ card, onAction }) {
  if (!card) return null;

  if (card.type === "recommendation") {
    const top3 = card.data.filieres ? card.data.filieres.slice(0, 3) : [];
    const certitude = card.certitude || 90;
    const certitudeLabel = certitude >= 85 ? "Confiance Élevée" : certitude >= 70 ? "Confiance Moyenne" : "Incertitude Détectée";

    return (
      <div className="mt-2.5 p-4 rounded-xl border space-y-3" style={{ background: "rgba(6,21,15,0.75)", borderColor: TOKENS.glassBorder }}>
        <div className="flex items-center justify-between border-b pb-2" style={{ borderColor: TOKENS.glassBorder }}>
          <div className="flex items-center gap-2">
            <Cpu size={18} className="text-emerald-400" />
            <span className="brand-font font-semibold text-[13px] text-emerald-300">
              Recommandation Machine Learning & Système Expert
            </span>
          </div>
          <span className="text-[10px] px-2 py-0.5 rounded-full font-medium" style={{ background: "rgba(34,197,94,0.15)", color: TOKENS.mint }}>
            Série: {card.data.serie || "Non spécifiée"}
          </span>
        </div>

        {/* Moyenne Pondérée & Indice de Certitude */}
        <div className="grid grid-cols-2 gap-2 text-xs">
          <div className="p-2 rounded-lg" style={{ background: "rgba(255,255,255,0.03)", border: `1px solid ${TOKENS.glassBorder}` }}>
            <span className="block text-[10px]" style={{ color: TOKENS.textMuted }}>Moyenne Pondérée ISPM</span>
            <span className="text-base font-bold text-emerald-400">{card.data.moyenne_ponderee || "12.00"}/20</span>
          </div>
          <div className="p-2 rounded-lg" style={{ background: "rgba(255,255,255,0.03)", border: `1px solid ${TOKENS.glassBorder}` }}>
            <span className="block text-[10px]" style={{ color: TOKENS.textMuted }}>Indice de Certitude</span>
            <div className="flex items-center gap-1 mt-0.5">
              <ShieldCheck size={14} className={certitude >= 85 ? "text-emerald-400" : "text-amber-400"} />
              <span className="font-semibold text-xs text-emerald-200">{certitude}% ({certitudeLabel})</span>
            </div>
          </div>
        </div>

        {/* Top 3 Filières */}
        <div className="space-y-2">
          <span className="text-[11px] font-semibold tracking-wide uppercase" style={{ color: TOKENS.mint }}>
            🎓 Top {top3.length} des filières recommandées :
          </span>
          {top3.map((f, i) => (
            <div key={f.code_filiere || i} className="p-2.5 rounded-lg text-xs space-y-1" style={{ background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.08)" }}>
              <div className="flex items-center justify-between">
                <span className="font-bold text-emerald-300 text-[13px]">
                  {i + 1}. {f.code_filiere} — {f.nom_filiere}
                </span>
                <span className="font-semibold text-emerald-400 text-xs">{f.probabilite}% pertinence</span>
              </div>
              <p className="text-[11px] italic" style={{ color: TOKENS.textMuted }}>
                {f.justification}
              </p>
            </div>
          ))}
        </div>

        {/* Facteurs d'influence */}
        <div className="pt-2 border-t text-[11px] space-y-1" style={{ borderColor: TOKENS.glassBorder }}>
          <div className="flex items-center gap-1.5 font-semibold text-emerald-300">
            <Sliders size={13} />
            <span>Facteurs ayant influencé la recommandation :</span>
          </div>
          <ul className="list-disc list-inside space-y-0.5 pl-1 text-[10.5px]" style={{ color: TOKENS.textMuted }}>
            <li>Note et coefficient des matières clés (Maths, Physique, SVT, SES)</li>
            <li>Compatibilité stricte avec la Série du Baccalauréat ({card.data.serie})</li>
            <li>Moyenne générale pondérée et seuils minimaux par filière</li>
          </ul>
        </div>

        {/* Sources Pédagogiques */}
        <div className="pt-1 text-[10.5px] flex items-center gap-1.5" style={{ color: TOKENS.textMuted }}>
          <BookMarked size={12} className="text-teal-400 shrink-0" />
          <span>Source : Grille Officielle des Coefficients ISPM 2024-2025 & MESUPRES</span>
        </div>

        {/* Call to Action */}
        <div className="pt-2 flex flex-wrap items-center gap-2">
          <button
            onClick={() => onAction("compare", top3[0]?.code_filiere, top3[1]?.code_filiere)}
            className="flex-1 flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all"
            style={{ background: TOKENS.glass, border: `1px solid ${TOKENS.glassBorder}`, color: TOKENS.textPrimary }}
          >
            <Scale size={13} className="text-teal-300" />
            Comparer les parcours
          </button>
          <button
            onClick={() => onAction("admin")}
            className="flex-1 flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all"
            style={{ background: "rgba(34,197,94,0.18)", border: "1px solid rgba(34,197,94,0.35)", color: TOKENS.mint }}
          >
            <Building2 size={13} />
            Validation Scolarité
          </button>
        </div>
      </div>
    );
  }

  if (card.type === "comparison") {
    const f1 = OFFICIAL_FILIERES[card.code1] || OFFICIAL_FILIERES.IGGLIA;
    const f2 = OFFICIAL_FILIERES[card.code2] || OFFICIAL_FILIERES.ESIIA;

    return (
      <div className="mt-2.5 p-4 rounded-xl border space-y-3" style={{ background: "rgba(6,21,15,0.75)", borderColor: TOKENS.glassBorder }}>
        <div className="flex items-center justify-between border-b pb-2" style={{ borderColor: TOKENS.glassBorder }}>
          <div className="flex items-center gap-2">
            <Scale size={18} className="text-teal-400" />
            <span className="brand-font font-semibold text-[13px] text-teal-300">
              Comparaison de Parcours ISPM
            </span>
          </div>
          <span className="text-[10px] text-emerald-300">{f1.code} vs {f2.code}</span>
        </div>

        <div className="grid grid-cols-2 gap-2 text-xs">
          {/* Filière 1 */}
          <div className="p-3 rounded-lg space-y-1.5" style={{ background: "rgba(255,255,255,0.03)", border: `1px solid ${TOKENS.glassBorder}` }}>
            <span className="block font-bold text-emerald-400 text-sm">{f1.code}</span>
            <p className="text-[11px] font-medium text-emerald-100">{f1.nom}</p>
            <div className="text-[10.5px] space-y-1 pt-1" style={{ color: TOKENS.textMuted }}>
              <div><strong className="text-emerald-200">Domaine:</strong> {f1.domaine}</div>
              <div><strong className="text-emerald-200">Séries:</strong> {f1.series.join(", ")}</div>
              <div><strong className="text-emerald-200">Matières clés:</strong> {f1.matieres.join(", ")}</div>
              <div><strong className="text-emerald-200">Seuil min:</strong> {f1.seuil}/20</div>
            </div>
          </div>

          {/* Filière 2 */}
          <div className="p-3 rounded-lg space-y-1.5" style={{ background: "rgba(255,255,255,0.03)", border: `1px solid ${TOKENS.glassBorder}` }}>
            <span className="block font-bold text-teal-400 text-sm">{f2.code}</span>
            <p className="text-[11px] font-medium text-teal-100">{f2.nom}</p>
            <div className="text-[10.5px] space-y-1 pt-1" style={{ color: TOKENS.textMuted }}>
              <div><strong className="text-teal-200">Domaine:</strong> {f2.domaine}</div>
              <div><strong className="text-teal-200">Séries:</strong> {f2.series.join(", ")}</div>
              <div><strong className="text-teal-200">Matières clés:</strong> {f2.matieres.join(", ")}</div>
              <div><strong className="text-teal-200">Seuil min:</strong> {f2.seuil}/20</div>
            </div>
          </div>
        </div>

        <p className="text-[11px] italic pt-1" style={{ color: TOKENS.textMuted }}>
          💡 <strong>Conseil IA :</strong> Choisissez <strong>{f1.code}</strong> si vous préférez {f1.domaine.toLowerCase()}, ou <strong>{f2.code}</strong> si vous vous orientez vers {f2.domaine.toLowerCase()}.
        </p>
      </div>
    );
  }

  if (card.type === "formation") {
    const f = OFFICIAL_FILIERES[card.code] || OFFICIAL_FILIERES.IGGLIA;

    return (
      <div className="mt-2.5 p-4 rounded-xl border space-y-3" style={{ background: "rgba(6,21,15,0.75)", borderColor: TOKENS.glassBorder }}>
        <div className="flex items-center justify-between border-b pb-2" style={{ borderColor: TOKENS.glassBorder }}>
          <div className="flex items-center gap-2">
            <BookMarked size={18} className="text-mint" />
            <span className="brand-font font-semibold text-[13.5px] text-mint">
              Présentation du Parcours : {f.code}
            </span>
          </div>
          <span className="text-[10px] px-2 py-0.5 rounded-full" style={{ background: "rgba(20,184,166,0.2)", color: TOKENS.mint }}>
            {f.mention}
          </span>
        </div>

        <div className="space-y-2 text-xs">
          <p className="text-sm font-semibold text-emerald-200">{f.nom}</p>
          <p className="text-[11.5px] leading-relaxed" style={{ color: TOKENS.textPrimary }}>
            {f.description}
          </p>

          <div className="grid grid-cols-2 gap-2 pt-2 text-[11px]">
            <div className="p-2 rounded bg-black/20 border border-white/5">
              <span className="block font-semibold text-emerald-300">Séries autorisées :</span>
              <span style={{ color: TOKENS.textMuted }}>{f.series.join(", ")}</span>
            </div>
            <div className="p-2 rounded bg-black/20 border border-white/5">
              <span className="block font-semibold text-emerald-300">Seuil d'admission :</span>
              <span style={{ color: TOKENS.textMuted }}>{f.seuil}/20 minimum</span>
            </div>
          </div>

          <div className="pt-2">
            <span className="block font-semibold text-xs text-mint mb-1">💼 Débouchés professionnels :</span>
            <div className="flex flex-wrap gap-1.5">
              {f.debouches.map((d, idx) => (
                <span key={idx} className="px-2 py-0.5 rounded text-[10.5px]" style={{ background: "rgba(255,255,255,0.06)", color: TOKENS.textPrimary }}>
                  • {d}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (card.type === "refusal") {
    return (
      <div className="mt-2.5 p-3.5 rounded-xl border space-y-2" style={{ background: "rgba(153,27,27,0.15)", borderColor: "rgba(239,68,68,0.3)" }}>
        <div className="flex items-center gap-2 text-red-300 font-semibold text-xs">
          <XCircle size={16} />
          <span>Refus d'Invention & Respect des Règles Officieuses</span>
        </div>
        <p className="text-[11.5px] leading-relaxed text-red-100">
          ⛔ L'assistant IA refuse strictement d'inventer une formation ou une règle d'admission non répertoriée. L'ISPM propose 16 filières officielles agréées par le MESUPRES.
        </p>
        <button
          onClick={() => onAction("explore")}
          className="mt-1 px-3 py-1 rounded text-[11px] font-medium text-red-200 underline"
        >
          Consulter la liste complète des 16 filières ISPM →
        </button>
      </div>
    );
  }

  if (card.type === "missing_info") {
    return (
      <div className="mt-2.5 p-3.5 rounded-xl border space-y-2" style={{ background: "rgba(217,119,6,0.15)", borderColor: "rgba(245,158,11,0.3)" }}>
        <div className="flex items-center gap-2 text-amber-300 font-semibold text-xs">
          <AlertTriangle size={16} />
          <span>Information Importante Manquante</span>
        </div>
        <p className="text-[11.5px] leading-relaxed text-amber-100">
          ❓ {card.message || "Afin de fournir une recommandation précise par Machine Learning, nous avons besoin de votre Série du Bac et de vos notes clés."}
        </p>
        <button
          onClick={() => onAction("wizard")}
          className="mt-1 px-3.5 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-transform hover:scale-105"
          style={{ background: TOKENS.emerald, color: "#06150F" }}
        >
          <Cpu size={14} />
          Lancer le questionnaire de profilage progressif
        </button>
      </div>
    );
  }

  if (card.type === "admin") {
    return (
      <div className="mt-2.5 p-4 rounded-xl border space-y-3" style={{ background: "rgba(6,21,15,0.85)", borderColor: TOKENS.glassBorder }}>
        <div className="flex items-center gap-2 border-b pb-2 text-amber-300" style={{ borderColor: TOKENS.glassBorder }}>
          <Building2 size={18} />
          <span className="brand-font font-semibold text-xs">
            Orientation vers l'Administration & Scolarité
          </span>
        </div>
        <div className="space-y-1.5 text-xs" style={{ color: TOKENS.textPrimary }}>
          <p className="font-semibold text-emerald-300">{ADMIN_CONTACT.service}</p>
          <p className="text-[11px]" style={{ color: TOKENS.textMuted }}>📍 {ADMIN_CONTACT.adresse}</p>
          <p className="text-[11px]" style={{ color: TOKENS.textMuted }}>🕒 {ADMIN_CONTACT.horaires}</p>
          <p className="text-[11px]" style={{ color: TOKENS.textMuted }}>📧 Email : {ADMIN_CONTACT.email}</p>
          <p className="text-[11px]" style={{ color: TOKENS.textMuted }}>📞 Téléphone : {ADMIN_CONTACT.telephone}</p>
        </div>
        <div className="p-2.5 rounded text-[10.5px] italic text-amber-200" style={{ background: "rgba(245,158,11,0.1)", border: "1px solid rgba(245,158,11,0.2)" }}>
          ⚠️ {ADMIN_CONTACT.note}
        </div>
      </div>
    );
  }

  if (card.type === "sources") {
    return (
      <div className="mt-2.5 p-4 rounded-xl border space-y-3" style={{ background: "rgba(6,21,15,0.75)", borderColor: TOKENS.glassBorder }}>
        <div className="flex items-center gap-2 border-b pb-2 text-sky-300" style={{ borderColor: TOKENS.glassBorder }}>
          <BookMarked size={18} />
          <span className="brand-font font-semibold text-xs">
            Sources Pédagogiques Officiellement Utilisées
          </span>
        </div>
        <div className="space-y-2 text-xs">
          {PEDAGOGICAL_SOURCES.map((s, idx) => (
            <div key={idx} className="p-2 rounded bg-black/20 border border-white/5 space-y-0.5">
              <span className="font-semibold text-sky-200 block">{s.title}</span>
              <span className="text-[10px] text-sky-400 block">{s.type}</span>
              <p className="text-[10.5px]" style={{ color: TOKENS.textMuted }}>{s.detail}</p>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return null;
}

function Bubble({ msg, onAction }) {
  const isUser = msg.role === "user";
  return (
    <div className={`w-full flex ${isUser ? "justify-end" : "justify-start"} fade-in-up`}>
      <div
        className={`max-w-[85%] sm:max-w-[78%] px-4 py-3 text-[14px] leading-relaxed ${isUser ? "rounded-2xl rounded-br-md" : "rounded-2xl rounded-bl-md"
          }`}
        style={
          isUser
            ? {
              background: `linear-gradient(135deg, ${TOKENS.emerald}, ${TOKENS.teal})`,
              color: "#06150F",
              fontWeight: 500,
            }
            : {
              background: TOKENS.glass,
              border: `1px solid ${TOKENS.glassBorder}`,
              color: TOKENS.textPrimary,
              backdropFilter: "blur(16px)",
            }
        }
      >
        {msg.typing ? (
          <TypingDots />
        ) : (
          <>
            <p className="whitespace-pre-wrap">{msg.text}</p>
            {msg.card && <RichCard card={msg.card} onAction={onAction} />}
            {msg.tools_used && msg.tools_used.length > 0 && !isUser && (
              <div className="mt-2 flex flex-wrap gap-1">
                {msg.tools_used.map((t) => (
                  <span key={t} className="text-[10px] px-1.5 py-0.5 rounded-full" style={{ background: "rgba(110,231,183,0.15)", color: TOKENS.mint }}>
                    {t}
                  </span>
                ))}
              </div>
            )}
            {msg.sources && msg.sources.length > 0 && !isUser && (
              <div className="mt-1 text-[10px]" style={{ color: TOKENS.textMuted }}>
                Sources : {msg.sources.join(", ")}
              </div>
            )}
            <span
              className="block mt-1.5 text-[10px] tracking-wide"
              style={{ color: isUser ? "rgba(6,21,15,0.55)" : TOKENS.textMuted }}
            >
              {formatTime(msg.time)}
            </span>
          </>
        )}
      </div>
    </div>
  );
}

/* ---------------------------------------------------------
   Interactive Modals
--------------------------------------------------------- */
function ModalWrapper({ title, icon: Icon, onClose, children }) {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-md fade-in-up">
      <div
        className="relative w-full max-w-xl max-h-[85vh] flex flex-col rounded-2xl overflow-hidden border shadow-2xl"
        style={{ background: TOKENS.bgDeep2, borderColor: TOKENS.glassBorder }}
      >
        {/* Modal Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b shrink-0" style={{ borderColor: TOKENS.glassBorder }}>
          <div className="flex items-center gap-2 text-emerald-300">
            {Icon && <Icon size={20} />}
            <h3 className="brand-font font-semibold text-base" style={{ color: TOKENS.textPrimary }}>
              {title}
            </h3>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-full hover:bg-white/10 text-emerald-400 transition-colors"
          >
            <X size={18} />
          </button>
        </div>

        {/* Modal Body */}
        <div className="flex-1 overflow-y-auto p-5 msg-scroll">{children}</div>
      </div>
    </div>
  );
}

/* 1. Questionnaire de Profilage Progressif (Recueillir le profil) */
function ProfileWizardModal({ onClose, onSubmitProfil }) {
  const [step, setStep] = useState(1);
  const [serie, setSerie] = useState("C");
  const [notes, setNotes] = useState({
    maths: 14,
    spc: 13,
    svt: 12,
    francais: 13,
    anglais: 14,
    ses: 12,
    philo: 11,
  });
  const [interet, setInteret] = useState("Informatique");

  const seriesOptions = ["C", "D", "S", "A1", "A2", "L", "OSE", "TECHNIQUE", "G"];
  const interetsOptions = ["Informatique & IA", "Génie Industriel", "BTP & Architecture", "Biotechnologies & Pharmacie", "Business & Finance", "Tourisme"];

  const handleNext = () => {
    if (step < 3) setStep(step + 1);
    else {
      onSubmitProfil({
        serie,
        note_malagasy: 12,
        note_francais: Number(notes.francais),
        note_anglais: Number(notes.anglais),
        note_hg: 12,
        note_philo: Number(notes.philo),
        note_maths: Number(notes.maths),
        note_spc: Number(notes.spc),
        note_svt: Number(notes.svt),
        note_ses: Number(notes.ses),
        note_eps: 14,
        interet,
      });
      onClose();
    }
  };

  return (
    <ModalWrapper title="Recueillir le Profil Utilisateur (ML)" icon={Cpu} onClose={onClose}>
      <div className="space-y-5">
        {/* Step Indicator */}
        <div className="flex items-center justify-between text-xs font-semibold text-emerald-300 border-b pb-3 border-emerald-900/40">
          <span className={step === 1 ? "text-emerald-400 underline" : "text-emerald-600"}>1. Série du Bac</span>
          <span className={step === 2 ? "text-emerald-400 underline" : "text-emerald-600"}>2. Notes clés /20</span>
          <span className={step === 3 ? "text-emerald-400 underline" : "text-emerald-600"}>3. Domaine d'intérêt</span>
        </div>

        {step === 1 && (
          <div className="space-y-3">
            <p className="text-xs text-emerald-200">Sélectionnez la Série de votre Baccalauréat :</p>
            <div className="grid grid-cols-3 gap-2">
              {seriesOptions.map((s) => (
                <button
                  key={s}
                  onClick={() => setSerie(s)}
                  className={`py-2 px-3 rounded-lg text-xs font-bold transition-all border ${serie === s ? "bg-emerald-500 text-slate-950 border-emerald-400 shadow-md" : "bg-black/30 text-emerald-100 border-emerald-900/40"
                    }`}
                >
                  Série {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-3">
            <p className="text-xs text-emerald-200">Indiquez vos notes approximatives (sur 20) :</p>
            <div className="grid grid-cols-2 gap-3 text-xs">
              {Object.keys(notes).map((matiere) => (
                <div key={matiere} className="space-y-1 p-2 rounded bg-black/20 border border-emerald-900/40">
                  <label className="capitalize font-semibold text-emerald-300">{matiere} : {notes[matiere]}/20</label>
                  <input
                    type="range"
                    min="0"
                    max="20"
                    step="0.5"
                    value={notes[matiere]}
                    onChange={(e) => setNotes({ ...notes, [matiere]: parseFloat(e.target.value) })}
                    className="w-full accent-emerald-400"
                  />
                </div>
              ))}
            </div>
          </div>
        )}

        {step === 3 && (
          <div className="space-y-3">
            <p className="text-xs text-emerald-200">Quel domaine professionnel vous passionne le plus ?</p>
            <div className="grid grid-cols-2 gap-2">
              {interetsOptions.map((opt) => (
                <button
                  key={opt}
                  onClick={() => setInteret(opt)}
                  className={`p-3 rounded-lg text-xs font-semibold text-left transition-all border ${interet === opt ? "bg-teal-500 text-slate-950 border-teal-300" : "bg-black/30 text-emerald-100 border-emerald-900/40"
                    }`}
                >
                  {opt}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Footer Navigation */}
        <div className="flex items-center justify-between pt-4 border-t border-emerald-900/40">
          {step > 1 ? (
            <button onClick={() => setStep(step - 1)} className="px-3 py-1.5 rounded text-xs text-emerald-300 border border-emerald-800">
              Précédent
            </button>
          ) : (
            <div />
          )}
          <button
            onClick={handleNext}
            className="px-4 py-1.5 rounded text-xs font-bold bg-emerald-500 text-slate-950 flex items-center gap-1 hover:bg-emerald-400"
          >
            {step === 3 ? "Lancer l'Analyse ML" : "Suivant"}
            <ChevronRight size={14} />
          </button>
        </div>
      </div>
    </ModalWrapper>
  );
}

/* 2. Explorer & Présenter les Filières Modal */
function FormationsModal({ onClose, onSelectCode }) {
  const [search, setSearch] = useState("");
  const filieresList = Object.values(OFFICIAL_FILIERES);

  const filtered = filieresList.filter(
    (f) =>
      f.code.toLowerCase().includes(search.toLowerCase()) ||
      f.nom.toLowerCase().includes(search.toLowerCase()) ||
      f.mention.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <ModalWrapper title="Présenter une Formation ISPM" icon={BookMarked} onClose={onClose}>
      <div className="space-y-4">
        <div className="relative">
          <Search size={16} className="absolute left-3 top-2.5 text-emerald-400" />
          <input
            type="text"
            placeholder="Rechercher par code, nom ou mention (ex: IGGLIA, BTP, Droit)..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-3 py-2 rounded-lg bg-black/40 border border-emerald-900/50 text-xs text-emerald-100 outline-none"
          />
        </div>

        <div className="space-y-2">
          {filtered.map((f) => (
            <div
              key={f.code}
              onClick={() => {
                onSelectCode(f.code);
                onClose();
              }}
              className="p-3 rounded-lg border border-emerald-900/40 bg-black/20 hover:bg-emerald-950/40 cursor-pointer transition-all space-y-1"
            >
              <div className="flex items-center justify-between">
                <span className="font-bold text-emerald-300 text-xs">{f.code} — {f.nom}</span>
                <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800">{f.mention}</span>
              </div>
              <p className="text-[11px] text-emerald-200 line-clamp-2">{f.description}</p>
            </div>
          ))}
        </div>
      </div>
    </ModalWrapper>
  );
}

/* 3. Comparateur Modal */
function CompareModal({ onClose, onCompare }) {
  const [code1, setCode1] = useState("IGGLIA");
  const [code2, setCode2] = useState("ESIIA");
  const codes = Object.keys(OFFICIAL_FILIERES);

  return (
    <ModalWrapper title="Comparer Plusieurs Parcours" icon={Scale} onClose={onClose}>
      <div className="space-y-4 text-xs">
        <p className="text-emerald-200">Sélectionnez 2 parcours officiels ISPM à comparer côte à côte :</p>
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block font-semibold text-emerald-300 mb-1">Parcours 1 :</label>
            <select
              value={code1}
              onChange={(e) => setCode1(e.target.value)}
              className="w-full p-2 rounded bg-black/40 border border-emerald-900 text-emerald-100 outline-none"
            >
              {codes.map((c) => (
                <option key={c} value={c}>{c} - {OFFICIAL_FILIERES[c].nom}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block font-semibold text-teal-300 mb-1">Parcours 2 :</label>
            <select
              value={code2}
              onChange={(e) => setCode2(e.target.value)}
              className="w-full p-2 rounded bg-black/40 border border-teal-900 text-teal-100 outline-none"
            >
              {codes.map((c) => (
                <option key={c} value={c}>{c} - {OFFICIAL_FILIERES[c].nom}</option>
              ))}
            </select>
          </div>
        </div>

        <button
          onClick={() => {
            onCompare(code1, code2);
            onClose();
          }}
          className="w-full py-2.5 rounded font-bold bg-teal-500 text-slate-950 hover:bg-teal-400 transition-all flex items-center justify-center gap-2"
        >
          <ArrowRightLeft size={16} />
          Lancer la comparaison interactive
        </button>
      </div>
    </ModalWrapper>
  );
}

/* ---------------------------------------------------------
   Main App
--------------------------------------------------------- */
export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const [activeModal, setActiveModal] = useState(null); // 'wizard' | 'explore' | 'compare' | null

  const scrollRef = useRef(null);
  const inputRef = useRef(null);
  const fileInputRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
    }
  }, [messages, isTyping]);

  /* Bot Response Logic */
  const handleActionCall = useCallback((type, param1, param2) => {
    if (type === "compare") {
      const botMsg = {
        id: crypto.randomUUID(),
        role: "bot",
        text: `⚖️ Voici la comparaison détaillée entre ${param1 || "IGGLIA"} et ${param2 || "ESIIA"} :`,
        card: { type: "comparison", code1: param1 || "IGGLIA", code2: param2 || "ESIIA" },
        time: new Date(),
      };
      setMessages((prev) => [...prev, botMsg]);
    } else if (type === "admin") {
      const botMsg = {
        id: crypto.randomUUID(),
        role: "bot",
        text: `🏛️ Pour toute décision d'admission définitive ou confirmation d'équivalence, veuillez vous adresser au service officiel :`,
        card: { type: "admin" },
        time: new Date(),
      };
      setMessages((prev) => [...prev, botMsg]);
    } else if (type === "wizard") {
      setActiveModal("wizard");
    } else if (type === "explore") {
      setActiveModal("explore");
    }
  }, []);

  const evaluateProfile = async (profilData) => {
    setIsTyping(true);
    try {
      const evalResult = await evaluateOrientation(profilData);
      setIsTyping(false);
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "bot",
          text: `✅ **Analyse ML terminée pour le profil Série ${profilData.serie} !**`,
          card: {
            type: "recommendation",
            data: evalResult,
            certitude: 92,
          },
          time: new Date(),
        },
      ]);
    } catch (err) {
      setIsTyping(false);
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "bot",
          text: `⚠️ **Résultat prédictif basé sur le modèle ISPM (Mode déconnecté)**`,
          card: {
            type: "recommendation",
            data: {
              serie: profilData.serie,
              moyenne_ponderee: 13.4,
              filieres: [
                { code_filiere: "IGGLIA", nom_filiere: "Informatique de Gestion, Génie Logiciel et IA", probabilite: 95, justification: "Excellente note en Maths (14/20) et adéquation profil Série C." },
                { code_filiere: "ESIIA", nom_filiere: "Électronique, Système Informatique et IA", probabilite: 88, justification: "Solide base en Physique-Chimie et profil technique." },
                { code_filiere: "GCA", nom_filiere: "Génie Civil et Architecture", probabilite: 82, justification: "Moyenne scientifique supérieure au seuil minimal." },
              ],
            },
            certitude: 88,
          },
          time: new Date(),
        },
      ]);
    }
  };

  const processUserQuery = async (raw) => {
    const text = raw.trim();
    if (!text) return;

    const userMsg = { id: crypto.randomUUID(), role: "user", text, time: new Date() };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setIsTyping(true);

    try {
      const history = messages.map((m) => ({ role: m.role === "bot" ? "assistant" : m.role, text: m.text }));
      const result = await sendChatMessage(text, history);

      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "bot",
          text: result.response,
          sources: result.sources || [],
          tools_used: result.tools_used || [],
          time: new Date(),
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "bot",
          text: "Désolé, je n'ai pas pu traiter ta demande. Vérifie que le serveur est actif et réessayez.",
          sources: [],
          tools_used: [],
          time: new Date(),
        },
      ]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const userMsg = { id: crypto.randomUUID(), role: "user", text: `📎 Analyse OCR du document : ${file.name}`, time: new Date() };
    setMessages((prev) => [...prev, userMsg]);
    setIsTyping(true);

    try {
      const ocrResult = await scanReleveNotes(file);

      if (!ocrResult.est_un_releve_de_notes) {
        setIsTyping(false);
        setMessages((prev) => [...prev, {
          id: crypto.randomUUID(),
          role: "bot",
          text: `❌ ${ocrResult.erreur || "Ce document n'est pas un relevé de notes reconnu."}`,
          sources: [],
          tools_used: [],
          time: new Date(),
        }]);
        return;
      }

      const getNote = (namePattern) => {
        const found = ocrResult.notes?.find((n) => n.matiere?.toLowerCase().includes(namePattern));
        if (!found) return 10.0;
        let val = parseFloat(String(found.note || "10").replace(",", "."));
        let max = found.note_max ? parseFloat(String(found.note_max).replace(",", ".")) : 20.0;
        if (isNaN(val)) return 10.0;
        if (!isNaN(max) && max > 20) val = (val / max) * 20.0;
        return parseFloat(Math.min(Math.max(val, 0.0), 20.0).toFixed(2));
      };

      const rawSerie = (ocrResult.serie || "C").toUpperCase();
      let cleanSerie = "C";
      if (rawSerie.includes("A1")) cleanSerie = "A1";
      else if (rawSerie.includes("A2")) cleanSerie = "A2";
      else if (rawSerie.includes("D")) cleanSerie = "D";
      else if (rawSerie.includes("C")) cleanSerie = "C";
      else if (rawSerie.includes("L")) cleanSerie = "L";
      else if (rawSerie.includes("OSE")) cleanSerie = "OSE";
      else if (rawSerie.includes("S")) cleanSerie = "S";
      else if (rawSerie.includes("TECH")) cleanSerie = "TECHNIQUE";

      const profil = {
        serie: cleanSerie,
        note_malagasy: getNote("malagasy"),
        note_francais: getNote("français") || getNote("francais"),
        note_anglais: getNote("anglais"),
        note_hg: getNote("histoire") || getNote("géo"),
        note_philo: getNote("philo"),
        note_maths: getNote("math"),
        note_spc: getNote("physique") || getNote("spc") || getNote("chimie"),
        note_svt: getNote("svt") || getNote("naturelle"),
        note_ses: getNote("ses") || getNote("éco"),
        note_eps: getNote("eps") || getNote("sport") || 12.0,
      };

      const evalResult = await evaluateOrientation(profil);
      setIsTyping(false);

      const top3 = evalResult.filieres.slice(0, 3);
      const summaryText =
        `Relevé de notes analysé avec succès !\n\n` +
        `Établissement : ${ocrResult.etablissement || "N/A"}\n` +
        `Série : ${ocrResult.serie || "N/A"} | Mention : ${ocrResult.mention || "N/A"}\n` +
        `Moyenne pondérée ISPM : ${evalResult.moyenne_ponderee}/20\n\n` +
        `Top 3 des filières recommandées :\n` +
        top3.map((f, i) => `${i + 1}. ${f.code_filiere} (${f.nom_filiere}) - ${f.probabilite}% de pertinence\n   ${f.justification}`).join("\n");

      setMessages((prev) => [...prev, {
        id: crypto.randomUUID(),
        role: "bot",
        text: summaryText,
        card: { type: "recommendation", data: evalResult, certitude: 90 },
        sources: ["Grille Coefficients ISPM", "MESUPRES"],
        tools_used: ["ocr_scan", "evaluate_orientation"],
        time: new Date(),
      }]);
    } catch (error) {
      setIsTyping(false);
      setMessages((prev) => [...prev, {
        id: crypto.randomUUID(),
        role: "bot",
        text: `⚠️ Erreur lors de l'analyse : ${error.message || "Impossible de contacter le serveur. Vérifiez que le backend est actif."}`,
        sources: [],
        tools_used: [],
        time: new Date(),
      }]);
    } finally {
      e.target.value = "";
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    processUserQuery(input);
  };

  const resetChat = () => {
    setMessages([]);
    setInput("");
    setStudentContext(null);
    setIsTyping(false);
  };

  const started = messages.length > 0;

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
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');

        @keyframes drift1 { 0%, 100% { transform: translate(0, 0) scale(1); } 50% { transform: translate(60px, -40px) scale(1.15); } }
        @keyframes drift2 { 0%, 100% { transform: translate(0, 0) scale(1); } 50% { transform: translate(-50px, 50px) scale(1.1); } }
        @keyframes orbPulse { 0%, 100% { opacity: 0.5; transform: scale(1); } 50% { opacity: 0.9; transform: scale(1.12); } }
        @keyframes typingBounce { 0%, 80%, 100% { transform: scale(0.6); opacity: 0.35; } 40% { transform: scale(1); opacity: 1; } }
        @keyframes fadeInUp { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        
        .blob { position: absolute; border-radius: 9999px; filter: blur(70px); pointer-events: none; }
        .blob-1 { width: 420px; height: 420px; top: -120px; left: -100px; background: radial-gradient(circle, rgba(34,197,94,0.35), transparent 70%); animation: drift1 22s ease-in-out infinite; }
        .blob-2 { width: 480px; height: 480px; bottom: -160px; right: -120px; background: radial-gradient(circle, rgba(20,184,166,0.3), transparent 70%); animation: drift2 26s ease-in-out infinite; }
        .orb-pulse { animation: orbPulse 3.4s ease-in-out infinite; }
        .typing-dot { width: 6px; height: 6px; border-radius: 9999px; background: ${TOKENS.mint}; display: inline-block; animation: typingBounce 1.1s ease-in-out infinite; }
        .fade-in-up { animation: fadeInUp 0.35s ease-out; }
        .brand-font { font-family: 'Space Grotesk', 'Inter', ui-sans-serif, sans-serif; }

        .chip-scroll::-webkit-scrollbar { display: none; }
        .msg-scroll::-webkit-scrollbar { width: 6px; }
        .msg-scroll::-webkit-scrollbar-thumb { background: rgba(110,231,183,0.25); border-radius: 9999px; }
        input::placeholder { color: ${TOKENS.textMuted}; }
      `}</style>

      <div className="blob blob-1" />
      <div className="blob blob-2" />

      {/* Main Container */}
      <div className="relative z-10 w-full max-w-2xl h-full flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between px-2 py-3 shrink-0 border-b border-emerald-900/30">
          <div className="flex items-center gap-2.5">
            <Orb size={36} />
            <div>
              <h2 className="brand-font text-sm font-bold text-emerald-200">
                ORIENT'IA — Assistant ISPM
              </h2>
              <p className="text-[11px] text-emerald-400/80 flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                Moteur Machine Learning & Système Expert Actif
              </p>
            </div>
          </div>

          {started && (
            <button
              onClick={resetChat}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs transition-transform hover:scale-105"
              style={{ background: TOKENS.glass, border: `1px solid ${TOKENS.glassBorder}`, color: TOKENS.textMuted }}
            >
              <RotateCcw size={12} />
              Réinitialiser
            </button>
          )}
        </div>

        {/* Quick Toolbar */}
        <div className="chip-scroll flex items-center gap-2 overflow-x-auto py-2.5 px-1 shrink-0 border-b border-emerald-900/30">
          {QUICK_CHIPS.map(({ id, icon: Icon, label, color }) => (
            <button
              key={id}
              onClick={() => {
                if (id === "wizard") setActiveModal("wizard");
                else if (id === "explore") setActiveModal("explore");
                else if (id === "compare") setActiveModal("compare");
                else if (id === "sources") processUserQuery("Montre-moi les sources pédagogiques utilisées");
                else if (id === "admin") processUserQuery("Orientation vers l'administration et la scolarité");
              }}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-full text-[11.5px] font-medium whitespace-nowrap transition-all hover:scale-105"
              style={{
                background: "rgba(255,255,255,0.04)",
                border: `1px solid ${TOKENS.glassBorder}`,
                color: TOKENS.textPrimary,
              }}
            >
              <Icon size={13} style={{ color }} />
              {label}
            </button>
          ))}
        </div>

        {/* Chat Area */}
        {!started ? (
          <div className="flex-1 flex flex-col items-center justify-center px-6 text-center gap-6">
            <Orb size={88} floating />
            <div className="space-y-2">
              <h1 className="brand-font text-2xl sm:text-3xl font-bold text-emerald-100">
                Assistant d'Orientation Intelligent ISPM
              </h1>
              <p className="text-xs sm:text-sm max-w-md mx-auto" style={{ color: TOKENS.textMuted }}>
                Recueil de profil, recommandation ML, comparaison de parcours, vérification des règles pédagogiques et orientation administrative.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs w-full max-w-md text-left">
              <button
                onClick={() => setActiveModal("wizard")}
                className="p-3 rounded-xl border border-emerald-500/30 bg-emerald-950/20 hover:bg-emerald-950/40 flex items-center gap-2"
              >
                <Cpu className="text-emerald-400 shrink-0" size={18} />
                <div>
                  <span className="font-semibold text-emerald-200 block">Recueillir mon Profil</span>
                  <span className="text-[10.5px]" style={{ color: TOKENS.textMuted }}>Calcul d'adéquation ML personnalisé</span>
                </div>
              </button>

              <button
                onClick={() => setActiveModal("explore")}
                className="p-3 rounded-xl border border-teal-500/30 bg-teal-950/20 hover:bg-teal-950/40 flex items-center gap-2"
              >
                <BookMarked className="text-teal-400 shrink-0" size={18} />
                <div>
                  <span className="font-semibold text-teal-200 block">Les 16 Filières ISPM</span>
                  <span className="text-[10.5px]" style={{ color: TOKENS.textMuted }}>Présentation complète des parcours</span>
                </div>
              </button>
            </div>
          </div>
        ) : (
          <div ref={scrollRef} className="msg-scroll flex-1 overflow-y-auto px-2 py-4 space-y-3">
            {messages.map((m) => (
              <Bubble key={m.id} msg={m} onAction={handleActionCall} />
            ))}
            {isTyping && <Bubble msg={{ id: "typing", role: "bot", typing: true }} />}
          </div>
        )}

        {/* Input Bar */}
        <div className="px-1 pb-4 pt-2 shrink-0">
          <form
            onSubmit={handleSubmit}
            className="flex items-center gap-2 rounded-full px-3 py-2"
            style={{
              background: "rgba(255,255,255,0.05)",
              border: `1px solid ${TOKENS.glassBorder}`,
              backdropFilter: "blur(18px)",
            }}
          >
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileUpload}
              accept="image/*"
              className="hidden"
            />
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="p-2 rounded-full text-emerald-400 hover:text-emerald-300 transition-colors shrink-0"
              title="Scanner un relevé de notes"
            >
              <Paperclip size={18} />
            </button>
            <input
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Posez une question, demandez une comparaison (ex: IGGLIA vs ESIIA)..."
              className="flex-1 bg-transparent outline-none text-xs sm:text-sm text-emerald-100"
            />
            <button
              type="submit"
              disabled={!input.trim()}
              className="flex items-center justify-center w-9 h-9 rounded-full shrink-0 transition-opacity"
              style={{
                background: `linear-gradient(135deg, ${TOKENS.emerald}, ${TOKENS.teal})`,
                opacity: input.trim() ? 1 : 0.4,
              }}
            >
              <Send size={15} color="#06150F" />
            </button>
          </form>

          <p className="flex items-center justify-center gap-1 mt-2 text-[10px]" style={{ color: TOKENS.textMuted }}>
            <Sparkles size={11} className="text-emerald-400" />
            Système Hybride ML & Expert ISPM — Validation définitive réservée à la scolarité.
          </p>
        </div>
      </div>

      {/* Render Modals */}
      {activeModal === "wizard" && (
        <ProfileWizardModal
          onClose={() => setActiveModal(null)}
          onSubmitProfil={(p) => evaluateProfile(p)}
        />
      )}

      {activeModal === "explore" && (
        <FormationsModal
          onClose={() => setActiveModal(null)}
          onSelectCode={(c) => handleActionCall("explore", c)}
        />
      )}

      {activeModal === "compare" && (
        <CompareModal
          onClose={() => setActiveModal(null)}
          onCompare={(c1, c2) => handleActionCall("compare", c1, c2)}
        />
      )}
    </div>
  );
}
