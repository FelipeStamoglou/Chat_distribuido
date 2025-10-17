import xmlrpc.client
import threading
import time

servidor = xmlrpc.client.ServerProxy("http://localhost:8000")

nome = input("Seu nome: ")
servidor.registrar_cliente(nome)
print("Conectado ao chat RPC!\n")

ultimo = 0

def ouvir():
    global ultimo
    while True:
        mensagens, ultimo = servidor.receber_mensagens(ultimo)
        for msg in mensagens:
            print(msg)
        time.sleep(1)

threading.Thread(target=ouvir, daemon=True).start()

while True:
    msg = input()
    if msg.strip():
        servidor.enviar_mensagem(nome, msg)
