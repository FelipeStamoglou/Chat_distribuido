# ------------------------------------------------------------
# Este arquivo implementa o GATEWAY HTTP que conecta a interface
# web (cliente em HTML/JS) ao servidor RPC interno (chat_server.py).
#
# O objetivo do gateway é atuar como uma camada intermediária
# entre o front-end e o servidor de mensagens distribuído, convertendo
# requisições HTTP em chamadas RPC (Remote Procedure Call).
#
# Dessa forma, o navegador não acessa o servidor RPC diretamente,
# garantindo maior isolamento e controle das operações.
# ------------------------------------------------------------

from http.server import SimpleHTTPRequestHandler, HTTPServer
import xmlrpc.client, json, os


# ------------------------------------------------------------
# Configuração da conexão RPC
# ------------------------------------------------------------
# O gateway estabelece uma conexão com o servidor RPC rodando
# localmente na porta 9000, permitindo que o HTTP Server realize
# chamadas remotas às funções definidas em chat_server.py.
# ------------------------------------------------------------
RPC_PORT = 9000
rpc = xmlrpc.client.ServerProxy(f"http://localhost:{RPC_PORT}")


# ------------------------------------------------------------
# Classe principal do Gateway HTTP
# ------------------------------------------------------------
# Herda de SimpleHTTPRequestHandler e define o comportamento
# para os métodos HTTP utilizados pelo cliente web (GET, POST, OPTIONS).
# ------------------------------------------------------------
class GatewayHandler(SimpleHTTPRequestHandler):

    # --------------------------------------------------------
    # Método: do_OPTIONS()
    # --------------------------------------------------------
    # Trata requisições do tipo OPTIONS (necessárias para CORS).
    # Permite que navegadores de diferentes origens acessem o servidor,
    # configurando os cabeçalhos adequadamente.
    # --------------------------------------------------------
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()



    # --------------------------------------------------------
    # Método: do_POST()
    # --------------------------------------------------------
    # Responsável por tratar as requisições HTTP do tipo POST
    # vindas da interface web (via JavaScript).
    #
    # As operações recebidas podem ser:
    #   - "registrar": registrar novo cliente no chat.
    #   - "enviar": enviar mensagem ao servidor RPC.
    #   - "receber": buscar mensagens novas.
    #
    # Cada operação é redirecionada para a função correspondente
    # do servidor RPC (chat_server.py).
    # --------------------------------------------------------
    def do_POST(self):
        
        # Lê o corpo da requisição e converte de JSON para dicionário.
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length))
        # Tipo de operação solicitada.
        op = data.get("op")
        resp = {}

        try:

            # --- Registro de cliente ---
            if op == "registrar":
                rpc.registrar_cliente(data["nome"])
                resp = {"ok": True}

            # --- Envio de mensagem ---
            elif op == "enviar":
                rpc.enviar_mensagem(data["nome"], data["texto"])
                resp = {"ok": True}

            # --- Recebimento de mensagens ---
            elif op == "receber":
                msgs, total = rpc.receber_mensagens(data.get("ultimo", 0))
                resp = {"mensagens": msgs, "total": total}

            # --- Operação inválida ---            
            else:
                    resp = {"erro": "operação inválida"}
        
        # Caso ocorra erro no processamento RPC, o erro é capturado
        # e retornado ao cliente em formato JSON.
        except Exception as e:
            resp = {"erro": str(e)}

        # --- Configuração da resposta HTTP ---
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        # Envia resposta ao navegador.
        self.wfile.write(json.dumps(resp).encode())


    # --------------------------------------------------------
    # Método: do_GET()
    # --------------------------------------------------------
    # Responsável por servir os arquivos estáticos do projeto
    # (index.html, style.css, script.js) e gerenciar o acesso via navegador.
    # --------------------------------------------------------
    def do_GET(self):
        caminho = self.path.lstrip("/")

        # Página inicial (index.html)
        if self.path in ["/", "/index.html"]:
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            with open("index.html", "rb") as f:
                self.wfile.write(f.read())

        # Servir arquivos estáticos (CSS, JS)
        elif os.path.exists(caminho):  
            if caminho.endswith(".css"):
                tipo = "text/css"
            elif caminho.endswith(".js"):
                tipo = "application/javascript"
            else:
                tipo = "application/octet-stream"

            self.send_response(200)
            self.send_header("Content-Type", tipo)
            self.end_headers()
            with open(caminho, "rb") as f:
                self.wfile.write(f.read())

        # Caso o arquivo não exista, retorna erro 404
        else:
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"erro": "Arquivo nao encontrado"}')


# ------------------------------------------------------------
# Execução principal do Gateway
# ------------------------------------------------------------
# O gateway HTTP é iniciado na porta 8080, servindo a página web
# e encaminhando as requisições RPC ao servidor interno.
# ------------------------------------------------------------
if __name__ == "__main__":
    # Garante execução na pasta correta.
    os.chdir(os.path.dirname(__file__))
    print("Gateway HTTP ativo em http://localhost:8080 (serve index.html)")
    HTTPServer(("0.0.0.0", 8080), GatewayHandler).serve_forever()
