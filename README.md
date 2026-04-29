# BankAgent (MDBank)

Plataforma de atendimento bancário baseada em múltiplos agentes, com foco em:

- abertura de conta
- solicitação de cartão de crédito
- roteamento inteligente de intenção
- uso de tools MCP para consultar e persistir dados

O projeto combina:

- `FastAPI` no supervisor
- `LangGraph` e `LangChain` para orquestração
- protocolo `A2A` para comunicação entre supervisor e agentes
- `FastMCP` para tools, prompts e recursos
- `Streamlit` para frontend de teste
- `Groq` como provedor de LLM

## Funcionalidades

- Chat web simples para conversar com o sistema bancário.
- Supervisor que classifica a intenção do usuário e decide qual agente chamar.
- Agente especializado em abertura de conta.
- Agente especializado em cartões de crédito.
- Serviço MCP com tools para:
  - consultar conta
  - consultar cartão
  - criar ou buscar conta
  - solicitar cartão
  - gerar prompt de abertura
- Persistência local em arquivo JSON.
- Respostas de erro mais claras no frontend e no supervisor.

## Fluxo da aplicação

1. O usuário envia uma mensagem pelo frontend.
2. O frontend chama `POST /chat` no supervisor.
3. O supervisor usa LLM para classificar a intenção.
4. O supervisor chama um ou mais agentes via A2A.
5. O agente usa tools MCP no serviço `recursos`.
6. O resultado volta para o supervisor.
7. O supervisor consolida a resposta e devolve ao frontend.

## Arquitetura

### Componentes

- `supervisor/`
  Serviço principal de orquestração.
  Expõe:
  - `POST /chat`
  - `POST /` para streaming AG-UI

- `agents/abrir_conta/`
  Agente A2A responsável por fluxo de abertura de conta.

- `agents/cartao_credito/`
  Agente A2A responsável por fluxo de cartões.

- `recursos/`
  Serviço MCP com resources, prompts e tools.
  Persiste dados em `recursos/db.json`.

- `forntend/`
  Frontend Streamlit.
  Observação: o diretório está escrito `forntend` no repositório atual.

- `shared/`
  Configuração compartilhada entre supervisor e agentes.

- `backendAsAgent/`
  Código experimental de registry/discovery.
  Não participa do `docker-compose` atual.

### Estrutura interna do supervisor

A arquitetura do supervisor foi separada em módulos:

- `supervisor/src/config.py`
  Configuração do supervisor.

- `supervisor/src/a2a_gateway.py`
  Cliente A2A e cache de conexões com agentes.

- `supervisor/src/agents.py`
  Roteador baseado em LLM.

- `supervisor/src/workflow.py`
  Grafo do LangGraph, nós e execução.

- `supervisor/src/services.py`
  Fachada fina para consumo pelo app FastAPI.

### Configuração compartilhada

O módulo `shared/bankagent_runtime.py` centraliza:

- modelo Groq
- timeout HTTP
- URL do MCP
- URL do agente de abertura de conta
- URL do agente de cartão

## LLM

O projeto está configurado para usar Groq com o modelo:

- `qwen/qwen3-32b`

Esse modelo é usado no supervisor e nos dois agentes.

## Tools MCP disponíveis

No serviço `recursos`, as tools expostas são:

- `consultar_conta(cpf)`
- `consultar_cartao(cpf)`
- `criar_ou_buscar_conta(nome, cpf)`
- `solicitar_cartao(cpf, tipo)`
- `gerar_prompt_abertura(nome, cpf)`

### Resources MCP

- `conta://{cpf}`
- `cartao://{cpf}`

### Prompts MCP

- `abrir_conta_prompt(nome, cpf)`
- `solicitar_cartao_prompt(cpf, tipo)`

## Portas e URLs

Quando executado com Docker Compose:

