# Sapatilhas Store — Sistema de Gestão de uma Loja de Sapatilhas

Projeto de grupo para a disciplina de **Arquitetura Avançada de Sistemas** (Universidade Autónoma de Lisboa).

Sistema distribuído baseado em **microserviços** desenvolvidos em **Python (Flask)**, containerizados com **Docker / Docker Compose** e com persistência em **MongoDB**.

---

## Arquitetura do Sistema

O sistema é composto por **4 microserviços independentes**, ligados entre si através de duas redes Docker (`loja` para comunicação HTTP entre serviços e `dados` para ligação isolada ao MongoDB):

| Microserviço | Porta Local | Base de Dados (MongoDB) | Documentação |
|---|---|---|---|
| **Catálogo e Stock** (`api-catalogo`) | `http://localhost:5001` | `catalog_db` (`products`, `carrinho`) | [catalogo/README.md](catalogo/README.md) |
| **Utilizadores** (`api-utilizadores`) | `http://localhost:5002` | `users_db` (`users`) | [utilizadores/README.md](utilizadores/README.md) |
| **Encomendas** (`api-encomendas`) | `http://localhost:5003` | `orders_db` (`orders`) | [Encomendas/README.md](Encomendas/README.md) |
| **Pagamentos** (`api-pagamentos`) | `http://localhost:5004` | `payments_db` (`payments`) | [Pagamentos/README.md](Pagamentos/README.md) |

```mermaid
flowchart LR
    Cliente["Browser do Cliente"]

    subgraph RedeLoja["Rede Docker: loja"]
        Cat["api-catalogo (:5001)\nLoja Web + Catálogo/Stock"]
        User["api-utilizadores (:5002)\nLogin, Registo e Perfil"]
        Enc["api-encomendas (:5003)\nAPI de Encomendas"]
        Pag["api-pagamentos (:5004)\nAPI de Pagamentos"]
    end

    subgraph RedeDados["Rede Docker: dados"]
        Mongo[("MongoDB 8 (:27018)\ncatalog_db | users_db\norders_db | payments_db")]
    end

    Compass["MongoDB Compass\nmongodb://localhost:27018"]

    Cliente -->|"Loja, Carrinho, Checkout"| Cat
    Cliente -->|"Login, Registo, Perfil"| User
    Cat -->|"Criar / Consultar Encomendas"| Enc
    Cat -->|"Iniciar / Consultar Pagamento"| Pag
    Enc -->|"Verificar e Descontar Stock"| Cat
    Pag -->|"Validar e Confirmar Encomenda"| Enc

    Cat --> Mongo
    User --> Mongo
    Enc --> Mongo
    Pag --> Mongo
    Compass -.-> Mongo
```

---

## Como Executar

1. *(Opcional)* Copiar `.env.example` para `.env` caso pretenda personalizar variáveis de ambiente (como `SECRET_KEY` ou portas). Se não criar `.env`, o `compose.yaml` utiliza automaticamente os valores padrão.
2. Na pasta `online-store`, executar:
   ```bash
   docker compose up --build
   ```
3. Abrir a loja no browser em **`http://localhost:5001`**.

Para reiniciar completamente do zero (limpando a base de dados):
```bash
docker compose down -v
docker compose up --build
```

---

## MongoDB Compass

Com os contentores a correr, ligue o **MongoDB Compass** usando a seguinte URI:

```text
mongodb://localhost:27018
```

No Compass poderá consultar as 4 bases de dados independentes (`catalog_db`, `users_db`, `orders_db` e `payments_db`), bem como gerir produtos e stock em tempo real.

### Importar o catálogo completo (12 sapatilhas)

No primeiro arranque, o serviço de catálogo insere 3 sapatilhas de salvaguarda. Para carregar o catálogo completo (com todas as 12 sapatilhas e respetivas imagens):

1. No MongoDB Compass, abra **`catalog_db`** → **`products`** e elimine os 3 documentos iniciais (ou apague e recrie a coleção `products`).
2. Clique em **ADD DATA** → **Import JSON or CSV file**.
3. Selecione o ficheiro [`catalogo/produtos_compass.json`](catalogo/produtos_compass.json) e clique em **Import**.

---

## Contas e Simulação de Pagamento

- **Utilizadores iniciais** (criados automaticamente se `users_db` estiver vazia):
  - `bruno@email.com` / password `123`
  - `paulo@email.com` / password `456`
- **Simulação de pagamento**:
  - Cartões terminados em `0000` → **recusado** (mostra aviso e remove a encomenda pendente).
  - Qualquer outro número de cartão → **aprovado** (confirma a encomenda, regista o pagamento e desconta o stock no catálogo).
