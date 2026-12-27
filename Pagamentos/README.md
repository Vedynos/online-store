# Payments Service — Microserviço de Pagamentos

## 1. Descrição

Microserviço responsável pelo processamento simulado de pagamentos das encomendas da loja online de sapatilhas e pela comunicação do resultado ao microserviço de encomendas. Não utiliza ligações a serviços bancários reais.

Desenvolvido em Python utilizando Flask (arquitetura MVC), com persistência em MongoDB, comunicação entre microserviços através de HTTP e execução em Docker.

## 2. Tecnologias utilizadas

- Python 3.12
- Flask
- PyMongo (MongoDB)
- Requests
- Docker / Docker Compose

## 3. Funcionalidades

- Validar existência e estado `pending` da encomenda junto do serviço de encomendas.
- Processar pagamento simulado com base no número do cartão:
  - Cartões terminados em `0000` → **recusado (`rejected`)**.
  - Qualquer outro cartão → **aprovado (`approved`)**.
- Registar pagamentos aprovados no MongoDB com identificador curto (`PAG-XXXXXX`) e apenas últimos 4 dígitos do cartão.
- Garantir unicidade de pagamento por encomenda (índice único em `order_id`).
- Comunicar o resultado do pagamento ao serviço de encomendas (`POST /orders/{id}/payment-result`).
- Consultar pagamentos por identificador do pagamento ou por identificador da encomenda.

## 4. Endpoints

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/health` | Verificar disponibilidade do serviço |
| POST | `/pagamentos` | Processar pagamento simulado (`order_id`, `amount`, `card_number`) |
| GET | `/pagamentos/{payment_id}` | Consultar pagamento pelo ID (`PAG-XXXXXX`) |
| GET | `/pagamentos/encomenda/{order_id}` | Consultar pagamento associado a uma encomenda (`ENC-XXXXXX`) |

## 5. Estrutura do projeto

```text
Pagamentos/
├── app/
│   ├── controllers/
│   │   └── payment_controller.py  # Rotas e simulação de pagamento
│   ├── models/
│   │   └── payment_model.py       # Modelo Payment e operações MongoDB
│   ├── services/
│   │   └── orders_client.py       # Cliente HTTP para o serviço de Encomendas
│   ├── views/
│   │   └── payment_view.py        # Formatação das respostas JSON
│   ├── __init__.py                # Factory create_app() e criação de índices
│   └── database.py                # Ligação ao MongoDB (payments_db)
├── Dockerfile
├── main.py                        # Ponto de entrada da aplicação
└── requirements.txt
```

## 6. Executar com Docker Compose (recomendado)

Na pasta raiz do projeto (`online-store`):

```bash
docker compose up --build
```

A API fica disponível em:

`http://localhost:5004`

## 7. Executar isoladamente com Docker

Construir imagem:

```bash
docker build -t img-pagamentos .
```

Executar contentor:

```bash
docker run -d -p 5004:5000 \
  -e MONGO_URI=mongodb://mongo:27017/ \
  -e ORDERS_SERVICE_URL=http://api-encomendas:5003 \
  --name container-pagamentos \
  img-pagamentos
```

## 8. Configuração e integração

O microserviço utiliza as seguintes variáveis de ambiente (definidas em `compose.yaml` com valores padrão e personalizáveis opcionalmente através de um ficheiro `.env` — ver `.env.example` na raiz):

| Variável | Descrição | Valor no Docker Compose |
|---|---|---|
| `MONGO_URI` | URI de ligação ao MongoDB | `mongodb://mongo:27017/` |
| `ORDERS_SERVICE_URL` | Endereço interno do microserviço de encomendas | `http://api-encomendas:5003` |

### Integração com outros microserviços

- **Encomendas (`api-encomendas`)**:
  - Consulta `GET /orders/{order_id}` para confirmar que a encomenda existe e está `pending`.
  - Envia o resultado (`approved` ou `rejected`) para `POST /orders/{order_id}/payment-result`.
  - Se aprovado, marca `order_notified: true` no registo do pagamento; se recusado, não guarda pagamento na base de dados e notifica `api-encomendas` para remover a encomenda pendente.

## 9. Persistência (MongoDB)

Os pagamentos aprovados são persistidos em **MongoDB**, na base de dados **`payments_db`**, coleção **`payments`** (acessível via MongoDB Compass em `mongodb://localhost:27018`).

Cada documento possui `_id` no formato `PAG-XXXXXX`, `order_id` (com índice único), `user_id`, `amount`, `card_last4`, `status`, `order_notified` e `created_at`. Os dados mantêm-se preservados entre reinícios no volume Docker `mongo_data`.
