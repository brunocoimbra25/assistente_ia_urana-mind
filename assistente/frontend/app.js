const form = document.querySelector("#chat-form");
const input = document.querySelector("#question");
const sendButton = document.querySelector("#send");
const messages = document.querySelector("#messages");
const typing = document.querySelector("#typing");
const remaining = document.querySelector("#remaining");
const charCount = document.querySelector("#char-count");
const toast = document.querySelector("#toast");
const recordButton = document.querySelector("#record");
const voiceStatus = document.querySelector("#voice-status");
const mascot = document.querySelector(".mascot");
const waitNote = document.querySelector("#wait-note");

const SESSION_KEY = "urana_session_id";
let toastTimer;
let recording = null;

function sessionId() {
  let id = localStorage.getItem(SESSION_KEY);
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem(SESSION_KEY, id);
  }
  return id;
}

function setMascotState(state) {
  mascot.dataset.state = state;
  mascot.setAttribute("aria-label", {
    idle: "Urana Mind está pronta",
    listening: "Urana Mind está ouvindo",
    thinking: "Urana Mind está preparando a resposta",
    speaking: "Urana Mind está falando",
  }[state] || "Urana Mind está pronta");
}

function showToast(message) {
  toast.textContent = message;
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.hidden = true; }, 3800);
}

function addMessage(text, who, sources = [], options = {}) {
  const article = document.createElement("article");
  article.className = `message ${who}-message`;
  const avatar = document.createElement("span");
  avatar.className = "message-avatar";
  avatar.setAttribute("aria-hidden", "true");
  avatar.textContent = who === "assistant" ? "" : "Você";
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
      const localVoice = window.speechSynthesis.getVoices().find(
        (voice) => voice.localService && voice.lang.toLowerCase().startsWith("pt-br"),
      );
      if (!localVoice) {
        showToast("Não encontrei uma voz em português instalada neste navegador. O texto continua disponível.");
        return;
      }
      utterance.voice = localVoice;
      utterance.onstart = () => setMascotState("speaking");
      utterance.onend = () => setMascotState("idle");
      utterance.onerror = () => {
        setMascotState("idle");
        showToast("Não consegui reproduzir a voz local. Você pode ler o texto da resposta.");
      };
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
      if (source.data) {
        list.append(document.createTextNode(` (${source.data})`));
      }
    });
    wrap.append(list);
  }
  if (who === "assistant" && options.correctable) {
    const correction = document.createElement("button");
    correction.type = "button";
    correction.className = "correction-button";
    correction.textContent = "Não era isso?";
    correction.setAttribute("aria-label", "Corrigir a resposta do assistente");
    correction.addEventListener("click", () => {
      addMessage("Sem problema! Escolha o assunto certo ou escreva o que você queria saber. 😊", "assistant");
      input.focus();
    });
    wrap.append(correction);
  }
  if (who === "assistant" && options.retry) {
    const retry = document.createElement("button");
    retry.type = "button";
    retry.className = "retry-button";
    retry.textContent = "Tentar de novo";
    retry.addEventListener("click", () => void submitQuestion(options.retry));
    wrap.append(retry);
  }
  article.append(avatar, wrap);
  messages.append(article);
  messages.scrollTop = messages.scrollHeight;
  return article;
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
  waitNote.hidden = true;
  const waitTimer = setTimeout(() => { waitNote.hidden = false; }, 5000);
  setMascotState("thinking");
  messages.scrollTop = messages.scrollHeight;
  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mensagem: text, sessao_id: sessionId() }),
    });
    if (!response.ok) {
      const errorBody = await response.json().catch(() => ({}));
      if (response.status === 413 || response.status === 422) {
        addMessage(errorBody.detail || "Não recebi uma pergunta válida. Resuma a pergunta e tente de novo. 😊", "assistant", [], { correctable: true });
        return;
      }
      throw new Error(`HTTP ${response.status}`);
    }
    const result = await response.json();
    if (result.sessao_id) localStorage.setItem(SESSION_KEY, result.sessao_id);
    addMessage(result.texto || "Não consegui preparar uma resposta agora.", "assistant", result.fontes || [], { correctable: !result.handoff });
    const count = Number.isInteger(result.perguntas_restantes) ? result.perguntas_restantes : null;
    if (count !== null) remaining.textContent = `${count} ${count === 1 ? "pergunta disponível" : "perguntas disponíveis"}`;
    if (result.handoff) addPublicChannels(false);
  } catch {
    addMessage("Tive um problema ao consultar a base local. Tente novamente daqui a pouco ou faça outra pergunta sobre Maués. 😊", "assistant", [], { retry: text });
  } finally {
    clearTimeout(waitTimer);
    typing.hidden = true;
    waitNote.hidden = true;
    sendButton.disabled = false;
    setMascotState("idle");
    input.focus();
  }
}

