const form = document.querySelector("#chat-form");
const input = document.querySelector("#question");
const sendButton = document.querySelector("#send");
const messages = document.querySelector("#messages");
const typing = document.querySelector("#typing");
const remaining = document.querySelector("#remaining");
const charCount = document.querySelector("#char-count");
const toast = document.querySelector("#toast");

const SESSION_KEY = "urana_session_id";
let toastTimer;

function sessionId() {
  let id = sessionStorage.getItem(SESSION_KEY);
  if (!id) {
    id = crypto.randomUUID();
    sessionStorage.setItem(SESSION_KEY, id);
  }
  return id;
}

function showToast(message) {
  toast.textContent = message;
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.hidden = true; }, 3800);
}

function addMessage(text, who, sources = []) {
  const article = document.createElement("article");
  article.className = `message ${who}-message`;
  const avatar = document.createElement("span");
  avatar.className = "message-avatar";
  avatar.setAttribute("aria-hidden", "true");
  avatar.textContent = who === "assistant" ? "u" : "Você";
  const wrap = document.createElement("div");
  wrap.className = "bubble-wrap";
  if (who === "assistant") {
    const speaker = document.createElement("span");
    speaker.className = "speaker";
    speaker.innerHTML = "Urana Mind <span>· IA</span>";
    wrap.append(speaker);
  }
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  wrap.append(bubble);

  if (who === "assistant") {
    const speak = document.createElement("button");
    speak.type = "button";
    speak.className = "speak-button";
    speak.textContent = "▶ Ouvir resposta";
    speak.addEventListener("click", () => {
      if (!("speechSynthesis" in window)) {
        showToast("A leitura em voz não está disponível neste navegador.");
        return;
      }
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = "pt-BR";
      window.speechSynthesis.speak(utterance);
    });
    wrap.append(speak);
  }

  if (sources.length) {
    const list = document.createElement("div");
    list.className = "sources";
    list.append(document.createTextNode("Fontes: "));
    sources.forEach((source, index) => {
      if (index) list.append(document.createTextNode(" · "));
      const title = source.titulo || source.title || source.source || "Fonte";
      const url = source.url;
      if (url && /^https?:\/\//i.test(url)) {
        const link = document.createElement("a");
        link.href = url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = title;
        list.append(link);
      } else {
        list.append(document.createTextNode(title));
      }
    });
    wrap.append(list);
  }
  article.append(avatar, wrap);
  messages.append(article);
  messages.scrollTop = messages.scrollHeight;
}

async function submitQuestion(question) {
  const text = question.trim();
  if (!text) return;
  addMessage(text, "user");
  input.value = "";
  input.style.height = "auto";
  charCount.textContent = "0 / 2000";
  sendButton.disabled = true;
  typing.hidden = false;
  messages.scrollTop = messages.scrollHeight;
  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mensagem: text, sessao_id: sessionId() }),
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const result = await response.json();
    if (result.sessao_id) sessionStorage.setItem(SESSION_KEY, result.sessao_id);
    addMessage(result.texto || "Não consegui preparar uma resposta agora.", "assistant", result.fontes || []);
    const count = Number.isInteger(result.perguntas_restantes) ? result.perguntas_restantes : null;
    if (count !== null) remaining.textContent = `${count} ${count === 1 ? "pergunta disponível" : "perguntas disponíveis"}`;
    if (result.handoff) addPublicChannels();
  } catch {
    addMessage("Tive um problema para chegar ao assistente local. Confira se o backend está iniciado e tente de novo. 😊", "assistant");
  } finally {
    typing.hidden = true;
    sendButton.disabled = false;
    input.focus();
  }
}

function addPublicChannels() {
  const article = document.createElement("article");
  article.className = "message assistant-message";
  const avatar = document.createElement("span");
  avatar.className = "message-avatar";
  avatar.setAttribute("aria-hidden", "true");
  avatar.textContent = "u";
  const wrap = document.createElement("div");
  wrap.className = "bubble-wrap";
  const speaker = document.createElement("span");
  speaker.className = "speaker";
  speaker.textContent = "Canais públicos de Maués";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = "Não consigo transferir você para uma pessoa por aqui. Para falar com a Prefeitura, use um dos canais oficiais. O prazo de resposta não foi informado. Não envie dados sensíveis por aqui. 😊";
  const list = document.createElement("div");
  list.className = "sources";
  [["Fale com a Prefeitura", "https://www.maues.am.gov.br/fale-conosco/"], ["Ouvidoria Municipal", "https://www.maues.am.gov.br/ouvidoria/"], ["Secretarias municipais", "https://www.maues.am.gov.br/estrutura/"]].forEach(([label, url], index) => {
    if (index) list.append(document.createTextNode(" · "));
    const link = document.createElement("a");
    link.href = url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = label;
    list.append(link);
  });
  wrap.append(speaker, bubble, list);
  article.append(avatar, wrap);
  messages.append(article);
  messages.scrollTop = messages.scrollHeight;
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  void submitQuestion(input.value);
});

input.addEventListener("input", () => {
  charCount.textContent = `${input.value.length} / 2000`;
  input.style.height = "auto";
  input.style.height = `${Math.min(input.scrollHeight, 110)}px`;
});

document.querySelectorAll("[data-question]").forEach((button) => {
  button.addEventListener("click", () => void submitQuestion(button.dataset.question));
});

document.querySelector("#help-button").addEventListener("click", () => {
  void submitQuestion("Quero falar com uma pessoa.");
});
