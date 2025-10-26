const servidor = window.location.origin + "/";
let nome = "";
let ultimo = 0;
let conectado = false;
let recebendo = false;
let exibidas = new Set(); // controle para evitar duplicadas

// Função chamada ao clicar em "Entrar"
async function entrar() {
  // pega o campo correto do HTML (id="nome")
  nome = document.getElementById("nome").value.trim();
  if (!nome) return alert("Digite um nome para entrar!");

  const res = await fetch(servidor, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ op: "registrar", nome })
  });

  if (res.ok) {
    document.getElementById("loginArea").style.display = "none";
    document.getElementById("chatArea").style.display = "flex";
    conectado = true;
    adicionarMensagem(`✅ Você entrou como ${nome}`, "status");
    receberLoop();
  } else {
    alert("Erro ao se conectar com o servidor.");
  }
}


// Função para enviar mensagem
async function enviar() {
  if (!conectado) return;
  const texto = document.getElementById("msg").value.trim();
  if (!texto) return;

  document.getElementById("msg").value = "";

  await fetch(servidor, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ op: "enviar", nome, texto })
  });
}


// Loop contínuo de recebimento
async function receberLoop() {
  while (conectado) {
    await receber();
    await esperar(1200);
  }
}


// Função para receber mensagens
async function receber() {
  if (recebendo) return;
  recebendo = true;

  try {
    const res = await fetch(servidor, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ op: "receber", ultimo })
    });

    const data = await res.json();

    // Exibir novas mensagens
    if (Array.isArray(data.mensagens)) {
      data.mensagens.forEach(m => {
        if (!exibidas.has(m)) {
          exibidas.add(m);
          adicionarMensagem(m, m.startsWith(nome + ":") ? "eu" : "outro");
        }
      });
      ultimo = data.total;
    }

  } catch (e) {
    console.error("Erro ao receber:", e);
  } finally {
    recebendo = false;
  }
}


// Exibir mensagens formatadas no chat
function adicionarMensagem(texto, tipo) {
  const area = document.getElementById("mensagens");
  const msgDiv = document.createElement("div");
  msgDiv.classList.add("msg");

  if (tipo === "eu") {
    msgDiv.classList.add("eu");
    msgDiv.textContent = texto.replace(nome + ":", "Você:");
  } else if (tipo === "outro") {
    msgDiv.classList.add("outro");
    msgDiv.textContent = texto;
  } else {
    msgDiv.classList.add("status");
    msgDiv.textContent = texto;
  }

  area.appendChild(msgDiv);
  area.scrollTop = area.scrollHeight;
}

// Função utilitária para esperar
function esperar(ms) {
  return new Promise(r => setTimeout(r, ms));
}
