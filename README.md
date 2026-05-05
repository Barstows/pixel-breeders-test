# Pixel Breeders — Gerenciador de Arquivos

Aplicação web full-stack para upload, gerenciamento e compartilhamento de arquivos com autenticação JWT.

---

## Stack

| Camada | Tecnologias |
|--------|-------------|
| **Frontend** | React · TypeScript · Vite · Axios · React Router DOM |
| **Backend** | Python · FastAPI · SQLAlchemy · SQLite · JWT |
| **Execução** | Docker Compose · Script PowerShell para Windows |

---

## Funcionalidades

### Autenticação
- Cadastro e login com email e senha
- Tokens JWT com persistência via `localStorage`
- Rotas protegidas no frontend e no backend
- Logout

### Arquivos
- Upload com validação de tipo e tamanho
- Listagem exclusiva por usuário autenticado
- Download via streaming (`StreamingResponse`)
- Preview de imagens no dashboard
- Exclusão física do arquivo e da metadata
- Links de compartilhamento temporários (com expiração)

### Validações de upload

| Critério | Regra |
|----------|-------|
| Tamanho máximo | 5 MB |
| Tipos permitidos | `.txt`, `.png`, `.jpg`, `.jpeg`, `.pdf` |

Validação aplicada tanto no frontend (atributo `accept`) quanto no backend (tipo MIME + tamanho).

### Metadata persistida

Cada arquivo armazena no banco:

- ID
- Usuário dono
- Nome original
- Nome interno no storage
- Tipo MIME
- Tamanho
- Data de criação

---

## Estrutura do projeto

```text
pixel-breeders-test/
├── backend/
│   ├── app/
│   │   ├── models/         # Modelos SQLAlchemy
│   │   ├── routes/         # Rotas da API REST
│   │   ├── schemas/        # Schemas Pydantic
│   │   ├── utils/          # Funções auxiliares
│   │   ├── database.py     # Configuração do SQLite
│   │   ├── dependencies.py # Autenticação reutilizável
│   │   └── main.py         # Inicialização do FastAPI
│   ├── uploads/            # Storage local dos arquivos enviados
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── pages/          # Telas principais
│   │   ├── services/       # Configuração do Axios
│   │   ├── App.tsx         # Roteamento
│   │   ├── index.css       # Estilos globais
│   │   └── main.tsx        # Entry point
│   ├── Dockerfile
│   ├── package-lock.json
│   └── package.json
│
├── docker-compose.yml
├── start.ps1
└── README.md
```

---

## Pré-requisitos

Para rodar localmente sem Docker:

- Python 3.12 ou superior
- Node.js
- npm

Para rodar com Docker:

- Docker
- Docker Compose

Em Windows, recomenda-se Docker Desktop com WSL2 e virtualização habilitada.

---

## Como rodar

Ao iniciar o backend, o banco SQLite e as tabelas são criados automaticamente. A pasta `backend/uploads/` é usada para armazenamento local dos arquivos.

### Opção 1 — Docker Compose

```bash
docker compose up --build
```

Serviços esperados:

- Frontend: `http://localhost:5173`
- Backend: `http://127.0.0.1:8000`
- Swagger: `http://127.0.0.1:8000/docs`

> Em Windows, o Docker Desktop precisa estar configurado com WSL2 e virtualização habilitada. Durante o desenvolvimento, a execução local foi validada com o script `start.ps1`.

### Opção 2 — Manual

**Backend:**

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend** em outro terminal:

```bash
cd frontend
npm install
npm run dev
```

### Opção 3 — Script automático para Windows

Na raiz do projeto:

```powershell
.\start.ps1
```

Esse script inicia:

- Backend em `http://127.0.0.1:8000`
- Frontend em `http://localhost:5173`

Caso o PowerShell bloqueie a execução:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## Endpoints da API

### Autenticação

```http
POST /auth/register
POST /auth/login
```

### Arquivos

```http
POST   /files/upload
GET    /files/
GET    /files/{file_id}/download
DELETE /files/{file_id}
```

### Bônus

```http
GET  /files/{file_id}/preview
POST /files/{file_id}/share
GET  /files/shared/{token}
```

---

## Segurança

- Senhas armazenadas com hash bcrypt
- As rotas privadas de arquivo exigem token JWT válido
- A rota pública de compartilhamento exige um token único e válido no link
- Listagem e operações retornam apenas dados do usuário autenticado
- Arquivos salvos com nomes internos únicos (sem expor o nome original no storage)
- Tipo MIME e tamanho validados no backend, independente do frontend

---

## Decisões técnicas

**FastAPI** — criação rápida de APIs REST, integração nativa com Pydantic e documentação automática via Swagger.

**SQLite** — elimina a necessidade de instalar e configurar um banco externo para rodar localmente.

**JWT** — autenticação stateless entre frontend e backend.

**Filesystem local** — simples, direto e dentro do escopo permitido pelo enunciado.

**React + TypeScript** — tipagem estática durante o desenvolvimento e organização clara do frontend.

**Links compartilháveis** — tokens únicos salvos no banco com data de expiração; o download via link não exige autenticação, mas só funciona enquanto o token for válido.

---

## Funcionalidades não implementadas

As funcionalidades abaixo foram deixadas de fora por priorização de escopo:

- Versionamento de arquivos
- Cache
- Integração com MinIO ou S3

---

## Fluxo de uso

1. Criar uma conta
2. Fazer login
3. Enviar arquivo
4. Visualizar arquivos no dashboard
5. Baixar, compartilhar ou deletar arquivos
6. Fazer logout

---

## Testes manuais

| Fluxo | Status |
|-------|--------|
| Cadastro e login | ✓ |
| Persistência de sessão | ✓ |
| Logout | ✓ |
| Upload válido | ✓ |
| Upload com tipo inválido | ✓ |
| Upload acima de 5 MB | ✓ |
| Listagem por usuário autenticado | ✓ |
| Bloqueio de acesso a arquivos de outro usuário | ✓ |
| Download | ✓ |
| Exclusão | ✓ |
| Preview de imagens | ✓ |
| Geração de link compartilhável | ✓ |
| Download por link sem login | ✓ |
| Expiração do link | ✓ |