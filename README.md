# Projeto: Chat Distribuído com RPC

## 1. Descrição Geral

Este projeto tem como objetivo implementar um **sistema de chat distribuído** utilizando o modelo de **RPC (Remote Procedure Call)**.  

A proposta é demonstrar, de forma prática, o funcionamento da comunicação entre processos distribuídos, permitindo que múltiplos clientes troquem mensagens entre si por meio de um servidor central.

O sistema é composto por três camadas principais: 
- O **servidor RPC**, responsável pela lógica do chat e armazenamento das mensagens; 
- O **gateway HTTP**, que atua como intermediário entre o navegador e o servidor; 
- O **cliente web**, que fornece uma interface gráfica simples e funcional para o usuário.

---

## 2. Funcionamento do Sistema

O funcionamento do sistema segue as etapas descritas abaixo:

1. O **servidor RPC** é iniciado na porta 9000 e fica responsável por armazenar e distribuir as mensagens entre os clientes conectados.
2. O **servidor gateway** é iniciado na porta 8080, servindo os arquivos do cliente web (HTML, CSS e JavaScript) e encaminhando as requisições HTTP para o servidor RPC.
3. O **cliente web**, acessado pelo navegador, permite que o usuário entre com seu nome e envie mensagens.
4. Ao clicar em “Entrar”, o nome do usuário é enviado ao gateway, que registra o cliente no servidor RPC.
5. Cada mensagem digitada é enviada pelo gateway ao servidor RPC através de chamadas remotas.
6. O navegador realiza periodicamente chamadas para atualizar as mensagens recebidas, exibindo-as no chat com base na comunicação RPC.
7. O sistema diferencia visualmente as mensagens enviadas pelo próprio usuário e as recebidas de outros clientes.

Esse fluxo evidencia o papel de cada camada no processo de comunicação distribuída e demonstra o uso de chamadas remotas entre processos independentes.

---

## 3. Tecnologias Utilizadas

- **Linguagem:** Python
- **Bibliotecas:**  
  - `xmlrpc.server` – criação do servidor RPC  
  - `xmlrpc.client` – chamadas remotas entre processos  
  - `http.server` – implementação do gateway HTTP  
  - `json` – tratamento e troca de dados entre cliente e servidor  
- **Frontend:** HTML5, CSS3 e JavaScript puro  

---

## 4. Execução do Projeto

### Passo 1 — Iniciar o Servidor RPC

No terminal, execute o comando:

```bash
python chat_server.py
```

A saída esperada é:
```bash
Servidor RPC interno rodando na porta 9000...
```
### Passo 2 — Iniciar o Servidor Gateway

Em outro terminal, execute:

```bash
python gateway_server.py
```

A saída esperada é:
```bash
Gateway HTTP ativo em http://localhost:8080 (serve index.html)
```

### Passo 3 — Acessar o Chat

Abra o navegador e acesse:

```bash
http://localhost:8080
```
> Digite seu nome, clique em “Entrar” e envie mensagens.

> Para simular a comunicação entre dois usuários, abra uma nova aba do navegador e entre com um nome diferente.

---

## 5. Demonstração Funcional

Durante os testes realizados, o sistema apresentou os seguintes comportamentos:

- As mensagens enviadas por um usuário são exibidas corretamente nas abas dos demais clientes conectados.

- Cada mensagem é armazenada e distribuída pelo servidor RPC, evitando duplicações e garantindo estabilidade na comunicação.

- O servidor exibe no terminal as mensagens enviadas, juntamente com o nome do usuário que as enviou.

- A interface web apresenta um design simples e limpo, com cores distintas para as mensagens enviadas e recebidas.

> Esses resultados comprovam a integração entre as camadas de aplicação e a efetividade do modelo RPC na comunicação entre processos distribuídos.

---

## 6. Conclusão

O projeto cumpre o objetivo proposto de demonstrar, na prática, a aplicação de chamadas remotas de procedimento (RPC) em um ambiente distribuído.
A arquitetura desenvolvida permite compreender o papel de cada componente na troca de mensagens e evidencia como o RPC possibilita a comunicação transparente entre cliente e servidor.

A solução apresentada se mostra funcional, estável e adequada para fins acadêmicos, atendendo aos requisitos da atividade e ilustrando de forma clara os conceitos de sistemas distribuídos.