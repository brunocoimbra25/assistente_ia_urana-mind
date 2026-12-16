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
const voiceMode = document.querySelector("#voice-mode");

const SESSION_KEY = "urana_session_id";
let toastTimer;
let recording = null;
let autoSpeakResponses = false;

function speakResponse(text) {
  if (!("speechSynthesis" in window)) {
    showToast("A leitura em voz não está disponível neste navegador. O texto continua visível.");
    return;
  }
  const localVoice = window.speechSynthesis.getVoices().find(
    (voice) => voice.localService && voice.lang.toLowerCase().startsWith("pt-br"),
  );
  if (!localVoice) {
    showToast("Não encontrei uma voz local em português neste navegador. O texto continua visível.");
    return;
  }
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = "pt-BR";
  utterance.voice = localVoice;
  utterance.onstart = () => setMascotState("speaking");
  utterance.onend = () => setMascotState("idle");
  utterance.onerror = () => {
    setMascotState("idle");
    showToast("Não consegui reproduzir a voz local. Você pode ler o texto da resposta.");
  };
  window.speechSynthesis.speak(utterance);
}

voiceMode.addEventListener("click", () => {
  autoSpeakResponses = !autoSpeakResponses;
  voiceMode.setAttribute("aria-pressed", String(autoSpeakResponses));
  voiceMode.textContent = autoSpeakResponses ? "Voz ativada" : "Ativar voz";
  voiceMode.setAttribute(
    "aria-label",
    autoSpeakResponses
      ? "Desativar leitura automática; respostas também aparecem por escrito"
      : "Ativar leitura automática; respostas também aparecerão por escrito",
  );
  if (!autoSpeakResponses && "speechSynthesis" in window) window.speechSynthesis.cancel();
  if (autoSpeakResponses) showToast("As respostas continuam em texto e também serão lidas em voz alta.");
});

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
    speak.addEventListener("click", () => speakResponse(text));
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
  if (who === "assistant" && autoSpeakResponses) speakResponse(text);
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
        addMessage(errorBody.detail || "Não recebi uma pergunta completa. Pode falar de novo ou digitar? 😊", "assistant", [], { correctable: true });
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

input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    if (!sendButton.disabled) form.requestSubmit();
  }
  // Shift+Enter mantém o comportamento padrão de inserir outra linha no textarea.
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
  setSection("assistant");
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

const sections = {
  home: { title: "Início", description: "Um guia local para conhecer Maués e encontrar informações com fonte indicada.", categories: [], icon: "⌂" },
  assistant: {
    title: "Assistente IA",
    description: "Converse sobre Maués por texto ou voz. As respostas usam fontes locais e citam a origem das informações.",
    categories: [],
    icon: "✦",
  },
  discover: {
    title: "Conheça Maués",
    description: "Explore pontos turísticos, praias, comunidades, atrações e passeios da cidade.",
    categories: ["Pontos turísticos", "Praias", "Comunidades", "Atrações", "Passeios"],
    icon: "⌖",
  },
  food: {
    title: "Alimentação",
    description: "Encontre restaurantes, lanchonetes, pizzarias e outros estabelecimentos de alimentação.",
    categories: ["Restaurantes", "Lanchonetes", "Pizzarias", "Outros estabelecimentos"],
    icon: "♨",
  },
  commerce: {
    title: "Comércio",
    description: "Consulte lojas, supermercados, mercados e outros estabelecimentos comerciais.",
    categories: ["Lojas", "Supermercados", "Mercados", "Outros estabelecimentos"],
    icon: "▣",
  },
  health: {
    title: "Saúde",
    description: "Consulte informações confirmadas sobre hospital, postos de saúde, farmácias e serviços de atendimento. Esta área não oferece aconselhamento médico.",
    categories: ["Hospital", "Postos de saúde", "Farmácias", "Serviços de atendimento"],
    icon: "✚",
  },
  "public-services": {
    title: "Serviços públicos",
    description: "Consulte órgãos públicos, telefones úteis, endereços e serviços municipais com fonte verificada.",
    categories: ["Órgãos públicos", "Telefones úteis", "Endereços", "Serviços municipais"],
    icon: "▤",
  },
  map: {
    title: "Mapa de Maués",
    description: "Veja a localização de estabelecimentos e pontos de interesse quando os nomes e as coordenadas forem confirmados.",
    categories: [],
    icon: "⌖",
  },
  events: { title: "Eventos", description: "Consulte registros com referência de edição. Datas futuras só aparecem quando houver anúncio confirmado.", categories: ["Eventos"], icon: "✺" },
  legends: { title: "Lendas e narrativas", description: "Conheça versões das narrativas associadas a Maués, com contexto, fontes e lacunas identificadas.", categories: [], icon: "❖" },
  about: { title: "Sobre Maués", description: "Informações municipais acompanhadas de fonte e ano de referência.", categories: [], icon: "ⓘ" },
  admin: { title: "Administração", description: "Rascunhos privados e informações conferidas.", categories: [], icon: "⚙" },
};

