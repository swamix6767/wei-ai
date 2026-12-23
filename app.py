<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>WEI AI — Нейросеть</title>

  <!-- Tailwind CSS -->
  <script src="https://cdn.tailwindcss.com"></script>

  <!-- Google Fonts: Syne (Display), Space Grotesk / Inter (Body), JetBrains Mono (Code) -->
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link
    href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&family=Space+Grotesk:wght@400;500;600;700&family=Syne:wght@700;800&display=swap"
    rel="stylesheet"
  />

  <!-- Lenis Smooth Scroll -->
  <script src="https://unpkg.com/lenis@1.1.13/dist/lenis.min.js"></script>

  <style>
    :root {
      --bg: #17191D;
      --panel: #25282E;
      --border: #454A53;
      --accent: #B9BEC8;
      --text: #E7E9ED;
      --muted: #9BA1AE;
      --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
    }

    * {
      box-sizing: border-box;
    }

    html,
    body {
      background-color: var(--bg);
      color: var(--text);
      font-family: "Inter", "Space Grotesk", sans-serif;
      margin: 0;
      padding: 0;
      overflow-x: hidden;
      -webkit-font-smoothing: antialiased;
      -moz-osx-font-smoothing: grayscale;
    }

    @media (pointer: fine) {
      body, a, button, input, textarea, summary {
        cursor: none !important;
      }
    }

    .font-display {
      font-family: "Syne", "Inter", sans-serif;
    }

    .font-mono-tech {
      font-family: "JetBrains Mono", monospace;
    }

    /* Тонкий зернистый слой */
    .noise-overlay {
      position: fixed;
      inset: 0;
      pointer-events: none;
      z-index: 90;
      opacity: 0.03;
      background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)'/%3E%3C/svg%3E");
    }

    /* Прелоадер */
    #preloader {
      position: fixed;
      inset: 0;
      z-index: 999;
      background-color: var(--bg);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      padding: 1.75rem;
      transition: transform 0.95s var(--ease-out-expo), opacity 0.65s var(--ease-out-expo);
    }

    #preloader.done {
      transform: translateY(-100%);
      pointer-events: none;
    }

    /* Магнитный курсор */
    #cursor-dot {
      position: fixed;
      top: 0;
      left: 0;
      width: 10px;
      height: 10px;
      border-radius: 9999px;
      background-color: var(--text);
      pointer-events: none;
      z-index: 1000;
      transform: translate(-50%, -50%);
      mix-blend-mode: difference;
      transition: width 0.3s var(--ease-out-expo), height 0.3s var(--ease-out-expo);
    }

    #cursor-dot.cursor-active {
      width: 42px;
      height: 42px;
    }

    @media (pointer: coarse) {
      #cursor-dot {
        display: none;
      }
    }

    /* Нейронное ядро в Hero */
    .orb-wrapper {
      position: relative;
      width: min(290px, 64vw);
      height: min(290px, 64vw);
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .orb-glow {
      position: absolute;
      inset: 10%;
      border-radius: 50%;
      background: radial-gradient(
        circle at 38% 32%,
        rgba(231, 233, 237, 0.24) 0%,
        rgba(185, 190, 200, 0.08) 45%,
        rgba(23, 25, 29, 0) 75%
      );
      filter: blur(22px);
      animation: pulseOrb 6.5s ease-in-out infinite alternate;
    }

    .orb-ring {
      position: absolute;
      inset: 0;
      border-radius: 50%;
      border: 1px solid rgba(185, 190, 200, 0.2);
      animation: spinSlow 26s linear infinite;
    }

    .orb-ring-2 {
      inset: 15%;
      border-style: dashed;
      border-color: rgba(185, 190, 200, 0.24);
      animation: spinReverse 34s linear infinite;
    }

    @keyframes pulseOrb {
      0% { transform: scale(0.95); opacity: 0.72; }
      100% { transform: scale(1.06); opacity: 1; }
    }

    @keyframes spinSlow {
      from { transform: rotate(0deg); }
      to { transform: rotate(360deg); }
    }

    @keyframes spinReverse {
      from { transform: rotate(360deg); }
      to { transform: rotate(0deg); }
    }

    /* Плавное появление сообщений */
    .msg-enter {
      animation: msgFadeUp 0.42s var(--ease-out-expo) both;
    }

    @keyframes msgFadeUp {
      from {
        opacity: 0;
        transform: translateY(10px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }

    /* Курсор печати */
    .typing-cursor {
      display: inline-block;
      width: 7px;
      height: 14px;
      background-color: var(--accent);
      margin-left: 3px;
      vertical-align: -2px;
      animation: blinkCursor 0.85s steps(2, start) infinite;
    }

    @keyframes blinkCursor {
      to { opacity: 0; }
    }

    /* Блоки кода */
    .code-block {
      background: #111317;
      border: 1px solid var(--border);
      border-radius: 12px;
      overflow: hidden;
      margin: 0.65rem 0;
    }

    .code-block-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0.45rem 0.75rem;
      background: rgba(255, 255, 255, 0.03);
      border-bottom: 1px solid rgba(69, 74, 83, 0.65);
      font-family: "JetBrains Mono", monospace;
      font-size: 11px;
      color: var(--accent);
    }

    .code-block pre {
      margin: 0;
      padding: 0.85rem;
      overflow-x: auto;
      font-family: "JetBrains Mono", monospace;
      font-size: 12.5px;
      line-height: 1.55;
      color: var(--text);
    }

    /* Кастомный скроллбар */
    ::-webkit-scrollbar {
      width: 7px;
      height: 7px;
    }

    ::-webkit-scrollbar-thumb {
      background: var(--border);
      border-radius: 999px;
    }
  </style>
</head>
<body>
  <div class="noise-overlay"></div>
  <div id="cursor-dot"></div>

  <!-- Прелоадер -->
  <div id="preloader" aria-label="Загрузка WEI AI">
    <div class="flex items-center justify-between font-mono-tech text-xs tracking-widest text-[#9BA1AE]">
      <span>INIT // WEI_CORE</span>
      <span>2026</span>
    </div>

    <div class="my-auto flex flex-col items-center text-center">
      <div class="font-display text-5xl sm:text-7xl font-extrabold tracking-tight text-[#E7E9ED] mb-4">
        WEI AI
      </div>
      <div class="w-48 sm:w-64 h-[1px] bg-[#454A53]/60 overflow-hidden">
        <div id="preloader-bar" class="h-full bg-[#E7E9ED] w-0 transition-all duration-100 ease-linear"></div>
      </div>
    </div>

    <div class="flex items-end justify-between font-mono-tech">
      <span class="text-xs tracking-widest text-[#9BA1AE]">ЗАГРУЗКА ИНТЕРФЕЙСА</span>
      <span id="preloader-percent" class="text-4xl sm:text-5xl font-medium tracking-tight text-[#E7E9ED]">00%</span>
    </div>
  </div>

  <!-- Минималистичная шапка -->
  <header class="fixed top-0 left-0 right-0 z-50 border-b border-[#454A53]/70 bg-[#17191D]/80 backdrop-blur-md">
    <div class="max-w-5xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-3">
      <a href="#top" class="magnetic font-display font-extrabold text-lg sm:text-xl tracking-tight text-[#E7E9ED] flex items-center gap-2">
        <span class="text-[#B9BEC8]">✦</span>
        <span>WEI AI</span>
      </a>

      <div class="flex items-center gap-2 sm:gap-3">
        <span id="connection-badge" class="hidden sm:inline-flex items-center gap-2 font-mono-tech text-[11px] tracking-wider px-3 py-1.5 rounded-xl bg-[#25282E] border border-[#454A53]/70 text-[#B9BEC8]">
          <span class="w-2 h-2 rounded-full bg-[#B9BEC8]"></span>
          <span>ДЕМО-РЕЖИМ</span>
        </span>
        <button
          id="clear-chat-btn"
          type="button"
          class="magnetic font-mono-tech text-xs px-3.5 py-2 rounded-xl bg-[#25282E] border border-[#454A53] text-[#E7E9ED] hover:border-[#B9BEC8] transition-colors"
        >
          Очистить чат
        </button>
      </div>
    </div>
  </header>

  <main id="top" class="pt-24 pb-16 px-4 sm:px-6 max-w-5xl mx-auto">
    <!-- Компактный Hero с параллаксом -->
    <section class="relative py-8 sm:py-12 mb-6 flex flex-col items-center text-center overflow-hidden">
      <div id="hero-orb" class="relative mb-5 will-change-transform">
        <div class="orb-wrapper">
          <div class="orb-glow"></div>
          <div class="orb-ring"></div>
          <div class="orb-ring orb-ring-2"></div>
          <svg class="relative z-10 w-36 h-36 sm:w-44 sm:h-44 text-[#E7E9ED]" viewBox="0 0 240 240" fill="none">
            <defs>
              <radialGradient id="weiOrbGrad" cx="42%" cy="34%" r="62%">
                <stop offset="0%" stop-color="#E7E9ED" stop-opacity="0.9" />
                <stop offset="50%" stop-color="#454A53" stop-opacity="0.45" />
                <stop offset="100%" stop-color="#17191D" stop-opacity="0.95" />
              </radialGradient>
            </defs>
            <circle cx="120" cy="120" r="64" fill="url(#weiOrbGrad)" stroke="rgba(185,190,200,0.45)" stroke-width="0.9" />
            <ellipse cx="120" cy="120" rx="92" ry="28" stroke="rgba(185,190,200,0.3)" stroke-width="0.8" transform="rotate(-22 120 120)" />
            <circle cx="120" cy="120" r="4" fill="#E7E9ED" />
          </svg>
        </div>
      </div>

      <div id="hero-title" class="will-change-transform">
        <p class="font-mono-tech text-[11px] tracking-[0.28em] text-[#B9BEC8] uppercase mb-2">
          BEHIND THE CODE
        </p>
        <h1 class="font-display text-4xl sm:text-6xl font-extrabold tracking-tight text-[#E7E9ED] leading-[0.95]">
          Задай вопрос WEI AI
        </h1>
        <p class="mt-3 text-sm sm:text-base text-[#9BA1AE] max-w-xl mx-auto">
          Быстрые ответы, разбор кода и идеи без лишних меню. История хранится локально.
        </p>
      </div>
    </section>

    <!-- Сворачиваемые настройки подключения -->
    <details id="settings-drawer" class="mb-6 rounded-2xl bg-[#25282E] border border-[#454A53]/80 overflow-hidden">
      <summary class="magnetic list-none px-5 py-3.5 flex items-center justify-between text-xs sm:text-sm font-mono-tech text-[#B9BEC8] hover:text-[#E7E9ED] transition-colors">
        <span class="flex items-center gap-2">
          <span>⚙</span>
          <span>Настройки подключения (Gemini API / прокси GigaChat)</span>
        </span>
        <span class="text-[11px] text-[#9BA1AE]">РАЗВЕРНУТЬ</span>
      </summary>

      <div class="px-5 pb-5 pt-2 border-t border-[#454A53]/50 grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label for="gemini-key-input" class="block font-mono-tech text-[11px] text-[#B9BEC8] mb-1.5">
            Gemini API Key (опционально)
          </label>
          <input
            id="gemini-key-input"
            type="password"
            autocomplete="off"
            placeholder="AIza..."
            class="w-full rounded-xl bg-[#17191D] border border-[#454A53] px-3.5 py-2.5 text-sm font-mono-tech text-[#E7E9ED] placeholder:text-[#6E7480] focus:outline-none focus:border-[#B9BEC8]"
          />
          <p class="mt-1 text-[11px] text-[#9BA1AE]">
            Сохраняется только в вашем браузере (localStorage).
          </p>
        </div>

        <div>
          <label for="proxy-url-input" class="block font-mono-tech text-[11px] text-[#B9BEC8] mb-1.5">
            URL бэкенда / прокси GigaChat (например, /api/chat)
          </label>
          <input
            id="proxy-url-input"
            type="url"
            autocomplete="off"
            placeholder="https://your-backend.example.com/api/chat"
            class="w-full rounded-xl bg-[#17191D] border border-[#454A53] px-3.5 py-2.5 text-sm font-mono-tech text-[#E7E9ED] placeholder:text-[#6E7480] focus:outline-none focus:border-[#B9BEC8]"
          />
          <p class="mt-1 text-[11px] text-[#9BA1AE]">
            Если указан, запросы уходят туда с массивом последних сообщений.
          </p>
        </div>

        <div class="md:col-span-2 flex flex-wrap items-center justify-between gap-3 pt-1">
          <span id="settings-status" class="font-mono-tech text-[11px] text-[#9BA1AE]">
            Ключи не заданы — используется безопасный демо-ответ.
          </span>
          <div class="flex items-center gap-2">
            <button
              id="clear-settings-btn"
              type="button"
              class="magnetic font-mono-tech text-xs px-3.5 py-2 rounded-xl bg-[#17191D] border border-[#454A53] text-[#9BA1AE] hover:text-[#E7E9ED]"
            >
              Сбросить
            </button>
            <button
              id="save-settings-btn"
              type="button"
              class="magnetic font-mono-tech text-xs px-4 py-2 rounded-xl bg-[#E7E9ED] text-[#17191D] font-semibold hover:bg-[#B9BEC8] transition-colors"
            >
              Сохранить
            </button>
          </div>
        </div>
      </div>
    </details>

    <!-- Рабочая область чата -->
    <section
      aria-label="Чат с WEI AI"
      class="rounded-2xl bg-[#25282E] border border-[#454A53] overflow-hidden flex flex-col"
    >
      <!-- Быстрые стартовые промпты -->
      <div class="px-4 sm:px-6 py-3.5 border-b border-[#454A53]/70 bg-[#17191D]/45 flex flex-wrap items-center gap-2">
        <span class="font-mono-tech text-[11px] text-[#9BA1AE] mr-1">Старт:</span>
        <button
          type="button"
          data-prompt="Объясни простыми словами, как работает нейронная сеть и внимание (attention)."
          class="magnetic starter-prompt text-xs px-3 py-1.5 rounded-xl bg-[#25282E] border border-[#454A53]/80 text-[#E7E9ED] hover:border-[#B9BEC8] transition-colors"
        >
          Объяснить концепцию
        </button>
        <button
          type="button"
          data-prompt="Напиши короткий и чистый скрипт на Python для обращения к API с ретраями."
          class="magnetic starter-prompt text-xs px-3 py-1.5 rounded-xl bg-[#25282E] border border-[#454A53]/80 text-[#E7E9ED] hover:border-[#B9BEC8] transition-colors"
        >
          Написать код
        </button>
        <button
          type="button"
          data-prompt="Придумай 5 сильных идей для развития проекта WEI AI."
          class="magnetic starter-prompt text-xs px-3 py-1.5 rounded-xl bg-[#25282E] border border-[#454A53]/80 text-[#E7E9ED] hover:border-[#B9BEC8] transition-colors"
        >
          Мозговой штурм
        </button>
      </div>

      <!-- Лента сообщений -->
      <div
        id="chat-messages"
        class="min-h-[340px] max-h-[56vh] overflow-y-auto px-4 sm:px-6 py-6 space-y-4"
      ></div>

      <!-- Форма ввода -->
      <form id="chat-form" class="p-3 sm:p-4 border-t border-[#454A53]/80 bg-[#17191D]/70 flex items-end gap-2.5">
        <textarea
          id="chat-input"
          rows="1"
          placeholder="Напишите вопрос... (Enter — отправить, Shift+Enter — новая строка)"
          class="flex-1 resize-none rounded-2xl bg-[#25282E] border border-[#454A53] px-4 py-3 text-sm text-[#E7E9ED] placeholder:text-[#8E94A2] focus:outline-none focus:border-[#B9BEC8] max-h-40"
        ></textarea>
        <button
          id="send-btn"
          type="submit"
          class="magnetic shrink-0 rounded-2xl bg-[#E7E9ED] text-[#17191D] font-semibold text-sm px-5 py-3 hover:bg-[#B9BEC8] disabled:opacity-45 transition-colors"
        >
          Отправить
        </button>
      </form>
    </section>
  </main>

  <script>
    (function () {
      const STORAGE_MESSAGES_KEY = "wei_ai_messages_v1";
      const STORAGE_SETTINGS_KEY = "wei_ai_settings_v1";
      const MAX_HISTORY = 16;

      const SYSTEM_INSTRUCTION =
        "Ты — WEI AI, умный, точный и лаконичный ассистент. Отвечай на русском языке, " +
        "структурируй мысли, проверяй логику и оформляй код в блоки ```язык.";

      // 1. Прелоадер
      const preloader = document.getElementById("preloader");
      const preloaderPercent = document.getElementById("preloader-percent");
      const preloaderBar = document.getElementById("preloader-bar");

      let progress = 0;
      const stepPreloader = () => {
        progress = Math.min(100, progress + (progress < 70 ? 9 : 4.5));
        preloaderPercent.textContent = String(Math.floor(progress)).padStart(2, "0") + "%";
        preloaderBar.style.width = progress + "%";
        if (progress < 100) {
          setTimeout(() => requestAnimationFrame(stepPreloader), 28);
        } else {
          setTimeout(() => preloader.classList.add("done"), 180);
        }
      };
      stepPreloader();

      // 2. Плавный скролл Lenis
      let lenis = null;
      try {
        if (typeof Lenis !== "undefined") {
          lenis = new Lenis({
            duration: 1.2,
            easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
            smoothWheel: true,
          });
          const raf = (time) => {
            lenis.raf(time);
            requestAnimationFrame(raf);
          };
          requestAnimationFrame(raf);
        }
      } catch (_) {}

      // 3. Магнитный курсор на десктопе
      const cursorDot = document.getElementById("cursor-dot");
      if (cursorDot && window.matchMedia("(pointer: fine)").matches) {
        let tx = window.innerWidth / 2;
        let ty = window.innerHeight / 2;
        let cx = tx;
        let cy = ty;

        window.addEventListener("mousemove", (e) => {
          tx = e.clientX;
          ty = e.clientY;
        }, { passive: true });

        const loopCursor = () => {
          cx += (tx - cx) * 0.2;
          cy += (ty - cy) * 0.2;
          cursorDot.style.left = cx + "px";
          cursorDot.style.top = cy + "px";
          requestAnimationFrame(loopCursor);
        };
        loopCursor();

        document.querySelectorAll("a, button, input, textarea, summary, .magnetic").forEach((el) => {
          el.addEventListener("mouseenter", () => cursorDot.classList.add("cursor-active"));
          el.addEventListener("mouseleave", () => cursorDot.classList.remove("cursor-active"));
        });
      }

      // 4. Параллакс Hero
      const heroOrb = document.getElementById("hero-orb");
      const heroTitle = document.getElementById("hero-title");
      window.addEventListener("scroll", () => {
        const y = window.scrollY;
        if (y > window.innerHeight) return;
        if (heroOrb) heroOrb.style.transform = `translate3d(0, ${y * 0.12}px, 0)`;
        if (heroTitle) heroTitle.style.transform = `translate3d(0, ${y * -0.06}px, 0)`;
      }, { passive: true });

      // 5. Настройки (Gemini API / прокси GigaChat)
      const geminiKeyInput = document.getElementById("gemini-key-input");
      const proxyUrlInput = document.getElementById("proxy-url-input");
      const saveSettingsBtn = document.getElementById("save-settings-btn");
      const clearSettingsBtn = document.getElementById("clear-settings-btn");
      const settingsStatus = document.getElementById("settings-status");
      const connectionBadge = document.getElementById("connection-badge");

      function loadSettings() {
        try {
          const raw = localStorage.getItem(STORAGE_SETTINGS_KEY);
          return raw ? JSON.parse(raw) : { geminiKey: "", proxyUrl: "" };
        } catch (_) {
          return { geminiKey: "", proxyUrl: "" };
        }
      }

      let settings = loadSettings();
      geminiKeyInput.value = settings.geminiKey || "";
      proxyUrlInput.value = settings.proxyUrl || "";

      function updateConnectionUI() {
        if (settings.proxyUrl) {
          settingsStatus.textContent = "Активен прокси-эндпоинт: " + settings.proxyUrl;
          connectionBadge.innerHTML = '<span class="w-2 h-2 rounded-full bg-emerald-400"></span><span>ПРОКСИ AI</span>';
        } else if (settings.geminiKey) {
          settingsStatus.textContent = "Активен Gemini API (gemini-3-flash-preview).";
          connectionBadge.innerHTML = '<span class="w-2 h-2 rounded-full bg-emerald-400"></span><span>GEMINI API</span>';
        } else {
          settingsStatus.textContent = "Ключи не заданы — используется безопасный демо-ответ.";
          connectionBadge.innerHTML = '<span class="w-2 h-2 rounded-full bg-[#B9BEC8]"></span><span>ДЕМО-РЕЖИМ</span>';
        }
      }
      updateConnectionUI();

      saveSettingsBtn.addEventListener("click", () => {
        settings = {
          geminiKey: geminiKeyInput.value.trim(),
          proxyUrl: proxyUrlInput.value.trim(),
        };
        try {
          localStorage.setItem(STORAGE_SETTINGS_KEY, JSON.stringify(settings));
        } catch (_) {}
        updateConnectionUI();
      });

      clearSettingsBtn.addEventListener("click", () => {
        settings = { geminiKey: "", proxyUrl: "" };
        geminiKeyInput.value = "";
        proxyUrlInput.value = "";
        try {
          localStorage.removeItem(STORAGE_SETTINGS_KEY);
        } catch (_) {}
        updateConnectionUI();
      });

      // 6. Состояние и рендер сообщений (с безопасным форматированием кода)
      const messagesEl = document.getElementById("chat-messages");
      const chatForm = document.getElementById("chat-form");
      const chatInput = document.getElementById("chat-input");
      const sendBtn = document.getElementById("send-btn");
      const clearChatBtn = document.getElementById("clear-chat-btn");

      function loadMessages() {
        try {
          const raw = localStorage.getItem(STORAGE_MESSAGES_KEY);
          const parsed = raw ? JSON.parse(raw) : [];
          return Array.isArray(parsed) ? parsed.slice(-MAX_HISTORY) : [];
        } catch (_) {
          return [];
        }
      }

      let messages = loadMessages();

      function saveMessages() {
        messages = messages.slice(-MAX_HISTORY);
        try {
          localStorage.setItem(STORAGE_MESSAGES_KEY, JSON.stringify(messages));
        } catch (_) {}
      }

      function copyToClipboard(text, btn) {
        try {
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(text).catch(() => {});
          }
          const ta = document.createElement("textarea");
          ta.value = text;
          ta.style.position = "fixed";
          ta.style.opacity = "0";
          document.body.appendChild(ta);
          ta.select();
          document.execCommand("copy");
          document.body.removeChild(ta);
          const prev = btn.textContent;
          btn.textContent = "Скопировано";
          setTimeout(() => { btn.textContent = prev; }, 1400);
        } catch (_) {}
      }

      function renderFormattedText(container, text, isStreaming = false) {
        container.innerHTML = "";
        const fenceRegex = /```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g;
        let lastIndex = 0;
        let match;

        while ((match = fenceRegex.exec(text)) !== null) {
          if (match.index > lastIndex) {
            const plain = document.createElement("p");
            plain.className = "whitespace-pre-wrap leading-relaxed mb-2";
            plain.textContent = text.slice(lastIndex, match.index);
            container.appendChild(plain);
          }

          const lang = (match[1] || "code").toLowerCase();
          const codeContent = match[2];

          const block = document.createElement("div");
          block.className = "code-block";

          const header = document.createElement("div");
          header.className = "code-block-header";

          const langLabel = document.createElement("span");
          langLabel.textContent = lang;

          const copyBtn = document.createElement("button");
          copyBtn.type = "button";
          copyBtn.className = "hover:text-[#E7E9ED] transition-colors";
          copyBtn.textContent = "Копировать";
          copyBtn.addEventListener("click", () => copyToClipboard(codeContent, copyBtn));

          header.appendChild(langLabel);
          header.appendChild(copyBtn);

          const pre = document.createElement("pre");
          const code = document.createElement("code");
          code.textContent = codeContent;
          pre.appendChild(code);

          block.appendChild(header);
          block.appendChild(pre);
          container.appendChild(block);

          lastIndex = fenceRegex.lastIndex;
        }

        if (lastIndex < text.length) {
          const tail = document.createElement("p");
          tail.className = "whitespace-pre-wrap leading-relaxed";
          tail.textContent = text.slice(lastIndex);
          container.appendChild(tail);
        }

        if (isStreaming) {
          const cursor = document.createElement("span");
          cursor.className = "typing-cursor";
          container.appendChild(cursor);
        }
      }

      function createMessageBubble(role, text, isStreaming = false) {
        const isUser = role === "user";
        const row = document.createElement("div");
        row.className = `msg-enter flex ${isUser ? "justify-end" : "justify-start"}`;

        const bubble = document.createElement("div");
        bubble.className = isUser
          ? "max-w-[85%] sm:max-w-[75%] rounded-2xl px-4 py-3 bg-[#17191D] border border-[#B9BEC8]/45 text-[#E7E9ED] text-sm"
          : "w-full sm:max-w-[88%] rounded-2xl px-4 py-3.5 bg-[#17191D]/85 border border-[#454A53]/80 text-[#E7E9ED] text-sm";

        const meta = document.createElement("div");
        meta.className = "font-mono-tech text-[10px] tracking-widest text-[#9BA1AE] mb-1.5";
        meta.textContent = isUser ? "ВЫ" : "WEI AI";

        const body = document.createElement("div");
        renderFormattedText(body, text, isStreaming);

        bubble.appendChild(meta);
        bubble.appendChild(body);
        row.appendChild(bubble);
        messagesEl.appendChild(row);
        messagesEl.scrollTop = messagesEl.scrollHeight;

        return body;
      }

      function renderAllMessages() {
        messagesEl.innerHTML = "";
        if (!messages.length) {
          const empty = document.createElement("div");
          empty.className = "py-14 text-center font-mono-tech text-xs text-[#9BA1AE]";
          empty.textContent = "История пуста. Выберите стартовый промпт выше или напишите вопрос.";
          messagesEl.appendChild(empty);
          return;
        }
        messages.forEach((m) => createMessageBubble(m.role, m.content, false));
      }
      renderAllMessages();

      clearChatBtn.addEventListener("click", () => {
        messages = [];
        saveMessages();
        renderAllMessages();
      });

      // Автовысота textarea
      function resizeInput() {
        chatInput.style.height = "auto";
        chatInput.style.height = Math.min(chatInput.scrollHeight, 160) + "px";
      }
      chatInput.addEventListener("input", resizeInput);

      // 7. Запросы к ИИ (Прокси / Gemini API / Демо-ответ)
      async function fetchWithBackoff(url, options, retries = 3) {
        let delay = 900;
        for (let attempt = 0; attempt <= retries; attempt++) {
          const res = await fetch(url, options);
          if (res.status !== 429 && res.status < 500) return res;
          if (attempt === retries) return res;
          await new Promise((r) => setTimeout(r, delay));
          delay *= 2;
        }
      }

      async function queryProxy(history) {
        const res = await fetchWithBackoff(settings.proxyUrl, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            system: SYSTEM_INSTRUCTION,
            messages: history.slice(-MAX_HISTORY),
          }),
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        return data.reply || data.answer || data.message || JSON.stringify(data);
      }

      async function queryGemini(history) {
        const contents = history.slice(-MAX_HISTORY).map((m) => ({
          role: m.role === "assistant" ? "model" : "user",
          parts: [{ text: m.content }],
        }));

        const url = `https://generativelanguage.googleapis.com/v1beta/models/gemini-3-flash-preview:generateContent?key=${encodeURIComponent(settings.geminiKey)}`;
        const res = await fetchWithBackoff(url, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            systemInstruction: { parts: [{ text: SYSTEM_INSTRUCTION }] },
            contents,
          }),
        });
        if (!res.ok) throw new Error(`Gemini HTTP ${res.status}`);
        const data = await res.json();
        const text = data.candidates?.[0]?.content?.parts?.map((p) => p.text || "").join("") || "";
        if (!text) throw new Error("Пустой ответ от Gemini API");
        return text;
      }

      function buildDemoReply(prompt) {
        const q = prompt.toLowerCase();
        if (q.includes("python") || q.includes("код") || q.includes("скрипт")) {
          return (
            "Сейчас работает демо-режим (без ключа/прокси). Вот пример аккуратного запроса с повторами:\n\n" +
            "```python\n" +
            "import time\n" +
            "import requests\n\n" +
            "def ask_with_retry(url: str, payload: dict, attempts: int = 3) -> dict:\n" +
            "    delay = 1.0\n" +
            "    for i in range(attempts):\n" +
            "        res = requests.post(url, json=payload, timeout=30)\n" +
            "        if res.status_code < 500:\n" +
            "            res.raise_for_status()\n" +
            "            return res.json()\n" +
            "        time.sleep(delay)\n" +
            "        delay *= 2\n" +
            "    raise RuntimeError('Сервис недоступен')\n" +
            "```\n\n" +
            "Чтобы получать живые ответы, откройте блок «Настройки подключения» выше и укажите Gemini API Key или URL вашего прокси GigaChat."
          );
        }
        return (
          `Принято: «${prompt}».\n\n` +
          "Сейчас включён демо-режим без внешнего ключа. Раскройте «Настройки подключения» над чатом, " +
          "чтобы подключить Gemini API или свой бэкенд/прокси для GigaChat — история диалога сохранится."
        );
      }

      async function streamTextIntoBody(bodyEl, fullText) {
        let current = "";
        const chunkSize = fullText.length > 400 ? 12 : 4;
        for (let i = 0; i < fullText.length; i += chunkSize) {
          current += fullText.slice(i, i + chunkSize);
          renderFormattedText(bodyEl, current, true);
          messagesEl.scrollTop = messagesEl.scrollHeight;
          await new Promise((r) => setTimeout(r, 18));
        }
        renderFormattedText(bodyEl, fullText, false);
      }

      let isBusy = false;

      async function submitPrompt(rawPrompt) {
        const prompt = rawPrompt.trim();
        if (!prompt || isBusy) return;

        isBusy = true;
        sendBtn.disabled = true;

        if (!messages.length) messagesEl.innerHTML = "";

        messages.push({ role: "user", content: prompt });
        saveMessages();
        createMessageBubble("user", prompt, false);

        chatInput.value = "";
        resizeInput();

        const assistantBody = createMessageBubble("assistant", "Думаю...", true);

        let reply = "";
        try {
          if (settings.proxyUrl) {
            reply = await queryProxy(messages);
          } else if (settings.geminiKey) {
            reply = await queryGemini(messages);
          } else {
            reply = buildDemoReply(prompt);
          }
        } catch (err) {
          reply =
            `Не удалось получить ответ от API (${err.message || "ошибка сети"}).\n` +
            "Проверьте настройки подключения или используйте демо-ответ.";
        }

        await streamTextIntoBody(assistantBody, reply);
        messages.push({ role: "assistant", content: reply });
        saveMessages();

        isBusy = false;
        sendBtn.disabled = false;
        chatInput.focus();
      }

      chatForm.addEventListener("submit", (e) => {
        e.preventDefault();
        submitPrompt(chatInput.value);
      });

      chatInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
          e.preventDefault();
          submitPrompt(chatInput.value);
        }
      });

      document.querySelectorAll(".starter-prompt").forEach((btn) => {
        btn.addEventListener("click", () => {
          const p = btn.getAttribute("data-prompt") || "";
          submitPrompt(p);
        });
      });
    })();
  </script>
</body>
</html>
