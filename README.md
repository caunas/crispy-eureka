# API Lacrei Saúde

Boilerplate de API com Django REST Framework e PostgreSQL.

## Uso de IA e refatoração

Durante o processo, foi utilizado primariamente o CODEX (modelo luna) como ferramenta de execução, e o GPT via chat como ferramenta de exploração.
Apesar do desenvolvimento assistido por IA, o projeto foi planejado posteriormente para se enquadrar nas regras de negócio propostos pelo desafio.

Não posso dizer que 100% do projeto foi escrito usando IA, algumas alterações pontuais (principalmente refatoraçao) foram feitas a mão por mim.

### Erros:
1. Run de comandos: Apesar da geração de código, a IA ficava limitada apenas a escrever, não tendo acesso nem ao daemon do Docker nem ao PyPi, então o gerenciamento de dependencias e credenciais ficou manual.
2. Credenciais do banco de dados: Parece que a primeira geração de credenciais .env eram inconsistentes, levando a problemas de conexão do app com o db. A solução foi entrar no container e alterar a senha do usuário declarado manualmente.
3. Geração de boilerplate: Por não usar o script padrão do django para gerar o projeto, a IA teve de escrever o código ela mesma, o que levou com que um componente de autenticação do contrib não fosse declarado no INSTALED_APPS (na verdade, nem o admin veio por padrão) , quebrando a aplicação. A solução foi declarar ```django.contrib.auth ``` manualmente.
4. TDD: Parece que a IA não conseguiu implementar tão bem o Test-Driven Development no projeto, não é nada que atrapalhe, mas é um ponto a mais para comentar

## Build
### Dependências

- Python 3.12 ou superior
- Poetry 2.x
- Docker com Docker Compose

### Configuração local

```bash
cp .env.example .env
poetry install
docker compose up -d db
poetry run python manage.py runserver
```

Se necessário, ajuste as variáveis em `.env`. A API local usa `localhost` como host do PostgreSQL; para executar a aplicação em um container na mesma rede Compose, configure `POSTGRES_HOST=db`.

### Health checks

- `GET /api/health/live`: confirma que o processo Django está respondendo.
- `GET /api/health/ready`: executa uma consulta no PostgreSQL e retorna `200` quando disponível ou `503` quando indisponível.

As respostas são JSON. Para iniciar apenas o banco de dados: `docker compose up -d db`.
