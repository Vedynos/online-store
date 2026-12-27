# Users Service — Microserviço de Utilizadores

## 1. Descrição

Microserviço responsável pelo registo, autenticação (login/logout) e consulta de contas de clientes da loja online de sapatilhas, funcionando como um pequeno *Identity Provider* independente com a sua própria interface web de autenticação.

Desenvolvido em Python utilizando Flask, com palavras-passe encriptadas (`werkzeug.security`), persistência em MongoDB e execução em Docker.

## 2. Tecnologias utilizadas

- Python 3.12
- Flask
- PyMongo (MongoDB)
- Werkzeug Security (hash de palavras-passe)
- HTML5 / CSS3 (Jinja2)
- Docker / Docker Compose

## 3. Funcionalidades

- Registo de novos clientes com validação de confirmação de palavra-passe e unicidade de email.
- Armazenamento seguro de palavras-passe com hash (nunca em texto simples).
- Autenticação de clientes (login) com feedback imediato na mesma página em caso de utilizador inexistente ou credenciais incorretas.
- Manutenção de conta do cliente autenticado (editar nome, email e palavra-passe, ou eliminar conta).
- Gestão de sessão partilhada com a loja (cookie assinado com `SECRET_KEY`) e redirecionamento automático após login/logout.
- Consulta de utilizadores registados em formato JSON sem exposição das palavras-passe.

## 4. Endpoints

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/health` | Verificar disponibilidade do serviço e ligação ao MongoDB |
| GET | `/` | Página web de Login e Registo |
| POST | `/login` | Autenticar utilizador e iniciar sessão |
| POST | `/registo` | Criar nova conta de cliente |
| GET | `/perfil` | Página de gestão/edição de conta do utilizador autenticado |
| POST | `/perfil` | Atualizar nome, email e/ou palavra-passe |
| POST | `/perfil/apagar` | Eliminar a conta do utilizador autenticado |
| GET | `/logout` | Terminar sessão e regressar à loja |
| GET | `/utilizadores` | Listar utilizadores em JSON (sem palavras-passe) |
| GET | `/utilizadores/{user_id}` | Consultar utilizador por ID em JSON (sem palavra-passe) |

## 5. Estrutura do projeto

```text
utilizadores/
├── app/
│   ├── __init__.py        # Marcador de pacote Python
│   └── database.py        # Ligação ao MongoDB, índice único e seed inicial
├── static/
│   └── style.css          # Estilos da área de utilizador
├── templates/
│   ├── index.html         # Página de Login e Registo
│   └── perfil.html        # Página de manutenção de conta
├── Dockerfile
├── main.py                # Aplicação Flask e rotas de autenticação
└── requirements.txt
```

## 6. Executar com Docker Compose (recomendado)

Na pasta raiz do projeto (`online-store`):

```bash
docker compose up --build
```

A página de autenticação e a API ficam disponíveis em:

- Interface web: `http://localhost:5002`
- API JSON: `http://localhost:5002/utilizadores`

## 7. Executar isoladamente com Docker

Construir imagem:

```bash
docker build -t img-utilizadores .
```

Executar contentor:

```bash
docker run -d -p 5002:5000 \
  -e MONGO_URI=mongodb://mongo:27017/ \
  -e SECRET_KEY=chave-secreta-loja \
  -e CATALOG_WEB_URL=http://localhost:5001 \
  --name container-utilizadores \
  img-utilizadores
```

## 8. Configuração e integração

O microserviço utiliza as seguintes variáveis de ambiente (definidas em `compose.yaml` com valores padrão e personalizáveis opcionalmente através de um ficheiro `.env` — ver `.env.example` na raiz):

| Variável | Descrição | Valor no Docker Compose |
|---|---|---|
| `MONGO_URI` | URI de ligação ao MongoDB | `mongodb://mongo:27017/` |
| `SECRET_KEY` | Chave partilhada com `api-catalogo` para assinatura da sessão | `chave-secreta-loja` |
| `CATALOG_WEB_URL` | Endereço da loja para redirecionamento após login/logout | `http://localhost:5001` |

### Integração com a loja (`api-catalogo`)

- Quando um cliente não autenticado tenta aceder ao carrinho, checkout, encomendas ou clica em **Login / Registo**, a loja redireciona-o para `http://localhost:5002`.
- Após autenticação bem-sucedida, o serviço guarda `user_id` e `user_nome` no cookie de sessão assinado (partilhado em `localhost` graças à mesma `SECRET_KEY`) e redireciona de volta para a loja (`CATALOG_WEB_URL`).
- As palavras-passe permanecem 100% confinadas a este microserviço, nunca passando pelo serviço de catálogo.

## 9. Persistência (MongoDB)

Os clientes são persistidos em **MongoDB**, na base de dados **`users_db`**, coleção **`users`** (acessível via MongoDB Compass em `mongodb://localhost:27018`).

A coleção possui um índice único no campo `email` e gera automaticamente dois utilizadores iniciais caso esteja vazia no arranque (`bruno@email.com` / `123` e `paulo@email.com` / `456`), com as respetivas palavras-passe encriptadas. Os dados mantêm-se preservados entre reinícios no volume Docker `mongo_data`.
