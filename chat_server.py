from xmlrpc.server import SimpleXMLRPCServer
import threading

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

server = SimpleXMLRPCServer(("0.0.0.0", 9000), allow_none=True, logRequests=False)
server.register_function(enviar_mensagem, "enviar_mensagem")
server.register_function(receber_mensagens, "receber_mensagens")
server.register_function(registrar_cliente, "registrar_cliente")
server.register_function(listar_clientes, "listar_clientes")

print("Servidor RPC interno rodando na porta 9000...")
server.serve_forever()
