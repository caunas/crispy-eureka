# Diagrama Entidade-Relacionamento

O modelo representa o relacionamento entre profissionais da saúde e consultas.

```mermaid
erDiagram
    COLLABORATOR ||--o{ CONSULTATION : "possui"

    COLLABORATOR {
        int id PK
        string social_name
        string profession
        string address
        string contact
    }

    CONSULTATION {
        int id PK
        datetime date
        int collaborator_id FK
    }
```

## Regras do relacionamento

- Um profissional da saúde pode possuir zero ou várias consultas.
- Cada consulta deve estar vinculada a exatamente um profissional da saúde.
- `CONSULTATION.collaborator_id` é uma chave estrangeira para `COLLABORATOR.id`.
