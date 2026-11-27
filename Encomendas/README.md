# Orders Service — Microserviço de Encomendas

## 1. Descrição

Microserviço responsável pela gestão de encomendas numa loja online de sapatilhas.

Desenvolvido em Python utilizando Flask, com comunicação entre microserviços através de HTTP e execução em Docker.

## 2. Tecnologias utilizadas

- Python 3.12
- Flask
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

- pending
- confirmed
- payment_failed
- cancelled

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

O serviço de catálogo é consultado através da variável de ambiente:

`CATALOG_SERVICE_URL`

O endpoint de verificação de stock utilizado atualmente é provisório e deverá ser ajustado ao contrato definitivo do serviço de catálogo.

O processamento de pagamentos está preparado através de um endpoint de resultado de pagamento. A integração efetiva com o serviço de pagamentos será realizada posteriormente.

## 10. Persistência

Nesta versão, as encomendas são armazenadas temporariamente em memória.

Os dados são perdidos quando a aplicação é reiniciada. A integração com uma solução de persistência poderá ser realizada numa fase posterior.