const sidebar = document.querySelector("#sidebar");
const mobileScrim = document.querySelector("#mobile-scrim");
const menuToggle = document.querySelector("#menu-toggle");
const pageTitle = document.querySelector("#page-title");
const assistantView = document.querySelector("#assistant-view");
const directoryView = document.querySelector("#directory-view");
const adminView = document.querySelector("#admin-view");
const adminNav = document.querySelector("#admin-nav");
const adminLoginCard = document.querySelector("#admin-login-card");
const adminWorkspace = document.querySelector("#admin-workspace");
const adminLoginForm = document.querySelector("#admin-login-form");
const adminLoginMessage = document.querySelector("#admin-login-message");
const adminCatalogForm = document.querySelector("#admin-catalog-form");
const adminKind = document.querySelector("#admin-kind");
const adminCategory = document.querySelector("#admin-category");
const adminPendingList = document.querySelector("#admin-pending-list");
const adminSaveMessage = document.querySelector("#admin-save-message");
const directoryTitle = document.querySelector("#directory-title");
const directoryDescription = document.querySelector("#directory-description");
const directoryIcon = document.querySelector("#directory-icon");
const categoryList = document.querySelector("#category-list");
const emptyTitle = document.querySelector("#empty-title");
const emptyDescription = document.querySelector("#empty-description");
const directoryTools = document.querySelector("#directory-tools");
const directorySearch = document.querySelector("#directory-search");
const categoryFilter = document.querySelector("#category-filter");
const catalogResults = document.querySelector("#catalog-results");
const catalogEmpty = document.querySelector("#catalog-empty");
const homeView = document.querySelector("#home-view");
const factsView = document.querySelector("#facts-view");
const sectionLinks = [...document.querySelectorAll("[data-section]")];
let catalogTimer;

function closeMobileMenu() {
  sidebar.classList.remove("is-open");
  sidebar.inert = matchMedia("(max-width:700px)").matches;
  mobileScrim.hidden = true;
  menuToggle.setAttribute("aria-expanded", "false");
  menuToggle.setAttribute("aria-label", "Abrir menu");
}

