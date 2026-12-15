```mermaid

erDiagram
    %% Autenticação

    User {
        %% padrão do Django
        int id PK "not null"
    }

    Account {
        %% entidade de faturamento
        int id PK "not null"
        int user_id FK, UK "not null — uma conta por usuário"
    }

    APIKey {
        %% melhor usar UUID
        int id PK "not null"
        int account_id FK "not null"
        %% o ideal é disponibilizar a chave original no momento da criação, apenas uma vez
        text key_hash UK "not null — obviamente essa prr tem q tá hasheada"
        date created_at "not null"
        date revoked_at
    }

    User ||--|| Account : "possui"
    Account ||--o{ APIKey : "possui"
  
```
