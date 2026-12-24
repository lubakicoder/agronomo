const API_BASE_URL = "http://127.0.0.1:8000";
let state = { fontScale: 1, user: null };

document.addEventListener("DOMContentLoaded", async () => {
  try {
    state.user = await apiFetch("/agricultor/perfil");
    ativarAreaLogada();
  } catch (e) {
  }
});

function alterarFonte(delta) {
  state.fontScale = Math.min(1.4, Math.max(0.85, +(state.fontScale + delta).toFixed(2)));
  document.documentElement.style.setProperty("--font-scale", state.fontScale);
}

function alternarContraste() {
  const ativo = document.body.classList.toggle("high-contrast");
  const btn = document.getElementById("btn-contrast");
  btn.setAttribute("aria-pressed", ativo);
  btn.textContent = ativo ? "Contraste Normal" : "Alto Contraste";
}

function lerRecomendacaoEmVozAlta() {
  if (!("speechSynthesis" in window)) {
    mostrarAlerta("O seu navegador não suporta leitura por voz.", "error");
    return;
  }
  window.speechSynthesis.cancel();
  const texto = document.getElementById("ai-text-content").innerText;
  const fala = new SpeechSynthesisUtterance(texto);
  fala.lang = "pt-PT";
  fala.rate = 0.95;
  window.speechSynthesis.speak(fala);
}

function pararLeitura() {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
}


function navegar(viewId) {
  pararLeitura();
  document.querySelectorAll(".spa-view").forEach(v => v.classList.remove("active"));
  document.getElementById(viewId).classList.add("active");

  document.querySelectorAll(".nav-btn[data-target]").forEach(btn => {
    btn.classList.toggle("active", btn.dataset.target === viewId);
  });

  if (viewId === "view-history") carregarHistorico();
  if (viewId === "view-profile") renderizarPerfil();
}

function mostrarAlerta(mensagem, tipo = "info") {
  const box = document.getElementById("global-alert");
  box.className = `status-banner show status-${tipo}`;
  box.textContent = mensagem;
  setTimeout(() => box.classList.remove("show"), 6000);
}

function alternarAuthTab(tab) {
  const isLogin = tab === "login";
  document.getElementById("form-login").style.display = isLogin ? "block" : "none";
  document.getElementById("form-register").style.display = isLogin ? "none" : "block";
  document.getElementById("tab-login").className = isLogin ? "btn btn-primary" : "btn btn-secondary";
  document.getElementById("tab-register").className = !isLogin ? "btn btn-primary" : "btn btn-secondary";
}

function capturarGPS() {
  if (!navigator.geolocation) {
    return mostrarAlerta("GPS não suportado neste dispositivo.", "error");
  }
  mostrarAlerta("A obter coordenadas da lavoura...", "info");
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      document.getElementById("reg-lat").value = pos.coords.latitude.toFixed(5);
      document.getElementById("reg-lon").value = pos.coords.longitude.toFixed(5);
      mostrarAlerta("Localização capturada com sucesso!", "success");
    },
    () => mostrarAlerta("Erro ao obter localização. Verifique as permissões.", "error")
  );
}


async function apiFetch(endpoint, options = {}, tentarRefresh = true) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...options.headers
    }
  });

  if (response.status === 401 && tentarRefresh && !endpoint.startsWith("/auth/")) {
    const refreshRes = await fetch(`${API_BASE_URL}/auth/refresh`, {
      method: "POST",
      credentials: "include"
    });
    if (refreshRes.ok) {
      return apiFetch(endpoint, options, false);
    }
  }

  if (!response.ok) {
    const err = await response.json().catch(() => ({ detail: "Erro no servidor." }));
    throw new Error(err.detail || "Erro desconhecido");
  }
  return response.json();
}

async function handleLogin(e) {
  e.preventDefault();
  try {
    await apiFetch("/auth/login", {
      method: "POST",
      body: JSON.stringify({
        email: document.getElementById("login-email").value,
        senha: document.getElementById("login-senha").value
      })
    });
    state.user = await apiFetch("/agricultor/perfil");
    ativarAreaLogada();
  } catch (err) {
    mostrarAlerta(`Erro ao entrar: ${err.message}`, "error");
  }
}

async function handleRegister(e) {
  e.preventDefault();
  try {
    await apiFetch("/agricultor/", {
      method: "POST",
      body: JSON.stringify({
        nome: document.getElementById("reg-nome").value,
        email: document.getElementById("reg-email").value,
        numero: document.getElementById("reg-numero").value,
        senha: document.getElementById("reg-senha").value,
        latitude: parseFloat(document.getElementById("reg-lat").value),
        longitude: parseFloat(document.getElementById("reg-lon").value)
      })
    });
    mostrarAlerta("Conta criada com sucesso! Faça login.", "success");
    alternarAuthTab("login");
  } catch (err) {
    mostrarAlerta(`Erro no registo: ${err.message}`, "error");
  }
}