function makeCard(item) {
  const card = document.createElement("article"); card.className = "catalog-card";
  const category = document.createElement("span"); category.className = "catalog-card-category"; category.textContent = item.category || item.topic || "Maués";
  const title = document.createElement("h3"); title.textContent = item.name || item.label || "Informação";
  card.append(category, title);
  const summary = item.description || item.value;
  if (summary) { const paragraph = document.createElement("p"); paragraph.textContent = summary; card.append(paragraph); }
  const details = [item.address, item.hours, item.phone, item.email, item.location,
    item.edition_year ? `Edição registrada: ${item.edition_year}` : null,
    item.reference_year ? `Referência: ${item.reference_year}` : null, item.status_note].filter(Boolean);
  if (details.length) { const list = document.createElement("ul"); list.className = "catalog-details"; details.forEach((text) => { const li = document.createElement("li"); li.textContent = text; list.append(li); }); card.append(list); }
  const source = document.createElement("p"); source.className = "catalog-source";
  source.append(document.createTextNode(`Fonte: ${item.source_title || "fonte registrada"}${item.source_date ? ` · consultada em ${item.source_date}` : ""} `));
  if (item.source_url) { const link = document.createElement("a"); link.href = item.source_url; link.target = "_blank"; link.rel = "noopener noreferrer"; link.textContent = "Abrir fonte"; source.append(link); }
  card.append(source); return card;
}

function renderHome() {
  homeView.replaceChildren();
  const hero = document.createElement("div"); hero.className = "home-hero";
  const kicker = document.createElement("p"); kicker.className = "eyebrow"; kicker.textContent = "SEU GUIA LOCAL";
  const title = document.createElement("h2"); title.textContent = "Maués, com informação de confiança.";
  const intro = document.createElement("p"); intro.textContent = "Explore a cidade, consulte serviços ou converse com Urana Mind. As informações públicas mostram sua fonte.";
  const action = document.createElement("button"); action.type = "button"; action.className = "primary-action"; action.textContent = "Conversar com a IA"; action.addEventListener("click", () => setSection("assistant"));
  hero.append(kicker, title, intro, action); homeView.append(hero);
  const grid = document.createElement("div"); grid.className = "home-links";
  [["discover", "Conheça Maués", "Pontos de interesse e praias"], ["food", "Alimentação", "Estabelecimentos com cadastro verificado"], ["commerce", "Comércio", "Lojas e mercados"], ["health", "Saúde", "Unidades listadas em fontes oficiais"], ["public-services", "Serviços públicos", "Órgãos municipais e contatos disponíveis"], ["map", "Mapa de Maués", "Localizações com coordenadas confirmadas"], ["events", "Eventos", "Edições documentadas"], ["about", "Sobre Maués", "Dados com ano de referência"]].forEach(([id, label, hint]) => {
    const button = document.createElement("button"); button.type = "button"; button.className = "home-link-card";
    const heading = document.createElement("strong"); heading.textContent = label; const text = document.createElement("span"); text.textContent = hint;
    button.append(heading, text); button.addEventListener("click", () => setSection(id)); grid.append(button);
  });
  homeView.append(grid);
}

async function loadCatalog(sectionId) {
  catalogResults.replaceChildren(); catalogEmpty.hidden = true;
  emptyTitle.textContent = "Carregando informações confirmadas…";
  try {
    const params = new URLSearchParams({ section: sectionId, q: directorySearch.value.trim() });
    if (categoryFilter.value) params.set("category", categoryFilter.value);
    const response = await fetch(`/api/v1/catalogo?${params}`);
    if (!response.ok) throw new Error("Consulta indisponível");
    const result = await response.json();
    if (!sectionLinks.some((link) => link.classList.contains("is-active") && link.dataset.section === sectionId)) return;
    const selected = categoryFilter.value; categoryFilter.replaceChildren(new Option("Todas as categorias", ""));
    result.categorias.forEach((item) => categoryFilter.add(new Option(item.label, item.id)));
    categoryFilter.value = selected;
    result.itens.forEach((item) => catalogResults.append(makeCard(item)));
    catalogEmpty.hidden = result.itens.length > 0;
    emptyTitle.textContent = directorySearch.value ? "Nenhum resultado confirmado" : "Ainda não há itens confirmados nesta área";
    emptyDescription.textContent = "Estamos pesquisando e validando informações. Itens sem fonte verificada não são exibidos.";
  } catch {
    catalogEmpty.hidden = false; emptyTitle.textContent = "Não consegui carregar o catálogo local";
    emptyDescription.textContent = "Confira se o backend está ativo e tente novamente.";
  }
}

