# Orders Service — Microserviço de Encomendas

## 1. Descrição

Microserviço responsável pela gestão de encomendas numa loja online de sapatilhas.

Desenvolvido em Python utilizando Flask, com comunicação entre microserviços através de HTTP e execução em Docker.

## 2. Tecnologias utilizadas

- Python 3.12
- Flask
- PyMongo (MongoDB)
- Requests
- Gunicorn
- Docker
- Unittest

## 3. Funcionalidades

- Criar encomendas.
- Consultar todas as encomendas.
- Consultar encomendas por identificador.
- Consultar encomendas por utilizador.
- Cancelar encomendas.
- Atualizar o estado das encomendas após o processamento do pagamento.
- Verificar disponibilidade de stock através do serviço de catálogo.

## 4. Endpoints

| Método | Endpoint | Descrição |
|---|---|---|
| GET | / | Informação do serviço |
| GET | /health | Verificar disponibilidade |
| POST | /orders | Criar encomenda |
| GET | /orders | Listar encomendas |
| GET | /orders/{id} | Consultar encomenda |
| GET | /orders/user/{user_id} | Consultar por utilizador |
| PATCH | /orders/{id}/cancel | Cancelar encomenda |
| POST | /orders/{id}/payment-result | Atualizar resultado do pagamento |

## 5. Estados das encomendas

- `pending` — encomenda criada, a aguardar confirmação do pagamento.
- `confirmed` — pagamento aprovado e stock descontado no catálogo.
- `cancelled` — encomenda pendente cancelada.

*(Se o pagamento for rejeitado, a encomenda pendente é removida automaticamente da base de dados.)*

## 6. Executar localmente

Instalar dependências:

```bash
python3 -m pip install -r requirements.txt
```

Iniciar aplicação:

```bash
python3 -m app.main
```

A API ficará disponível em:

http://localhost:5003

## 7. Executar com Docker

Construir imagem:

```bash
docker build -t img-encomendas:v2 .
```

Executar contentor:

```bash
docker run -d -p 5003:5003 \
--name container-encomendas \
img-encomendas:v2
```

Verificar contentores:

```bash
docker ps
```

## 8. Executar testes

```bash
python3 -m unittest discover -s tests -v
```

## 9. Configuração e integração

O microserviço utiliza as seguintes variáveis de ambiente (definidas em `compose.yaml` com valores padrão e personalizáveis opcionalmente através de um ficheiro `.env` — ver `.env.example` na raiz):

| Variável              | Descrição | Valor no Docker Compose           |
| `CATALOG_SERVICE_URL` | Endereço interno do microserviço de catálogo  | `http://api-catalogo:5000` |
| `MONGO_URI`           | URI de ligação ao MongoDB                     | `mongodb://mongo:27017/` |

### Integração com outros microserviços

- **Catálogo (`api-catalogo`)**:
  - Antes de criar uma encomenda (`POST /orders`), verifica o stock de todos os artigos em `items` através de `GET /products/{product_id}/stock?size=...&quantity=...`.
  - Após pagamento aprovado, desconta o stock de todos os artigos da encomenda através de `PATCH /products/{product_id}/stock`.
- **Pagamentos (`api-pagamentos`)**:
  - O serviço de pagamentos consulta a encomenda em `GET /orders/{id}` e comunica o resultado em `POST /orders/{id}/payment-result`.
  - Se `payment_status` for `"approved"`, o estado passa para `confirmed` e o stock é atualizado no catálogo.
  - Se `payment_status` for `"rejected"`, a encomenda pendente é removida da base de dados (ação de compensação / padrão Saga).

## 10. Persistência

As encomendas são persistidas em **MongoDB**, na base de dados **`orders_db`**, coleção **`orders`** (acessível via MongoDB Compass em `mongodb://localhost:27018`).

Cada documento é identificado por um código curto no formato `ENC-XXXXXX` e guarda `user_id`, a lista de artigos (`items` com `product_id`, `size` e `quantity`), `status` e `created_at`. Os dados mantêm-se preservados entre reinícios no volume Docker `mongo_data`.