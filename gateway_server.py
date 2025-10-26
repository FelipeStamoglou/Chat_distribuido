from http.server import SimpleHTTPRequestHandler, HTTPServer
import xmlrpc.client, json, os


RPC_PORT = 9000
rpc = xmlrpc.client.ServerProxy(f"http://localhost:{RPC_PORT}")

class GatewayHandler(SimpleHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length))
        op = data.get("op")
        resp = {}

        try:
            if op == "registrar":
                rpc.registrar_cliente(data["nome"])
                resp = {"ok": True}

            elif op == "enviar":
                rpc.enviar_mensagem(data["nome"], data["texto"])
                resp = {"ok": True}

            elif op == "receber":
                msgs, total = rpc.receber_mensagens(data.get("ultimo", 0))
                resp = {"mensagens": msgs, "total": total}
                            
            else:
                    resp = {"erro": "operação inválida"}
        
        except Exception as e:
            resp = {"erro": str(e)}

        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(resp).encode())

    def do_GET(self):
        caminho = self.path.lstrip("/")
        if self.path in ["/", "/index.html"]:
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            with open("index.html", "rb") as f:
                self.wfile.write(f.read())
        elif os.path.exists(caminho):  # serve arquivos estáticos (CSS, JS)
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
        else:
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"erro": "Arquivo nao encontrado"}')


if __name__ == "__main__":
    os.chdir(os.path.dirname(__file__))
    print("Gateway HTTP ativo em http://localhost:8080 (serve index.html)")
    HTTPServer(("0.0.0.0", 8080), GatewayHandler).serve_forever()