async function renderFacts() {
  factsView.replaceChildren();
  try { const response = await fetch("/api/v1/fatos"); if (!response.ok) throw new Error(); const result = await response.json(); result.fatos.forEach((fact) => factsView.append(makeCard(fact))); }
  catch { factsView.textContent = "Não consegui carregar os dados locais. Tente novamente quando o site estiver conectado ao backend."; }
}

function renderMap() {
  directoryTools.hidden = true; categoryList.hidden = true; catalogEmpty.hidden = true;
  const note = document.createElement("div"); note.className = "map-empty";
  const title = document.createElement("h3"); title.textContent = "Consulte Maués na GreatSpaces";
  const text = document.createElement("p"); text.textContent = "Abra o site da GreatSpaces e pesquise Maués. A plataforma exige internet e pode pedir que você entre ou crie uma conta; os recursos gratuitos seguem os limites definidos por ela.";
  const privacy = document.createElement("p"); privacy.textContent = "O Urana Mind não envia sua pergunta nem salva dados ou mapas da GreatSpaces. Ao abrir o link, seu navegador se conecta diretamente à plataforma, que pode receber dados técnicos da visita.";
  const link = document.createElement("a");
  link.className = "external-map-link";
  link.href = "https://greatspaces.com.br/gs/auth/";
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  link.referrerPolicy = "no-referrer";
  link.textContent = "Abrir GreatSpaces (requer internet)";
  link.setAttribute("aria-label", "Abrir a GreatSpaces em outra aba; requer internet e pode solicitar acesso à conta");
  note.append(title, text, privacy, link); catalogResults.replaceChildren(note);
}

function makeLegendCard({ category, title, description, items = [], sourceTitle, sourceUrl }) {
  const card = document.createElement("article"); card.className = "catalog-card";
  const label = document.createElement("span"); label.className = "catalog-card-category"; label.textContent = category;
  const heading = document.createElement("h3"); heading.textContent = title;
  const summary = document.createElement("p"); summary.textContent = description;
  card.append(label, heading, summary);
  if (items.length) {
    const list = document.createElement("ul"); list.className = "catalog-details";
    items.forEach((item) => { const row = document.createElement("li"); row.textContent = item; list.append(row); });
    card.append(list);
  }
  const source = document.createElement("p"); source.className = "catalog-source";
  source.append(document.createTextNode(`Fonte: ${sourceTitle} `));
  const link = document.createElement("a"); link.href = sourceUrl; link.target = "_blank"; link.rel = "noopener noreferrer"; link.referrerPolicy = "no-referrer"; link.textContent = "Abrir fonte";
  source.append(link); card.append(source);
  return card;
}

