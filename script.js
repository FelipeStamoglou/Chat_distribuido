// ------------------------------------------------------------
// Este arquivo contém a lógica da INTERFACE CLIENTE (frontend)
// responsável por interagir com o servidor gateway HTTP (gateway_server.py).
// 
// O script realiza chamadas HTTP do tipo POST para registrar o usuário,
// enviar e receber mensagens do servidor RPC de forma contínua.
// 
// Ele representa a camada de aplicação do cliente dentro do modelo
// de sistema distribuído baseado em RPC, lidando com a comunicação,
// exibição e atualização das mensagens na interface.
// ------------------------------------------------------------


// Obtém o endereço base do servidor (gateway)
const servidor = window.location.origin + "/";

// Variáveis globais de controle
let nome = ""; // Nome do usuário conectado
let ultimo = 0; // Índice da última mensagem recebida
let conectado = false; // Indica se o usuário está logado no chat
let recebendo = false; // Impede chamadas simultâneas de recebimento
let exibidas = new Set(); // Armazena mensagens já exibidas (evita duplicações)


// ------------------------------------------------------------
// Função: entrar()
// ------------------------------------------------------------
// É chamada quando o usuário clica no botão "Entrar".
// Envia o nome digitado ao gateway HTTP, que repassa a chamada RPC
// ao servidor interno (chat_server.py) para registrar o cliente.
// ------------------------------------------------------------
async function entrar() {
  // Captura o nome digitado no campo de entrada
  nome = document.getElementById("nome").value.trim();

  // Impede o login com nome vazio
  if (!nome) return alert("Digite um nome para entrar!");

  // Realiza a requisição de registro ao servidor via POST
  const res = await fetch(servidor, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ op: "registrar", nome })
  });

  // Se o registro for bem-sucedido
  if (res.ok) {
    // Oculta a tela de login e exibe a área do chat
    document.getElementById("loginArea").style.display = "none";
    document.getElementById("chatArea").style.display = "flex";

    // Define status de conexão
    conectado = true;
    adicionarMensagem(`✅ Você entrou como ${nome}`, "status");

    // Inicia o loop de recebimento contínuo de mensagens
    receberLoop();
  } else {
    alert("Erro ao se conectar com o servidor.");
  }
}


// ------------------------------------------------------------
// Função: enviar()
// ------------------------------------------------------------
// Envia uma mensagem digitada pelo usuário ao servidor RPC.
// A mensagem é enviada via gateway HTTP utilizando a operação "enviar".
// ------------------------------------------------------------
async function enviar() {
  if (!conectado) return; // Evita envio sem estar conectado

  const texto = document.getElementById("msg").value.trim();
  if (!texto) return; // Ignora mensagens vazias

  // Limpa o campo após o envio
  document.getElementById("msg").value = "";

  // Requisição HTTP ao gateway, que chamará remotamente o RPC
  await fetch(servidor, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ op: "enviar", nome, texto })
  });
}


// ------------------------------------------------------------
// Função: receberLoop()
// ------------------------------------------------------------
// Responsável por manter o cliente sincronizado com o servidor.
// O loop executa indefinidamente enquanto o usuário estiver conectado,
// chamando a função "receber" em intervalos regulares.
// ------------------------------------------------------------
async function receberLoop() {
  while (conectado) {
    await receber();
    await esperar(1200); // Intervalo de 1,2 segundos entre as requisições
  }
}


// ------------------------------------------------------------
// Função: receber()
// ------------------------------------------------------------
// Solicita ao servidor as mensagens novas desde a última recebida.
// O gateway executa a operação RPC "receber_mensagens" e devolve
// apenas as mensagens que ainda não foram vistas.
// ------------------------------------------------------------
async function receber() {
  if (recebendo) return; // Impede múltiplas execuções simultâneas
  recebendo = true;

  try {
    const res = await fetch(servidor, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ op: "receber", ultimo })
    });

    const data = await res.json();

    // Verifica se há mensagens novas e exibe na interface
    if (Array.isArray(data.mensagens)) {
      data.mensagens.forEach(m => {
        // Exibe apenas mensagens que ainda não foram mostradas
        if (!exibidas.has(m)) {
          exibidas.add(m);
          adicionarMensagem(m, m.startsWith(nome + ":") ? "eu" : "outro");
        }
      });
      // Atualiza o índice do total de mensagens conhecidas
      ultimo = data.total;
    }

  } catch (e) {
    console.error("Erro ao receber:", e);
  } finally {
    recebendo = false; // Libera o bloqueio para a próxima iteração
  }
}


// ------------------------------------------------------------
// Função: adicionarMensagem(texto, tipo)
// ------------------------------------------------------------
// Cria dinamicamente os elementos HTML para exibir as mensagens
// no painel do chat, diferenciando entre:
//   - Mensagens do próprio usuário ("eu")
//   - Mensagens de outros usuários ("outro")
//   - Mensagens de status do sistema ("status")
// ------------------------------------------------------------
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

  // Adiciona a mensagem na área principal e rola para o final
  area.appendChild(msgDiv);
  area.scrollTop = area.scrollHeight;
}

// ------------------------------------------------------------
// Função: esperar(ms)
// ------------------------------------------------------------
// Função utilitária que cria um atraso entre as chamadas do loop,
// simulando um comportamento assíncrono controlado.
// Utilizada em "receberLoop()" para evitar sobrecarga de requisições.
// ------------------------------------------------------------
function esperar(ms) {
  return new Promise(r => setTimeout(r, ms));
}
