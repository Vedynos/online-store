# Catalog Service — Microserviço de Catálogo e Stock

## 1. Descrição

Microserviço responsável pela gestão do catálogo de sapatilhas, tamanhos e disponibilidade de stock, bem como pela interface web principal da loja (pesquisa de modelos, página de detalhes com lupa, carrinho de compras, checkout e histórico de encomendas).

Desenvolvido em Python utilizando Flask, com persistência em MongoDB, comunicação entre microserviços através de HTTP e execução em Docker.

## 2. Tecnologias utilizadas

- Python 3.12
- Flask
- PyMongo (MongoDB)
- Requests
- HTML5 / CSS3 / JavaScript (Jinja2)
- Docker / Docker Compose

## 3. Funcionalidades

- Consultar o catálogo de sapatilhas (interface web e API JSON).
- Pesquisar modelos por marca, modelo ou descrição.
- Consultar detalhes de cada sapatilha com lupa de zoom e visualização de stock por tamanho (incluindo tamanhos esgotados).
- Verificar disponibilidade de stock por tamanho e quantidade (consumido pelo serviço de encomendas).
- Atualizar (descontar) stock após confirmação de pagamento.
- Gerir carrinho de compras persistente por utilizador autenticado (adicionar, aumentar/diminuir quantidade e remover artigos).
- Orquestrar o processo de checkout entre os microserviços de Encomendas e Pagamentos.
- Consultar o histórico de encomendas e pagamentos do utilizador autenticado.

## 4. Endpoints

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/health` | Verificar disponibilidade do serviço e ligação ao MongoDB |
| GET | `/` | Página inicial da loja (aceita `?q=` para pesquisa) |
| GET | `/catalogo` | Listar ou pesquisar sapatilhas em JSON (aceita `?q=`) |
| GET | `/produto/{product_id}` | Página de detalhes da sapatilha, tamanhos e stock |
| GET | `/products/{product_id}/stock` | Verificar disponibilidade de stock (`?size=&quantity=`) |
| PATCH | `/products/{product_id}/stock` | Descontar stock de um tamanho após pagamento |
| GET | `/carrinho` | Ver carrinho de compras do utilizador autenticado |
| POST | `/carrinho/adicionar/{product_id}` | Adicionar sapatilha ao carrinho |
| POST | `/carrinho/aumentar/{product_id}/{size}` | Aumentar quantidade em 1 unidade |
| POST | `/carrinho/diminuir/{product_id}/{size}` | Diminuir quantidade em 1 unidade |
| POST | `/carrinho/remover/{product_id}/{size}` | Remover linha do carrinho |
| GET | `/checkout` | Página de resumo e pagamento simulado |
| POST | `/checkout` | Criar encomenda e processar pagamento |
| GET | `/encomendas` | Histórico de encomendas do utilizador autenticado |

## 5. Estrutura do projeto

```text
catalogo/
├── app/
│   └── database.py        # Ligação ao MongoDB e dados iniciais (seed)
├── static/
│   ├── imagens/           # Imagens locais das sapatilhas (.jpeg)
│   └── style.css          # Estilos da interface web
├── templates/
│   ├── index.html         # Página inicial e pesquisa
│   ├── produto.html       # Detalhe do produto, tamanhos e lupa
│   ├── carrinho.html      # Carrinho de compras
│   ├── checkout.html      # Resumo e pagamento simulado
│   ├── confirmacao.html   # Confirmação da compra
│   └── encomendas.html    # Histórico de encomendas
├── Dockerfile
├── main.py                # Aplicação Flask e rotas
└── requirements.txt
```

## 6. Executar com Docker Compose (recomendado)

Na pasta raiz do projeto (`online-store`):

```bash
docker compose up --build
```

A interface web e a API ficam disponíveis em:

- Interface web: `http://localhost:5001`
- API JSON: `http://localhost:5001/catalogo`

## 7. Executar isoladamente com Docker

Construir imagem:

```bash
docker build -t img-catalogo .
```

Executar contentor:

```bash
docker run -d -p 5001:5000 \
  -e MONGO_URI=mongodb://mongo:27017/ \
  -e SECRET_KEY=chave-secreta-loja \
  --name container-catalogo \
  img-catalogo
```

## 8. Configuração e integração

O microserviço utiliza as seguintes variáveis de ambiente (definidas em `compose.yaml` com valores padrão e personalizáveis opcionalmente através de um ficheiro `.env` — ver `.env.example` na raiz):

| Variável | Descrição | Valor padrão |
|---|---|---|
| `MONGO_URI` | URI de ligação ao MongoDB | `mongodb://mongo:27017/` |
| `SECRET_KEY` | Chave partilhada com `api-utilizadores` para validação de sessão | `chave-secreta-loja` |
| `USERS_WEB_URL` | Endereço da página de Login/Registo | `http://localhost:5002` |
| `ORDERS_SERVICE_URL` | Endereço interno do microserviço de encomendas | `http://api-encomendas:5003` |
| `PAYMENTS_SERVICE_URL` | Endereço interno do microserviço de pagamentos | `http://api-pagamentos:5000` |

## 9. Persistência (MongoDB)

Os dados são persistidos na base de dados **`catalog_db`** (acessível via MongoDB Compass em `mongodb://localhost:27018`), dividida em duas coleções:

- **`products`**: catálogo de sapatilhas (com `_id`, `marca`, `modelo`, `preco`, `descricao`, `imagem` e `tamanhos` com stock por número). Se a coleção estiver vazia no arranque, são inseridos produtos iniciais automaticamente.
- **`carrinho`**: carrinho de compras associado ao `_id` de cada utilizador autenticado.

## 10. Nota de Arquitetura (Interface Web / BFF)

Os microserviços de **Encomendas** e **Pagamentos** foram mantidos como APIs REST puras (apenas JSON), sem misturar lógica de negócio com interface gráfica.

Para manter a interface web simples e evitar duplicação de estilos, cabeçalhos e gestão de sessão entre múltiplos serviços, o microserviço de **Catálogo** acumula também o papel de camada web / agregador (padrão *BFF — Backend for Frontend*) para as páginas de checkout, confirmação e histórico de encomendas.

Mesmo nestas páginas, o isolamento entre microserviços e bases de dados é totalmente respeitado: o serviço de Catálogo **nunca acede diretamente** às bases de dados `orders_db` nem `payments_db`, comunicando exclusivamente via pedidos HTTP com `api-encomendas` e `api-pagamentos`. Como evolução futura, a camada de templates HTML/CSS poderá ser extraída para um contentor dedicado (`frontend`) atrás de um API Gateway.