function renderLegends() {
  directoryTools.hidden = true; categoryList.hidden = true; catalogEmpty.hidden = true;
  catalogResults.replaceChildren();
  const note = document.createElement("div"); note.className = "map-empty";
  const title = document.createElement("h3"); title.textContent = "Narrativas com versões e contextos próprios";
  const text = document.createElement("p"); text.textContent = "Mitos e lendas podem ter versões diferentes. Os resumos abaixo identificam a fonte e não são relatos históricos comprovados. Quando a fonte registra apenas o título, a Urana Mind não inventa o enredo.";
  const ask = document.createElement("button"); ask.type = "button"; ask.className = "primary-action"; ask.textContent = "Perguntar à Urana Mind";
  ask.addEventListener("click", () => { setSection("assistant"); input.value = "Conte uma lenda de Maués e identifique a fonte."; input.focus(); });
  note.append(title, text, ask); catalogResults.append(note);

  const sourceSema = "https://www.sema.am.gov.br/wp-content/uploads/2024/04/Plano-de-Gestao-Floresta-Estadual-de-Maues.pdf#page=86";
  const sourceUea = "https://ppgla.uea.edu.br/wp-content/uploads/2021/06/Narrativas-Satere-Mawe-oralidade-e-dramatizacao.pdf";
  const sourcePlan = "https://snc.cultura.gov.br/media/3919/docs/planocultura/plano_municipal_de_cultura_-_publicado.pdf#page=10";
  const sourceAnselmo = "https://museuvirt.com.br/culturamemoria.pdf#page=133";
  const sourceAca = "https://aca.org.br/historias-e-lendas-amazonicas-194-papagaio-falante-satere-mawe/";
  const sourceIsa = "https://pib.socioambiental.org/pt/Povo:Sater%C3%A9_Maw%C3%A9";
  const cards = [
    { category: "MITO SATERÉ-MAWÉ", title: "Origem do guaraná", description: "Na versão registrada pela SEMA, Onhiámuáçabe é conhecedora das plantas. Depois que seu filho é morto, a narrativa associa os olhos do menino ao surgimento do guaraná e a origem Sateré-Mawé. É uma narrativa cultural, não um fato histórico.", sourceTitle: "SEMA/AM — Plano de Gestão da Floresta Estadual de Maués", sourceUrl: sourceSema },
    { category: "LENDA LOCAL", title: "Cereçaporanga", description: "Uma jovem se apaixona por um guerreiro de um povo rival. Na lenda descrita pela fonte, os dois morrem junto a uma árvore e ali nasce o guaraná. O plano a distingue do mito Sateré-Mawé e registra sua encenação na Festa do Guaraná.", sourceTitle: "SEMA/AM — Plano de Gestão da Floresta Estadual de Maués", sourceUrl: sourceSema },
    { category: "ENCENAÇÃO REGISTRADA", title: "Versão Curumim", description: "O Plano Municipal de Cultura registra uma encenação inspirada em texto de Simão Assayag, mas não reproduz o enredo integral. Por isso, esta página confirma a existência da versão, sem completar a história por suposição.", sourceTitle: "Plano Municipal de Cultura de Maués", sourceUrl: sourcePlan },
    { category: "NARRATIVA ORAL DE MAUÉS", title: "Anselmo e a Cobra Grande", description: "O estudo acadêmico reúne versões em que Anselmo desaparece durante uma pescaria ou travessia no rio Maués-Açu. Alguns relatos o associam a um encantado e à Cobra Grande. Os detalhes variam conforme quem narra.", sourceTitle: "Lino e Ferreira — estudo sobre Anselmo em Maués", sourceUrl: sourceAnselmo },
    { category: "VERSÃO DRAMATIZADA", title: "Mito do guaraná na pesquisa da UEA", description: "A dissertação de Dilce Pio Nascimento analisa uma dramatização baseada em narrativas Sateré-Mawé registradas por Henrique Uggé. A pesquisa explica que a apresentação inclui escolhas de encenação; não é transcrição literal nem versão única da tradição.", sourceTitle: "UEA — Narrativas Sateré-Mawé: oralidade e dramatização", sourceUrl: sourceUea },
    { category: "TÍTULOS REGISTRADOS, SEM ENREDO COMPLETO", title: "Outras narrativas Sateré-Mawé", description: "O Plano de Gestão lista os títulos abaixo, mas as páginas consultadas não apresentam os enredos completos. A assistente informa essa lacuna e não os completa com outras lendas.", items: ["História da Nossa Origem", "A Origem da Tucandeira", "Watyama Sa’awy", "A História do Inambú-relógio", "O Primeiro Fogo", "O Sapo Magka’i", "História da Mulher de Parto", "O Homem e os Dois Cachorros", "História da Raposa", "A Mulher que Tinha um Filho Sanguessuga", "História da Ariramba e a Mucura", "A Lenda do Puratíg", "A Lenda da Mandioca", "História do Gavião Real", "História da Origem do Campo da Dança da Tucandeira", "História do Honorato Cobra-Grande"], sourceTitle: "SEMA/AM — Plano de Gestão da Floresta Estadual de Maués", sourceUrl: sourceSema },
    { category: "CONTEXTO CULTURAL — NÃO É UMA LENDA INDEPENDENTE", title: "Papagaio Falante e o nome Mawé", description: "Um artigo da Associação Comercial do Amazonas usa ‘Papagaio Falante’ ao tratar de identidade Sateré-Mawé e da Tucandeira. O Instituto Socioambiental apresenta outra formulação para o nome Mawé. As fontes devem ser citadas separadamente; não há uma tradução única a afirmar aqui.", sourceTitle: "Associação Comercial do Amazonas", sourceUrl: sourceAca },
    { category: "CONTEXTO CULTURAL", title: "Outra fonte sobre o nome Mawé", description: "O Instituto Socioambiental apresenta ‘papagaio inteligente e curioso’ como significado de Mawé e ‘lagarta de fogo’ para Sateré. A formulação difere da usada no artigo ‘Papagaio Falante’; atribua cada versão à fonte correspondente.", sourceTitle: "Instituto Socioambiental — Povos Indígenas no Brasil", sourceUrl: sourceIsa },
  ];
  cards.forEach((card) => catalogResults.append(makeLegendCard(card)));
}

