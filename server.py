from xmlrpc.server import SimpleXMLRPCServer, SimpleXMLRPCRequestHandler
from http.server import SimpleHTTPRequestHandler, HTTPServer
import threading, os

RPC_PORT = 8000
HTTP_PORT = 8080

# ---------- Lógica do chat ----------
mensagens = []
clientes = set()
lock = threading.Lock()

def enviar_mensagem(usuario, texto):
    with lock:
        mensagens.append(f"{usuario}: {texto}")
    print(f"[{usuario}] {texto}")
    return True

def receber_mensagens(ultimo_indice):
    with lock:
        return mensagens[ultimo_indice:], len(mensagens)

def registrar_cliente(nome):
    with lock:
        clientes.add(nome)
    print(f"> Cliente conectado: {nome}")
    return True

def listar_clientes():
    with lock:
        return list(clientes)

# ---------- Handler com suporte CORS + OPTIONS ----------
class CORSRequestHandler(SimpleXMLRPCRequestHandler):
    rpc_paths = ("/RPC2",)

    # Requisições prévias do navegador
    def do_OPTIONS(self):
        self.send_response(200, "OK")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    # Adiciona CORS em todas as respostas
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

def start_rpc():
    with SimpleXMLRPCServer(("0.0.0.0", RPC_PORT),
                            requestHandler=CORSRequestHandler,
                            allow_none=True,
                            logRequests=False) as server:
        server.register_function(enviar_mensagem, "enviar_mensagem")
        server.register_function(receber_mensagens, "receber_mensagens")
        server.register_function(registrar_cliente, "registrar_cliente")
        server.register_function(listar_clientes, "listar_clientes")
        print(f"Servidor RPC iniciado em http://localhost:{RPC_PORT}/RPC2")
        server.serve_forever()

def start_http():
    os.chdir(os.path.dirname(__file__))
    with HTTPServer(("0.0.0.0", HTTP_PORT), SimpleHTTPRequestHandler) as httpd:
        print(f"Servidor HTTP servindo index.html em http://localhost:{HTTP_PORT}")
        httpd.serve_forever()

# ---------- Threads ----------
threading.Thread(target=start_rpc, daemon=True).start()
start_http()
