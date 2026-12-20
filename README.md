# Desafio Técnico – Back-end na Lacrei Saúde

API REST desenvolvida com **Django REST Framework** e **PostgreSQL**, com foco em organização arquitetural, segurança, testabilidade e automação do fluxo de desenvolvimento.

## Índice

- [Visão geral](#visão-geral)
- [Funcionalidades](#funcionalidades)
- [Arquitetura](#arquitetura)
- [Tecnologias](#tecnologias)
- [Configuração e execução](#configuração-e-execução)
- [Endpoints](#endpoints)
- [Autenticação](#autenticação)
- [Health checks](#health-checks)
- [Testes e cobertura](#testes-e-cobertura)
- [CI/CD](#cicd)
- [Deploy e rollback](#deploy-e-rollback)
- [Documentação complementar](#documentação-complementar)
- [Uso de IA e refatoração](#uso-de-ia-e-refatoração)

---

## Visão geral

O projeto consiste em uma API REST para gerenciamento de profissionais da saúde e consultas, implementada utilizando Django REST Framework.

A aplicação foi organizada em módulos independentes, com separação entre modelos, serializers, serviços e views. Essa estrutura busca manter as responsabilidades bem definidas e facilitar a manutenção e evolução do código.

## Funcionalidades

- CRUD de profissionais da saúde.
- CRUD de consultas.
- Consulta de profissionais e seus respectivos registros.
- Autenticação de usuários utilizando JWT.
- Emissão, listagem e revogação de API Keys.
- Validação e sanitização dos dados recebidos.
- Verificação de disponibilidade e prontidão da aplicação.
- Registro de logs de acesso e erros.

## Arquitetura

A aplicação utiliza uma organização modular baseada em aplicações Django.

```text
crispy-eureka/
│
├── authentication/
│   ├── models/
│   ├── serializers/
│   ├── services/
│   ├── views/
│   └── tests/
│
├── collaborators/
│   ├── models/
│   ├── serializers/
│   ├── services/
│   ├── views/
│   └── tests/
│
├── consultations/
│   ├── models/
│   ├── serializers/
│   ├── services/
│   ├── views/
│   └── tests/
│
├── health/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── docs/
├── .github/
│   └── workflows/
│
├── Dockerfile
├── compose.yaml
├── pyproject.toml
└── README.md
```

### Responsabilidades

| Camada | Responsabilidade |
|---|---|
| Models | Representação e persistência das entidades. |
| Serializers | Validação, conversão e representação dos dados. |
| Services | Encapsulamento das operações e regras de negócio. |
| Views | Tratamento das requisições e respostas HTTP. |
| Tests | Verificação do comportamento dos componentes. |

A camada de serviços permite manter operações de negócio desacopladas das views, favorecendo a reutilização e a testabilidade.

## Tecnologias

| Tecnologia | Utilização |
|---|---|
| Python 3.12+ | Linguagem principal |
| Django 5.2 | Framework web |
| Django REST Framework | Construção da API REST |
| PostgreSQL | Banco de dados relacional |
| Poetry 2.x | Gerenciamento de dependências |
| Ruff | Lint e formatação |
| coverage.py | Medição de cobertura de testes |
| Docker | Containerização |
| Docker Compose | Orquestração do ambiente local |
| Gunicorn | Servidor WSGI |
| GitHub Actions | Automação do CI/CD |
| Render | Hospedagem da aplicação |

---

## Configuração e execução

### Pré-requisitos

- Python 3.12 ou superior.
- Poetry 2.x.
- Docker com Docker Compose.

### Variáveis de ambiente

Crie seu arquivo `.env` a partir do modelo disponibilizado:

```bash
cp .env.example .env
```

Configure as variáveis necessárias:

| Variável | Descrição |
|---|---|
| `POSTGRES_DB` | Nome do banco de dados |
| `POSTGRES_USER` | Usuário do PostgreSQL |
| `POSTGRES_PASSWORD` | Senha do PostgreSQL |
| `POSTGRES_HOST` | Endereço do servidor PostgreSQL |
| `POSTGRES_PORT` | Porta do PostgreSQL |
| `DJANGO_SECRET_KEY` | Chave secreta do Django |
| `JWT_SIGNING_KEY` | Chave de assinatura dos tokens JWT |
| `DJANGO_DEBUG` | Habilita ou desabilita o modo de depuração |
| `DJANGO_ALLOWED_HOSTS` | Hosts autorizados pelo Django |
| `CORS_ALLOWED_ORIGINS` | Origens autorizadas pelo CORS |

**Importante:** substitua os valores de exemplo por configurações próprias. Não compartilhe ou versione credenciais reais.

### Execução local

Instale as dependências:

```bash
poetry install
```

Inicie o PostgreSQL:

```bash
docker compose up -d db
```

Para execução da aplicação diretamente no host, configure `POSTGRES_HOST=localhost` no `.env`.

Verifique a configuração do Django e aplique as migrations:

```bash
poetry run python manage.py check
poetry run python manage.py migrate
```

Inicie o servidor:

```bash
poetry run python manage.py runserver
```

A API ficará disponível em:

```text
http://127.0.0.1:8000
```

### Execução com Docker Compose

O projeto também disponibiliza um ambiente containerizado com os serviços da aplicação e do PostgreSQL.

Configure o `.env` e execute:

```bash
docker compose up --build -d
```

A aplicação ficará disponível na porta definida por `WEB_PORT`, com valor padrão `8000`.

Para acompanhar os logs:

```bash
docker compose logs -f web
```

Para encerrar os serviços:

```bash
docker compose down
```

O PostgreSQL utiliza um volume persistente, portanto encerrar os containers não remove os dados armazenados.

**Observação:** no ambiente Docker Compose, o hostname utilizado pela aplicação para acessar o PostgreSQL é `db`, conforme a rede interna do Compose.

---

## Endpoints

Os principais recursos disponibilizados pela API estão organizados da seguinte maneira.

### Autenticação e gerenciamento de credenciais

| Método | Endpoint | Descrição |
|---|---|---|
| POST | `/api/auth/register` | Cadastro de usuário, conta e primeira API Key |
| POST | `/api/auth/token/` | Emissão de tokens JWT |
| POST | `/api/auth/token/refresh` | Renovação do access token |
| GET | `/api/auth/api-keys` | Listagem das API Keys |
| POST | `/api/auth/api-keys` | Emissão de uma nova API Key |
| DELETE | `/api/auth/api-keys/{id}` | Revogação de uma API Key |

### Profissionais da saúde

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/api/collaborators/` | Listagem de profissionais |
| POST | `/api/collaborators/` | Cadastro de profissional |
| GET | `/api/collaborators/{id}/` | Consulta de profissional |
| PUT | `/api/collaborators/{id}/` | Atualização de profissional |
| PATCH | `/api/collaborators/{id}/` | Atualização parcial |
| DELETE | `/api/collaborators/{id}/` | Remoção de profissional |

### Consultas

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/api/consultations/` | Listagem de consultas |
| POST | `/api/consultations/` | Cadastro de consulta |
| GET | `/api/consultations/{id}/` | Consulta de registro |
| PUT | `/api/consultations/{id}/` | Atualização de consulta |
| PATCH | `/api/consultations/{id}/` | Atualização parcial |
| DELETE | `/api/consultations/{id}/` | Remoção de consulta |

Os endpoints de listagem também permitem a utilização dos filtros disponibilizados pela implementação.

---

## Autenticação

A aplicação disponibiliza mecanismos de autenticação para usuários e consumidores da API.

### JWT

O mecanismo JWT permite autenticar usuários e emitir tokens de acesso e renovação.

O token de acesso deve ser enviado no cabeçalho HTTP:

```http
Authorization: Bearer <access_token>
```

### API Keys

As API Keys são credenciais destinadas à identificação de consumidores da API.

O sistema permite:

- Emissão de novas credenciais.
- Identificação por prefixo.
- Armazenamento do hash do segredo.
- Consulta dos metadados das credenciais.
- Revogação de chaves.

O segredo original é apresentado no momento da emissão e não é armazenado em texto puro.

---

## Health checks

A aplicação disponibiliza dois endpoints para verificar sua disponibilidade operacional.

| Endpoint | Finalidade |
|---|---|
| `GET /api/health/live/` | Verifica se a aplicação está respondendo. |
| `GET /api/health/ready/` | Verifica se a aplicação consegue consultar o banco de dados. |

A rota de readiness executa uma consulta simples ao banco e retorna:

- HTTP 200 quando a conexão está disponível.
- HTTP 503 quando ocorre uma falha de acesso ao banco.

Ambos os endpoints retornam respostas JSON.

---

## Testes e cobertura

Os testes automatizados utilizam as ferramentas de teste do Django e do Django REST Framework.

A cobertura é medida com `coverage.py`, utilizando configuração definida em `pyproject.toml`.

Execute a suíte de testes:

```bash
poetry run python manage.py test
```

Execute os testes com medição de cobertura:

```bash
poetry run coverage run manage.py test
```

Gere o relatório no terminal:

```bash
poetry run coverage report
```

O pipeline de CI exige uma cobertura mínima de **70%**.

O ambiente automatizado utiliza SQLite para reduzir o tempo de execução e provisionamento dos testes. A validação de integração com PostgreSQL é realizada separadamente.

---

## CI/CD

O projeto utiliza GitHub Actions para automatizar as verificações de qualidade e a construção da imagem Docker.

O fluxo de desenvolvimento segue a estratégia:

```text
feature/*
    |
    v
develop
    |
    | Pull Request
    v
master
    |
    v
Docker Build
```

### Pull Requests

Os PRs destinados à branch `master` passam por duas verificações executadas em paralelo.

**1. Lint (Ruff)**

- `ruff check .`
- `ruff format --check .`

**2. Testes e cobertura**

- Verificação de migrations pendentes.
- Execução da suíte automatizada.
- Medição da cobertura.
- Exigência de cobertura mínima de 70%.

O merge é permitido após a aprovação das verificações obrigatórias.

### Build

Após alterações na branch `master`, o workflow de build:

- Constrói a imagem utilizando o Dockerfile.
- Utiliza o SHA do commit como identificação da imagem.
- Aproveita o cache de build do GitHub Actions.

A imagem é construída sem publicação em um registry externo.

---

## Deploy e rollback

A aplicação está hospedada no Render, utilizando um Web Service para a aplicação Django e um serviço PostgreSQL independente.

O ambiente de produção utiliza Gunicorn como servidor WSGI e PostgreSQL como banco de dados.

### Estratégia de rollback

Em caso de implantação problemática, o procedimento de recuperação da aplicação consiste em:

1. Identificar o deployment que introduziu o problema.
2. Localizar a última versão saudável no histórico de deployments do Render.
3. Executar o rollback para a versão anterior.
4. Verificar os health checks e o funcionamento dos endpoints.
5. Investigar e corrigir o problema no código.
6. Validar a correção por meio do fluxo de desenvolvimento e realizar um novo deploy.

**Atenção:** rollback da aplicação não significa rollback automático do banco de dados. Alterações de esquema e migrations precisam ser avaliadas separadamente, considerando a compatibilidade entre versões e a preservação dos dados.

A estratégia detalhada está documentada em [`docs/general/rollback.md`](docs/general/rollback.md).

---

## Documentação complementar

O repositório contém documentos adicionais sobre decisões arquiteturais e implementação.

| Documento | Conteúdo |
|---|---|
| [`docs/auth/api-auth-design.md`](docs/auth/api-auth-design.md) | Projeto do mecanismo de autenticação |
| [`docs/auth/E-R.md`](docs/auth/E-R.md) | Modelo entidade-relacionamento da autenticação |
| [`docs/general/crud-design.md`](docs/general/crud-design.md) | Projeto das operações CRUD |
| [`docs/general/E-R.md`](docs/general/E-R.md) | Modelo entidade-relacionamento do domínio |
| [`docs/general/rollback.md`](docs/general/rollback.md) | Estratégia de recuperação e rollback |

---

## Uso de IA e refatoração

Durante o processo, foi utilizado principalmente o CODEX (modelo Luna) como ferramenta de execução, e o GPT via chat como ferramenta de exploração. Apesar do desenvolvimento assistido por IA, o projeto foi posteriormente planejado para se adequar às regras de negócio propostas pelo desafio.

Não posso afirmar que 100% do projeto foi escrito com IA; algumas alterações pontuais, principalmente refatorações, foram realizadas manualmente.

### Erros e limitações encontrados

1. **Execução de comandos:** apesar da geração de código, a IA ficava limitada à escrita e não tinha acesso ao daemon do Docker nem ao PyPI. O gerenciamento de dependências e credenciais ficou sob responsabilidade manual.

2. **Credenciais do banco de dados:** as credenciais do `.env` inicialmente geradas eram inconsistentes e causaram problemas de conexão. A solução foi alterar manualmente, dentro do container, a senha do usuário declarado.

3. **Geração da estrutura inicial:** como o script padrão do Django não foi utilizado para gerar o projeto, a IA escreveu o código manualmente. Isso deixou um componente de autenticação do `contrib` fora de `INSTALLED_APPS` (e o admin também não veio por padrão), quebrando a aplicação. A solução foi declarar `django.contrib.auth` manualmente.

4. **TDD:** a IA não implementou o Test-Driven Development de forma satisfatória. Isso não impediu o desenvolvimento, mas é um ponto importante a comentar.

---

Desenvolvido como parte do desafio técnico Back-end da Lacrei Saúde.