async function terminarSessao() {
  await apiFetch("/auth/logout", { method: "POST" }).catch(() => {});
  state.user = null;
  document.getElementById("main-nav").style.display = "none";
  navegar("view-auth");
}

function ativarAreaLogada() {
  document.getElementById("main-nav").style.display = "flex";
  document.getElementById("user-welcome").textContent =
    `Agricultor: ${state.user.nome} | Coordenadas: ${state.user.latitude}, ${state.user.longitude}`;
  navegar("view-dashboard");
  carregarClimaAtual();
}


async function carregarClimaAtual() {
  try {
    const [atualRes, prevRes] = await Promise.all([
      apiFetch("/previsao/weather/current"),
      apiFetch("/previsao/weather/forecast")
    ]);

    document.getElementById("val-temp").textContent = `${atualRes.clima_atual.temperatura} °C`;
    document.getElementById("val-chuva").textContent = `${atualRes.clima_atual.chuva} mm`;
    document.getElementById("val-humidade").textContent = `${atualRes.clima_atual.humidade} %`;
    document.getElementById("val-vento").textContent = `${atualRes.clima_atual.vento} km/h`;

    document.getElementById("forecast-container").innerHTML = prevRes.proximos_dias.map(d => `
      <div class="day-card">
        <strong>${d.data}</strong>
        <div class="day-temp">${d.temp_max}°C</div>
        <div class="day-rain">Chuva: ${d.chuva_mm} mm</div>
      </div>
    `).join("");
  } catch (err) {
    mostrarAlerta(`Erro ao carregar meteorologia: ${err.message}`, "error");
  }
}

async function pedirRecomendacao(e) {
  e.preventDefault();
  const btn = document.getElementById("btn-gerar-ia");
  btn.disabled = true;
  btn.textContent = "A analisar clima e consultar Agrônomo IA...";

  try {
    const res = await apiFetch("/previsao/risk/recommendation", {
      method: "POST",
      body: JSON.stringify({
        cultura: document.getElementById("ia-cultura").value,
        fase: document.getElementById("ia-fase").value
      })
    });

    const container = document.getElementById("ai-output-container");
    const box = document.getElementById("ai-box");
    const badge = document.getElementById("ai-badge");
    const prob = res.risco.probabilidade;
    const isCritico = prob > 0.7;

    box.className = isCritico ? "ai-result-box alerta-vermelho" : "ai-result-box";
    badge.className = isCritico ? "badge badge-danger" : "badge badge-safe";
    badge.textContent = isCritico
      ? `ALERTA VERMELHO — Risco ${(prob * 100).toFixed(0)}% (${res.risco.tipo})`
      : `Risco Controlado — ${(prob * 100).toFixed(0)}% (${res.risco.tipo})`;

    document.getElementById("ai-text-content").textContent = res.recomendacao;
    container.style.display = "block";
    container.scrollIntoView({ behavior: "smooth" });
  } catch (err) {
    mostrarAlerta(`Erro na recomendação: ${err.message}`, "error");
  } finally {
    btn.disabled = false;
    btn.textContent = "Analisar Risco e Gerar Recomendação";
  }
}

async function carregarHistorico() {
  const list = document.getElementById("history-list");
  list.innerHTML = "<p>A carregar registos...</p>";

  try {
    const items = await apiFetch("/previsao/risk/history");
    if (!items.length) {
      list.innerHTML = "<p>Ainda não existem consultas registadas no seu histórico.</p>";
      return;
    }

    list.innerHTML = items.map(item => `
      <article class="history-item">
        <div class="history-header">
          <span><strong>Cultura:</strong> ${item.cultura.toUpperCase()} (${item.fase})</span>
          <span>${new Date(item.data_consulta).toLocaleString("pt-AO")}</span>
        </div>
        <p class="history-meta">
          <strong>Clima:</strong> ${item.temperatura}°C | Chuva: ${item.chuva}mm | Humidade: ${item.humidade}% |
          <strong>Risco:</strong> ${(item.probabilidade_risco * 100).toFixed(0)}% (${item.tipo_risco})
        </p>
        <p class="history-rec">${item.recomendacao}</p>
      </article>
    `).join("");
  } catch (err) {
    list.innerHTML = `<p>Erro ao carregar histórico: ${err.message}</p>`;
  }
}

function renderizarPerfil() {
  if (!state.user) return;
  document.getElementById("profile-details").innerHTML = `
    <p><strong>Nome:</strong> ${state.user.nome}</p>
    <p><strong>Email:</strong> ${state.user.email}</p>
    <p><strong>Telefone:</strong> ${state.user.numero}</p>
    <p><strong>Latitude:</strong> ${state.user.latitude}</p>
    <p><strong>Longitude:</strong> ${state.user.longitude}</p>`;
}
