const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

/**
 * Envoie les notes pour évaluation par le système expert ISPM
 */
export async function evaluateOrientation(profilData) {
  const response = await fetch(`${API_BASE_URL}/orientation/evaluate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(profilData),
  });

  if (!response.ok) {
    throw new Error("Erreur lors du calcul de l'orientation.");
  }

  return await response.json();
}

/**
 * Envoie une image de relevé de notes au service OCR Gemini
 */
export async function scanReleveNotes(imageFile) {
  const formData = new FormData();
  formData.append("file", imageFile);

  const response = await fetch(`${API_BASE_URL}/ocr/scan`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error("Erreur lors de l'extraction OCR par l'IA.");
  }

  return await response.json();
}

/**
 * Envoie un message au service de chat Gemini (OrientIA)
 */
export async function sendChatMessage(message, history = [], studentContext = null) {
  const response = await fetch(`${API_BASE_URL}/chat/message`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      history,
      student_context: studentContext,
    }),
  });

  if (!response.ok) {
    throw new Error("Erreur lors de la communication avec l'assistant IA.");
  }

  return await response.json();
}