directorySearch.addEventListener("input", () => {
  clearTimeout(catalogTimer); catalogTimer = setTimeout(() => { const current = sectionLinks.find((link) => link.classList.contains("is-active"))?.dataset.section; if (current) void loadCatalog(current); }, 180);
});
categoryFilter.addEventListener("change", () => { const current = sectionLinks.find((link) => link.classList.contains("is-active"))?.dataset.section; if (current) void loadCatalog(current); });

function setSection(sectionId) {
  const section = sections[sectionId] || sections.assistant;
  const routeName = sectionId === "assistant" ? "assistente" : sectionId;
  if (window.location.hash !== `#${routeName}`) history.replaceState(null, "", `#${routeName}`);
  directorySearch.value = "";
  categoryFilter.replaceChildren(new Option("Todas as categorias", ""));
  pageTitle.textContent = section.title;
  document.title = `${section.title} — Urana Mind`;
  assistantView.hidden = sectionId !== "assistant";
  directoryView.hidden = sectionId === "assistant" || sectionId === "admin";
  adminView.hidden = sectionId !== "admin";

  sectionLinks.forEach((link) => {
    const active = link.dataset.section === sectionId;
    link.classList.toggle("is-active", active);
    if (active) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });

  if (sectionId !== "assistant" && sectionId !== "admin") {
    directoryTitle.textContent = section.title;
    directoryDescription.textContent = section.description;
    directoryIcon.textContent = section.icon;
    categoryList.replaceChildren();
    categoryList.hidden = section.categories.length === 0;
    directoryTools.hidden = !["discover", "food", "commerce", "health", "public-services", "events"].includes(sectionId);
    homeView.hidden = sectionId !== "home";
    factsView.hidden = sectionId !== "about";
    catalogResults.replaceChildren();
    catalogEmpty.hidden = true;
    if (sectionId === "home") renderHome();
    else if (sectionId === "about") void renderFacts();
    else if (sectionId === "map") renderMap();
    else if (sectionId === "legends") renderLegends();
    else void loadCatalog(sectionId);
  }
  if (sectionId === "admin") void loadAdminWorkspace();

  document.querySelector("#mobile-home").classList.toggle("is-active", sectionId === "home");
  closeMobileMenu();
}

const adminSectionByKind = {
  tourist_place: ["discover"],
  establishment: ["food", "commerce", "health"],
  public_service: ["public-services"],
  event: ["events"],
  municipal_fact: ["about"],
};

function setAdminMessage(element, message, isError = false) {
  element.textContent = message;
  element.classList.toggle("is-error", isError);
}

