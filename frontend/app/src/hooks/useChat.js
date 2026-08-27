import { useState, useRef, useEffect, useCallback } from "react";
import { evaluateOrientation, scanReleveNotes, sendChatMessage } from "../api/client";

export default function useChat() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const scrollRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
    }
  }, [messages, isTyping]);

  const addBotMessage = useCallback((text, sources = []) => {
    setMessages((prev) => [...prev, { id: crypto.randomUUID(), role: "bot", text, sources, time: new Date() }]);
  }, []);

  const sendMessage = useCallback(async (raw) => {
    const text = raw.trim();
    if (!text) return;

    setMessages((prev) => [...prev, { id: crypto.randomUUID(), role: "user", text, time: new Date() }]);
    setInput("");
    setIsTyping(true);

    try {
      const history = messages.map((m) => ({ role: m.role, text: m.text }));
      const result = await sendChatMessage(text, history);
      addBotMessage(result.response, result.sources || []);
    } catch {
      addBotMessage("Désolé, je n'ai pas pu traiter ta demande. Réessayez.");
    } finally {
      setIsTyping(false);
    }
  }, [messages, addBotMessage]);

  const handleFileUpload = useCallback(async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setMessages((prev) => [...prev, { id: crypto.randomUUID(), role: "user", text: `Analyse du document : ${file.name}`, time: new Date() }]);
    setIsTyping(true);

    try {
      const ocrResult = await scanReleveNotes(file);

      if (!ocrResult.est_un_releve_de_notes) {
        addBotMessage(ocrResult.erreur || "Ce document n'est pas un relevé de notes.");
        return;
      }

      const getNote = (namePattern) => {
        const found = ocrResult.notes?.find((n) => n.matiere?.toLowerCase().includes(namePattern));
        if (!found) return 10.0;
        let val = parseFloat(String(found.note || 10).replace(",", "."));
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
      const top3 = evalResult.filieres.slice(0, 3);

      const summaryText =
        `Releve de notes analyse avec succes !\n\n` +
        `Etablissement : ${ocrResult.etablissement || "N/A"}\n` +
        `Serie : ${ocrResult.serie || "N/A"} | Mention : ${ocrResult.mention || "N/A"}\n` +
        `Moyenne ponderee ISPM : ${evalResult.moyenne_ponderee}/20\n\n` +
        `Top 3 des filieres recommandees :\n` +
        top3.map((f, i) => `${i + 1}. ${f.code_filiere} (${f.nom_filiere}) - ${f.probabilite}% de pertinence\n   ${f.justification}`).join("\n");

      addBotMessage(summaryText);
    } catch (error) {
      addBotMessage(`Erreur d'analyse : ${error.message || "Impossible de contacter le serveur."}`);
    } finally {
      setIsTyping(false);
      e.target.value = "";
    }
  }, [addBotMessage]);

  const resetChat = useCallback(() => {
    setMessages([]);
    setInput("");
    setIsTyping(false);
    inputRef.current?.focus();
  }, []);

  const handleSubmit = useCallback((e) => {
    e.preventDefault();
    sendMessage(input);
  }, [input, sendMessage]);

  return {
    messages, setInput, input, isTyping,
    scrollRef, inputRef,
    sendMessage, handleFileUpload, resetChat, handleSubmit,
    started: messages.length > 0,
  };
}
