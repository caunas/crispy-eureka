# Repository Guidelines

## Project Structure

This repository is a small Django REST Framework API. `manage.py` is the Django entry point; `config/` contains project settings and ASGI/WSGI URL configuration; `health/` contains the health-check app and routes. `compose.yaml` defines the PostgreSQL service, while `pyproject.toml` and `poetry.lock` manage Python dependencies. No separate test or static asset directories are present yet.

## Build, Test, and Development

- `poetry install` installs the locked dependencies.
- `docker compose up -d db` starts PostgreSQL for local development.
- `poetry run python manage.py runserver` starts the API at the Django development server address.
- `poetry run python manage.py check` runs Django's configuration checks.
- `poetry run python manage.py test` discovers and runs Django tests; add tests alongside the app they cover.

Copy `.env.example` to `.env` before running locally and adjust database values as needed. Use `POSTGRES_HOST=db` when the application itself runs in the Compose network; use `localhost` for a host-run server.

## Coding Style

Use Python 3.12+, four spaces for indentation, and PEP 8 naming: `snake_case` for modules, functions, and variables; `PascalCase` for classes; and uppercase names for constants. Keep Django app code in its app package and route names descriptive. No formatter or linter is configured, so keep changes consistent with the surrounding code and use Django checks.

Document every function with a docstring of exactly three paragraphs: **Context** explains its purpose; **Input** lists accepted arguments and their types or classes; **Output** describes the return value and its type or class. For views and ViewSets, also document the accepted HTTP method and request input format (such as JSON or path parameters), plus the possible error status codes the route returns.

## REST API Design

Build a RESTful API around resources and representations. Use resource nouns in URLs, HTTP methods for resource operations, and standard status codes and content types. Keep requests stateless, make responses cacheable where appropriate, and preserve method semantics such as safe `GET` and idempotent `PUT`/`DELETE`. Follow the uniform interface and layered-system constraints; add other REST constraints when relevant. Document route inputs and error responses as described above.

## Testing

Use Test-Driven Development (TDD) as the default workflow: write the tests first, implement the minimum viable solution, then refine or refactor it while keeping the previously passing tests green. For each new implementation, add one or more tests whenever applicable. Cover the successful path and error cases in which the method or endpoint is expected to return an error. Add Django tests in the relevant app (for example, `health/tests.py`) and use `TestCase` or DRF's `APITestCase`. Name test methods `test_<behavior>` and run them with `poetry run python manage.py test`.

## Commits and Pull Requests

Use Conventional Commits for commit messages, following `<type>[optional scope]: <description>` (for example, `feat(health): adiciona endpoint de prontidão` or `fix: trata erros de banco de dados`). Escreva as mensagens de commit em português, com uma descrição curta e no imperativo. Pull requests should explain the change and how it was checked; include linked issue context and request/response examples for API changes.

## Configuration and Security

Keep local secrets in `.env`; do not commit credentials or production secrets. Set a private `DJANGO_SECRET_KEY` and disable `DJANGO_DEBUG` outside local development. Update `.env.example` when adding required configuration, using safe placeholder values.

## Dockerfiles

- Use multi-stage builds to separate compilation and dependency installation from the final runtime image. Keep only what the application needs to run in the final stage, copying build artifacts with `COPY --from=build`. Independent stages may run in parallel.
- Prefer small, official, verified, or Docker-sponsored base images. Pin base images to an explicit version and digest (for example, `alpine:3.21@sha256:...`) for reproducible builds. Configure Dependabot to propose controlled updates to image tags and digests.
- Order layers by how often their inputs change: copy dependency manifests first, install dependencies, then copy application source. This lets Docker reuse the dependency cache when source code changes.
- When installing packages with `apt-get`, run `apt-get update` and `apt-get install` in the same `RUN`; use `--no-install-recommends` and remove `/var/lib/apt/lists/*` in that same layer.
- Run the application as a non-root user.
- Never pass secrets through `ENV` or `ARG`. Use BuildKit secret mounts for secrets needed during a build.
- Use exec-form JSON syntax for `ENTRYPOINT` and `CMD`. `ENTRYPOINT` defines the main command and `CMD` supplies its default arguments.
- In entrypoint scripts, finish with `exec "$@"` so the application becomes PID 1 and receives Unix signals directly, allowing `docker stop` to shut it down cleanly.