function updateAdminFields() {
  const kind = adminKind.value;
  adminCategory.required = kind !== "municipal_fact";
  adminCategory.disabled = kind === "municipal_fact";
  document.querySelectorAll("[data-record-kind]").forEach((group) => {
    group.hidden = !group.dataset.recordKind.split(" ").includes(kind);
  });
  const expectedSections = adminSectionByKind[kind] || [];
  [...adminCategory.options].forEach((option) => {
    option.hidden = option.value !== "" && !expectedSections.includes(option.dataset.section);
  });
  if (adminCategory.selectedOptions[0]?.hidden) adminCategory.value = "";
}

async function loadAdminWorkspace() {
  const sessionResponse = await fetch("/api/v1/admin/session", { credentials: "same-origin" }).catch(() => null);
  const authenticated = Boolean(sessionResponse?.ok && (await sessionResponse.json().catch(() => ({}))).autenticado);
  adminNav.hidden = !authenticated;
  adminLoginCard.hidden = authenticated;
  adminWorkspace.hidden = !authenticated;
  if (!authenticated) {
    setAdminMessage(adminLoginMessage, "Entre com a conta administrativa configurada neste computador.");
    return;
  }
  await loadAdminOptions();
  await loadPendingAdminRecords();
}

async function loadAdminOptions() {
  const response = await fetch("/api/v1/admin/opcoes", { credentials: "same-origin" });
  if (!response.ok) throw new Error("Não consegui carregar as categorias.");
  const result = await response.json();
  adminCategory.replaceChildren(new Option("Escolha uma categoria", ""));
  result.categorias.forEach((category) => {
    const option = new Option(category.label, category.id);
    option.dataset.section = category.section;
    adminCategory.add(option);
  });
  updateAdminFields();
}

async function loadPendingAdminRecords() {
  const response = await fetch("/api/v1/admin/catalogo", { credentials: "same-origin" });
  if (!response.ok) throw new Error("Não consegui carregar os rascunhos.");
  const { itens } = await response.json();
  adminPendingList.replaceChildren();
  if (!itens.length) {
    adminPendingList.textContent = "Nenhum rascunho pendente.";
    return;
  }
  itens.forEach((item) => {
    const card = document.createElement("article");
    card.className = "admin-pending-card";
    const title = document.createElement("h4"); title.textContent = item.name;
    const description = document.createElement("p"); description.textContent = item.description || "Sem descrição.";
    const sourceLine = document.createElement("p"); sourceLine.textContent = `Fonte indicada: ${item.source_title || "não informada"}`;
    card.append(title, description, sourceLine);
    if (item.source_url && /^https:\/\//i.test(item.source_url)) {
      const link = document.createElement("a"); link.href = item.source_url; link.target = "_blank"; link.rel = "noopener noreferrer"; link.textContent = "Conferir fonte"; card.append(link);
    } else {
      const missing = document.createElement("p"); missing.textContent = "Sem link HTTPS de fonte; não pode ser publicado."; card.append(missing);
    }
    const publish = document.createElement("button");
    publish.type = "button"; publish.className = "secondary-action"; publish.textContent = "Publicar após conferência";
    publish.disabled = !item.source_url || !/^https:\/\//i.test(item.source_url);
    publish.addEventListener("click", async () => {
      const approved = window.confirm(`Você conferiu a informação e a fonte “${item.source_title || "fonte indicada"}” e confirma que sustentam o registro?`);
      if (!approved) return;
      const result = await fetch(`/api/v1/admin/catalogo/${encodeURIComponent(item.kind)}/${encodeURIComponent(item.id)}/publicar`, {
        method: "POST", credentials: "same-origin", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ confirma_revisao: true }),
      });
      if (result.ok) { setAdminMessage(adminSaveMessage, "Registro publicado com a fonte conferida."); await loadPendingAdminRecords(); }
      else { const error = await result.json().catch(() => ({})); setAdminMessage(adminSaveMessage, error.detail || "Não consegui publicar o registro.", true); }
    });
    card.append(publish); adminPendingList.append(card);
  });
}

adminLoginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const username = adminLoginForm.elements.username.value.trim();
  const password = adminLoginForm.elements.password.value;
  setAdminMessage(adminLoginMessage, "Conferindo o acesso local…");
  const response = await fetch("/api/v1/admin/login", {
    method: "POST", credentials: "same-origin", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  }).catch(() => null);
  adminLoginForm.elements.password.value = "";
  if (response?.ok) {
    adminNav.hidden = false;
    adminLoginCard.hidden = true;
    adminWorkspace.hidden = false;
    await loadAdminWorkspace();
  } else {
    const error = await response?.json().catch(() => ({}));
    const detail = error?.detail || "Não consegui validar o login local.";
    setAdminMessage(adminLoginMessage, detail === "Configure o acesso administrativo local antes de entrar."
      ? "A administração ainda não foi configurada. No PowerShell, execute: python -m assistente.dados.configurar_admin"
      : detail, true);
  }
});

adminKind.addEventListener("change", updateAdminFields);

adminCatalogForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!adminCatalogForm.reportValidity()) return;
  const formData = new FormData(adminCatalogForm);
  const payload = Object.fromEntries(formData.entries());
  payload.confirma_fonte = formData.get("admin-confirm-source") === "on";
  payload.name = payload.kind === "municipal_fact" ? (payload.label || payload.name) : payload.name;
  for (const field of ["edition_year", "latitude", "longitude"]) {
    if (payload[field]) payload[field] = Number(payload[field]);
  }
  for (const field of ["category_id", "description", "address", "neighborhood", "phone", "whatsapp", "email", "hours", "website", "event_date", "edition_year", "latitude", "longitude", "location", "topic", "label", "value", "reference_year"]) {
    if (!payload[field]) delete payload[field];
  }
  setAdminMessage(adminSaveMessage, "Salvando rascunho privado…");
  const response = await fetch("/api/v1/admin/catalogo", {
    method: "POST", credentials: "same-origin", headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  }).catch(() => null);
  if (response?.ok) {
    adminCatalogForm.reset();
    updateAdminFields();
    setAdminMessage(adminSaveMessage, "Rascunho salvo. Ele ainda não aparece publicamente nem na resposta da IA.");
    await loadPendingAdminRecords();
  } else {
    const error = await response?.json().catch(() => ({}));
    setAdminMessage(adminSaveMessage, error?.detail || "Não consegui salvar o rascunho local.", true);
  }
});

document.querySelector("#admin-logout").addEventListener("click", async () => {
  await fetch("/api/v1/admin/session", { method: "DELETE", credentials: "same-origin" }).catch(() => null);
  adminNav.hidden = true;
  adminLoginCard.hidden = false;
  adminWorkspace.hidden = true;
  setSection("home");
});

sectionLinks.forEach((link) => {
  link.addEventListener("click", (event) => {
    event.preventDefault();
    setSection(link.dataset.section);
  });
});

menuToggle.addEventListener("click", () => {
  const open = !sidebar.classList.contains("is-open");
  sidebar.classList.toggle("is-open", open);
  sidebar.inert = !open && matchMedia("(max-width:700px)").matches;
  mobileScrim.hidden = !open;
  menuToggle.setAttribute("aria-expanded", String(open));
  menuToggle.setAttribute("aria-label", open ? "Fechar menu" : "Abrir menu");
});

mobileScrim.addEventListener("click", closeMobileMenu);
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closeMobileMenu();
});
document.querySelector("#mobile-home").addEventListener("click", () => setSection("home"));
document.querySelector("#mobile-help").addEventListener("click", () => document.querySelector("#help-button").click());
closeMobileMenu();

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
if (!["fluxo", "captura-fluxo", "handoff", "captura-handoff"].includes(captureMode)) {
  const route = captureMode === "assistente" ? "assistant" : captureMode;
  setSection(sections[route] ? route : "home");
}
