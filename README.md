# PsicOps API

API backend desenvolvida com **FastAPI** para gerenciamento de tarefas em um contexto de acompanhamento psicológico.

O projeto é um **MVP técnico** focado em arquitetura backend, validação de dados, persistência com banco relacional, tratamento de erros e testes automatizados.

> Versão atual: módulo de tarefas. Autenticação, usuários, pacientes e permissões ainda não fazem parte do escopo.

---

## Objetivo do projeto

O PsicOps foi criado para praticar e demonstrar fundamentos importantes de backend com Python:

* criação de APIs REST com FastAPI;
* separação em camadas;
* validação de entrada com Pydantic;
* persistência com SQLAlchemy;
* tratamento centralizado de erros;
* testes automatizados com pytest;
* organização de projeto preparada para evolução futura.

---

## Stack utilizada

* **Python 3.11+**
* **FastAPI**
* **SQLAlchemy**
* **Pydantic**
* **SQLite**
* **pytest**
* **Uvicorn**

---

## Funcionalidades atuais

* Criar tarefas.
* Listar tarefas com paginação.
* Buscar tarefa por ID.
* Atualizar tarefa parcialmente.
* Excluir tarefa.
* Validar status permitido.
* Validar ordem entre data de atribuição e data limite.
* Rejeitar campos desconhecidos no payload.
* Sanitizar erros de validação para não ecoar dados enviados pelo usuário.

Status disponíveis:

```text
pending
in_progress
completed
```

---

## Arquitetura

O projeto usa uma estrutura simples em camadas:

```text
requisição HTTP
    ↓
router
    ↓
service
    ↓
repository
    ↓
database
```

Estrutura principal:

```text
app/
├── core/
│   └── config.py
├── database/
│   ├── base.py
│   ├── connection.py
│   └── types.py
├── modules/
│   └── tasks/
│       ├── model.py
│       ├── repository.py
│       ├── router.py
│       ├── schemas.py
│       └── service.py
├── shared/
│   └── exceptions.py
└── main.py
```

Responsabilidades principais:

* `router.py`: define os endpoints HTTP.
* `service.py`: concentra regras de negócio.
* `repository.py`: executa operações no banco.
* `schemas.py`: valida entrada e saída da API.
* `model.py`: define o modelo SQLAlchemy.
* `exceptions.py`: centraliza exceções de domínio.

---

## Endpoints

| Método   | Rota               | Descrição                        |
| -------- | ------------------ | -------------------------------- |
| `GET`    | `/`                | Health check da API              |
| `POST`   | `/tasks/`          | Cria uma tarefa                  |
| `GET`    | `/tasks/`          | Lista tarefas                    |
| `GET`    | `/tasks/{task_id}` | Busca uma tarefa por ID          |
| `PATCH`  | `/tasks/{task_id}` | Atualiza parcialmente uma tarefa |
| `DELETE` | `/tasks/{task_id}` | Remove uma tarefa                |

A documentação interativa fica disponível em:

```text
http://127.0.0.1:8000/docs
```

---

## Exemplo de criação de tarefa

```json
{
  "title": "Registrar emoções",
  "description": "Anotar como me senti durante o dia.",
  "status": "pending",
  "assigned_at": "2026-06-18T09:00:00-03:00",
  "due_date": "2026-06-18T21:00:00-03:00"
}
```

Exemplo com `curl`:

```bash
curl -X POST http://127.0.0.1:8000/tasks/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Registrar emoções",
    "description": "Anotar como me senti durante o dia.",
    "status": "pending",
    "assigned_at": "2026-06-18T09:00:00-03:00",
    "due_date": "2026-06-18T21:00:00-03:00"
  }'
```

---

## Exemplo de atualização parcial

```json
{
  "status": "completed"
}
```

No `PATCH`, ao menos um campo deve ser informado.

Campos opcionais como `description`, `assigned_at` e `due_date` podem receber `null`. Campos obrigatórios como `title` e `status` não aceitam `null`.

---

## Instalação

Clone o repositório:

```bash
git clone https://github.com/VitorHGomesL/PsicOps.git
cd PsicOps
```

Crie e ative um ambiente virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

No Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

Crie o arquivo de configuração local:

```bash
cp .env.example .env
```

Exemplo de `.env`:

```env
APP_NAME=PsicOps API
APP_VERSION=0.1.0
DATABASE_URL=sqlite:///./dev.db
```

---

## Executando o projeto

Inicie o servidor local:

```bash
python -m uvicorn app.main:app --reload
```

A API estará disponível em:

```text
http://127.0.0.1:8000
```

Documentação Swagger:

```text
http://127.0.0.1:8000/docs
```

---

## Testes

Execute a suíte de testes:

```bash
python -m pytest -q
```

Os testes utilizam um banco SQLite temporário, separado do banco local de desenvolvimento.

---

## Decisões técnicas

Algumas decisões adotadas no projeto:

* **FastAPI** para expor a API REST.
* **Pydantic** para validação de dados.
* **SQLAlchemy** para persistência.
* **SQLite** como banco simples para desenvolvimento local.
* Separação entre `router`, `service` e `repository` para manter o código mais organizado.
* Exceções de domínio independentes do protocolo HTTP.
* Sanitização dos erros de validação para evitar retorno desnecessário dos dados enviados pelo usuário.

---

## Limitações atuais

Esta versão ainda não implementa:

* autenticação;
* autorização;
* usuários;
* pacientes;
* perfis de acesso;
* auditoria;
* criptografia de dados sensíveis;
* uso seguro com dados reais de pacientes.

Por isso, o projeto deve ser tratado como **MVP local de estudo e portfólio**, não como aplicação pronta para produção.

---

## Próximos passos

Melhorias planejadas:

* adicionar autenticação;
* separar usuários e tarefas por conta;
* adicionar permissões;
* evoluir de SQLite para PostgreSQL;
* adicionar migrations com Alembic;
* expandir a cobertura de testes;
* criar ambiente com Docker;
* adicionar documentação de decisões arquiteturais.

---

## Autor

**Vitor Gomes**

Estudante de Análise e Desenvolvimento de Sistemas, com foco em desenvolvimento backend com Python, FastAPI, automação e fundamentos de segurança.

* GitHub: [github.com/VitorHGomesL](https://github.com/VitorHGomesL)
* LinkedIn: [linkedin.com/in/vitorhgomesl](https://www.linkedin.com/in/vitorhgomesl/)