- Frontend: [http://localhost:9090](http://localhost:9090)
- Supervisor: [http://localhost:8080](http://localhost:8080)
- Agente abrir conta: [http://localhost:8081](http://localhost:8081)
- Agente cartão de crédito: [http://localhost:8082](http://localhost:8082)
- Recursos MCP: [http://localhost:8084](http://localhost:8084)

## Requisitos

- Docker
- Docker Compose
- chave de API da Groq

## Configuração de ambiente

O projeto usa um `.env` para cada serviço que consome LLM.

Preencha a mesma chave Groq em:

- `supervisor/.env`
- `agents/abrir_conta/.env`
- `agents/cartao_credito/.env`

Formato:

```env
GROQ_API_KEY=sua-chave-aqui
```

### Variáveis opcionais suportadas

Além do `GROQ_API_KEY`, a configuração compartilhada aceita:

```env
BANKAGENT_GROQ_MODEL=qwen/qwen3-32b
BANKAGENT_HTTP_TIMEOUT_SECONDS=30
BANKAGENT_MCP_URL=http://recursos:8000/mcp_gateway
BANKAGENT_AGENT_ABRIR_CONTA_URL=http://abrir_conta_agent:8000
BANKAGENT_AGENT_CARTAO_CREDITO_URL=http://cartao_credito_agent:8000
```

Na maioria dos casos, você não precisa alterar essas variáveis.

## Como rodar o projeto

### 1. Configure as chaves

Edite:

- `supervisor/.env`
- `agents/abrir_conta/.env`
- `agents/cartao_credito/.env`

e preencha `GROQ_API_KEY`.

### 2. Suba os containers

```bash
docker compose up --build -d
```

### 3. Acompanhe os logs

```bash
docker compose logs -f
```

Ou apenas dos serviços principais:

```bash
docker compose logs -f supervisor abrir_conta_agent cartao_credito_agent recursos frontend
```

### 4. Abra o frontend

Acesse:

- [http://localhost:9090](http://localhost:9090)

### 5. Teste conversas

Exemplos:

- `quero abrir uma conta`
- `quero solicitar um cartão`
- `quais cartões vocês têm?`
- `quero um cartão platinum`
- `tenho conta com cpf 12345678900?`

## Como testar sem o frontend

### Teste do supervisor

```bash
curl -X POST http://localhost:8080/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "quero abrir uma conta",
    "session_id": "123",
    "client_id": "123"
  }'
```

### Ver agent card do agente de abertura

```bash
curl http://localhost:8081/.well-known/agent.json
```

### Ver agent card do agente de cartão

```bash
curl http://localhost:8082/.well-known/agent.json
```

### Ver tools do serviço MCP

```bash
curl http://localhost:8084/tools
```

## Persistência de dados

Os dados simulados do banco ficam em:

- `recursos/db.json`

O serviço `recursos` grava:

- contas
- cartões

Se o arquivo não existir, ele é criado automaticamente em memória e persistido quando houver gravação.

## Endpoints principais

### Supervisor

- `POST /chat`
  Fluxo principal usado pelo frontend.

- `POST /`
  Endpoint de streaming AG-UI.

### Recursos MCP

- `/mcp_gateway`
  Endpoint MCP HTTP.

- `/tools`
  Lista das tools expostas.

## Estrutura do repositório

```text
BankAgent/
├── agents/
│   ├── abrir_conta/
│   └── cartao_credito/
├── backendAsAgent/
├── forntend/
├── recursos/
├── shared/
├── supervisor/
├── docker-compose.yml
└── README.md
```

## Estado atual e observações

- O projeto sobe corretamente com Docker Compose.
- Supervisor e agentes usam a mesma configuração central de runtime.
- O agente de abertura de conta agora reaproveita a instância do agente em memória, evitando reconstrução desnecessária a cada chamada.
- O frontend mostra mensagens de erro mais úteis do que a versão original.
- O diretório `forntend` mantém esse nome por compatibilidade com o estado atual do projeto.

## Troubleshooting

### O frontend abre, mas a conversa falha

Verifique:

- se o `GROQ_API_KEY` foi preenchido nos 3 `.env`
- se os containers estão de pé com `docker compose ps`
- se o supervisor responde em `http://localhost:8080/chat`

### Erro 500 no supervisor

Causas comuns:

- chave Groq ausente ou inválida
- limite/crédito da conta Groq
- erro retornado por um agente A2A

Veja os logs:

```bash
docker compose logs -f supervisor
```

### Agente não responde

Veja os logs:

```bash
docker compose logs -f abrir_conta_agent
docker compose logs -f cartao_credito_agent
```

### MCP não responde

Veja:

```bash
docker compose logs -f recursos
curl http://localhost:8084/tools
```

### Quais serviços estão rodando?

```bash
docker compose ps
```

### Derrubar o ambiente

```bash
docker compose down
```

## Próximos passos recomendados

- adicionar healthchecks reais no `docker-compose`
- criar modo mock para testes sem LLM externa
- adicionar testes de integração ponta a ponta
- renomear `forntend` para `frontend` com migração segura
