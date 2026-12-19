# Desafio Técnico – Back-end na Lacrei Saúde

API desenvolvida com Django REST Framework e PostgreSQL.

## Build e execução

### Pré-requisitos

- Python 3.12 ou superior
- Poetry 2.x
- Docker com Docker Compose

### Preparar e iniciar a aplicação

Na raiz do projeto, configure o ambiente e instale as dependências:

```bash
cp .env.example .env
poetry install
```

Inicie o PostgreSQL e execute as verificações do Django:

```bash
docker compose up -d db
poetry run python manage.py check
```

Inicie o servidor de desenvolvimento:

```bash
poetry run python manage.py runserver
```

A API ficará disponível em `http://127.0.0.1:8000`. Ajuste as variáveis do banco em `.env` quando necessário. Para uma aplicação executada no host, use `localhost` como `POSTGRES_HOST`; dentro da rede do Compose, use `db`.

### Health checks

- `GET /api/health/live`: confirma que o processo Django está respondendo.
- `GET /api/health/ready`: consulta o PostgreSQL e retorna `200` quando disponível ou `503` quando indisponível.

As respostas são JSON.

## Testes e cobertura

Execute a suíte de testes Django com:

```bash
poetry run python manage.py test
```

A cobertura é medida pelo pacote `coverage.py`, configurado em `pyproject.toml`. Para executar os testes com medição e consultar o relatório no terminal:

```bash
poetry run coverage run manage.py test
poetry run coverage report
```

## Fluxo de CI/CD

Os workflows do GitHub Actions validam pull requests destinados à branch `master` e constroem a imagem Docker após alterações nessa branch. Pela política do projeto, esses PRs devem partir da branch `develop`.

### Verificações do pull request

Ao abrir ou atualizar um PR para `master`, duas verificações são executadas em paralelo:

- **Lint (Ruff):** executa `ruff check .` e confere a formatação com `ruff format --check .`.
- **Testes e cobertura:** verifica se há migrações pendentes, executa os testes com `coverage.py` e exige cobertura mínima de **70%**.

Se ambas passarem, o PR está validado para merge.

### Build após o merge

Após o merge em `master`, o workflow de build constrói a imagem Docker usando o `Dockerfile` do projeto. A imagem recebe uma tag baseada no SHA do commit e a construção não faz push para um registry. Assim, o workflow valida o build, mas a imagem ainda não fica publicada para distribuição.

## Uso de IA e refatoração

Durante o processo, foi utilizado primariamente o CODEX (modelo luna) como ferramenta de execução, e o GPT via chat como ferramenta de exploração. Apesar do desenvolvimento assistido por IA, o projeto foi planejado posteriormente para se enquadrar nas regras de negócio propostas pelo desafio.

Não posso dizer que 100% do projeto foi escrito usando IA; algumas alterações pontuais, principalmente refatorações, foram feitas manualmente.

### Erros

1. **Execução de comandos:** apesar da geração de código, a IA ficava limitada a escrever e não tinha acesso ao daemon do Docker nem ao PyPI. O gerenciamento de dependências e credenciais ficou manual.
2. **Credenciais do banco de dados:** as credenciais `.env` inicialmente geradas eram inconsistentes e causaram problemas de conexão. A solução foi alterar manualmente, dentro do container, a senha do usuário declarado.
3. **Geração da estrutura inicial:** como o script padrão do Django não foi usado para gerar o projeto, a IA escreveu o código manualmente. Isso deixou um componente de autenticação do `contrib` fora de `INSTALLED_APPS` (e o admin também não veio por padrão), quebrando a aplicação. A solução foi declarar `django.contrib.auth` manualmente.
4. **TDD:** a IA não implementou o Test-Driven Development de forma satisfatória. Isso não impediu o desenvolvimento, mas é um ponto a comentar.
