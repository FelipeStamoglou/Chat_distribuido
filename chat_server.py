# ------------------------------------------------------------
# Este arquivo implementa o SERVIDOR RPC responsável por gerenciar
# a comunicação entre os clientes do sistema de chat distribuído.
# O servidor segue o modelo de chamada remota de procedimento (RPC),
# permitindo que clientes se registrem, enviem e recebam mensagens
# de maneira centralizada. Assim, o servidor atua como ponto de
# intermediação entre as instâncias do chat, simulando um ambiente
# de sistema distribuído com troca de mensagens.
# ------------------------------------------------------------



from xmlrpc.server import SimpleXMLRPCServer
import threading

# Lista global que armazenará todas as mensagens trocadas entre os clientes.
mensagens = []

# Conjunto para armazenar os nomes dos clientes conectados.
# O uso de um set impede duplicidade de registros.
clientes = set()

# Objeto de bloqueio (Lock) utilizado para evitar condições de corrida
# (race conditions) quando múltiplas threads tentam modificar as variáveis
# compartilhadas simultaneamente.
lock = threading.Lock()


# ------------------------------------------------------------
# Função: enviar_mensagem(usuario, texto)
# ------------------------------------------------------------
# Essa função é chamada remotamente pelos clientes.
# Ela recebe o nome do usuário e o texto da mensagem,
# adiciona a mensagem à lista global e exibe no terminal
# do servidor para fins de monitoramento.
# ------------------------------------------------------------
def enviar_mensagem(usuario, texto):
    # Garante exclusão mútua para acesso concorrente seguro.
    with lock:
        mensagens.append(f"{usuario}: {texto}")
        # Mostra a mensagem no console do servidor.
    print(f"[{usuario}] {texto}")
    # Retorna True indicando sucesso da operação RPC.
    return True


# ------------------------------------------------------------
# Função: receber_mensagens(ultimo_indice)
# ------------------------------------------------------------
# Essa função retorna ao cliente as mensagens novas desde o último índice
# que ele recebeu. Dessa forma, o cliente pode manter sua interface atualizada
# sem precisar baixar todas as mensagens novamente.
# ------------------------------------------------------------
def receber_mensagens(ultimo_indice):
    with lock:
        # Retorna a lista de mensagens a partir do índice informado
        # e o total de mensagens existentes até o momento.
        return mensagens[ultimo_indice:], len(mensagens)


# ------------------------------------------------------------
# Função: registrar_cliente(nome)
# ------------------------------------------------------------
# Registra um novo cliente no servidor RPC.
# O nome é armazenado no conjunto global 'clientes',
# e o servidor exibe no console uma mensagem indicando a conexão.
# ------------------------------------------------------------
def registrar_cliente(nome):
    with lock:
        clientes.add(nome)
    print(f"> Cliente conectado: {nome}")
    return True

# ------------------------------------------------------------
# Função: listar_clientes()
# ------------------------------------------------------------
# Retorna uma lista contendo todos os clientes conectados no momento.
# Essa função pode ser útil para o front-end exibir quem está online.
# ------------------------------------------------------------
def listar_clientes():
    with lock:
        return list(clientes)


# ------------------------------------------------------------
# Inicialização do servidor RPC
# ------------------------------------------------------------
# O servidor é criado na porta 9000 e escuta em todos os endereços
# de rede disponíveis (0.0.0.0), permitindo conexões locais e remotas.
# As funções criadas acima são registradas como métodos RPC acessíveis
# pelos clientes através da biblioteca xmlrpc.
# ------------------------------------------------------------
server = SimpleXMLRPCServer(("0.0.0.0", 9000), allow_none=True, logRequests=False)
server.register_function(enviar_mensagem, "enviar_mensagem")
server.register_function(receber_mensagens, "receber_mensagens")
server.register_function(registrar_cliente, "registrar_cliente")
server.register_function(listar_clientes, "listar_clientes")

print("Servidor RPC interno rodando na porta 9000...")
# Mantém o servidor ativo em loop infinito.
server.serve_forever()