function addPublicChannels(showNotice = true) {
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
  if (showNotice) {
    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = "Não consigo transferir você para uma pessoa por aqui. Para falar com a Prefeitura, use o formulário oficial ou a Ouvidoria Municipal. O prazo de resposta não foi informado. Não envie dados sensíveis por aqui. 😊";
    wrap.append(speaker, bubble);
  } else {
    wrap.append(speaker);
  }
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
  wrap.append(list);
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

function encodeWav(chunks, sampleRate) {
  const length = chunks.reduce((total, chunk) => total + chunk.length, 0);
  const buffer = new ArrayBuffer(44 + length * 2);
  const view = new DataView(buffer);
  const write = (offset, value) => {
    for (let i = 0; i < value.length; i += 1) view.setUint8(offset + i, value.charCodeAt(i));
  };
  write(0, "RIFF");
  view.setUint32(4, 36 + length * 2, true);
  write(8, "WAVE");
  write(12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  write(36, "data");
  view.setUint32(40, length * 2, true);
  let offset = 44;
  for (const chunk of chunks) {
    for (const sample of chunk) {
      const clipped = Math.max(-1, Math.min(1, sample));
      view.setInt16(offset, clipped < 0 ? clipped * 32768 : clipped * 32767, true);
      offset += 2;
    }
  }
  return new Blob([buffer], { type: "audio/wav" });
}

async function finishRecording() {
  if (!recording) return;
  const current = recording;
  recording = null;
  clearTimeout(current.timer);
  current.processor.disconnect();
  current.silence.disconnect();
  current.source.disconnect();
  current.stream.getTracks().forEach((track) => track.stop());
  await current.context.close();
  recordButton.setAttribute("aria-pressed", "false");
  recordButton.classList.remove("recording");
  setMascotState("thinking");
  recordButton.disabled = true;
  recordButton.title = "Transcrevendo no computador…";
  voiceStatus.textContent = "Transcrevendo localmente…";
  try {
    const formData = new FormData();
    formData.append("audio", encodeWav(current.chunks, current.sampleRate), "pergunta.wav");
    const response = await fetch("/transcribe", { method: "POST", body: formData });
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || "Não consegui transcrever o áudio.");
    input.value = result.texto || "";
    input.dispatchEvent(new Event("input"));
    input.focus();
    voiceStatus.textContent = "Transcrição local. Confira o texto antes de enviar.";
    showToast("Transcrição pronta. Revise o texto antes de enviar. 😊");
  } catch (error) {
    voiceStatus.textContent = "A transcrição local não foi concluída.";
    showToast(error.message || "Não consegui transcrever. Tente digitar a pergunta.");
  } finally {
    recordButton.disabled = false;
    recordButton.title = "Gravar pergunta por voz";
    setMascotState("idle");
  }
}

recordButton.addEventListener("click", async () => {
  if (recording) {
    await finishRecording();
    return;
  }
  if (!navigator.mediaDevices?.getUserMedia || !("AudioContext" in window)) {
    showToast("Este navegador não oferece gravação local de áudio.");
    return;
  }
  let pendingStream;
  let pendingContext;
  try {
    pendingStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    pendingContext = new AudioContext();
    await pendingContext.resume();
    const source = pendingContext.createMediaStreamSource(pendingStream);
    const processor = pendingContext.createScriptProcessor(4096, 1, 1);
    const silence = pendingContext.createGain();
    silence.gain.value = 0;
    const chunks = [];
    processor.onaudioprocess = (event) => {
      if (recording) chunks.push(event.inputBuffer.getChannelData(0).slice());
      event.outputBuffer.getChannelData(0).fill(0);
    };
    source.connect(processor);
    processor.connect(silence);
    silence.connect(pendingContext.destination);
    recording = {
      stream: pendingStream, context: pendingContext, source, processor, silence,
      chunks, sampleRate: pendingContext.sampleRate,
      timer: setTimeout(() => { if (recording) void finishRecording(); }, 20000),
    };
    recordButton.setAttribute("aria-pressed", "true");
    recordButton.classList.add("recording");
    setMascotState("listening");
    voiceStatus.textContent = "Gravando localmente. Toque no microfone para parar (máx. 20 s).";
  } catch {
    pendingStream?.getTracks().forEach((track) => track.stop());
    if (pendingContext && pendingContext.state !== "closed") await pendingContext.close();
    voiceStatus.textContent = "Não consegui acessar o microfone.";
    showToast("Permita o uso do microfone para gravar, ou digite sua pergunta.");
  }
});

// Modos locais de captura para documentar a interface sem consultar o Ollama.
const captureMode = new URLSearchParams(window.location.search).get("captura") || window.location.hash.slice(1);
if (captureMode === "fluxo" || captureMode === "captura-fluxo") {
  messages.replaceChildren();
  addMessage("O que posso perguntar?", "user");
  addMessage(
    "Você pode perguntar sobre localização, história, cultura, lendas, guaraná, festividades e outros temas de Maués. 😊",
    "assistant",
    [{ titulo: "Requisitos do assistente — escopo" }],
    { correctable: true },
  );
} else if (captureMode === "handoff" || captureMode === "captura-handoff") {
  messages.replaceChildren();
  addMessage("Quero falar com uma pessoa.", "user");
  addMessage(
    "Não consigo transferir você para uma pessoa por aqui. Para falar com a Prefeitura, use o formulário oficial ou a Ouvidoria Municipal. O prazo de resposta não foi informado. Não envie dados sensíveis por aqui. 😊",
    "assistant",
    [],
    { correctable: false },
  );
  addPublicChannels(false);
}
