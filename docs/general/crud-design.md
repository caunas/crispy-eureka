# Proposta de design — CRUD de profissionais e consultas

## 1. Objetivo

Implementar uma API REST com operações CRUD completas para duas entidades:

- **Collaborator**: pessoa profissional da saúde.
- **Consultation**: consulta vinculada a uma pessoa profissional da saúde.

A API deve retornar dados em **JSON** e exigir uma **API Key válida em todas as rotas**, sem exceção.

## 2. Regras de negócio

### 2.1. Collaborator

O cadastro de uma pessoa profissional da saúde deve conter:

- `social_name`: nome social;
- `profession`: profissão;
- `address`: endereço;
- `contact`: contato.

A entidade também deve possuir um identificador primário (`id`).

### 2.2. Consultation

Uma consulta deve conter:

- `date`: data da consulta;
- `collaborator`: referência à pessoa profissional vinculada.

A entidade também deve possuir um identificador primário (`id`). A referência à pessoa profissional é obrigatória: uma consulta não pode existir sem um `Collaborator` associado.

### 2.3. Relacionamento

O relacionamento entre `Collaborator` e `Consultation` é **1:N (um para muitos)**:

- Um `Collaborator` pode estar associado a zero ou muitas `Consultation`.
- Cada `Consultation` deve estar associada a exatamente um `Collaborator`.

A chave estrangeira deve ficar na tabela `Consultation`, por meio do campo `collaborator_id`.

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

## 3. Endpoints

Prefixo geral: `/api/`

Os recursos usam nomes plurais e rotas orientadas a recursos.

### 3.1. Collaborators

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/api/collaborators/` | Lista os profissionais cadastrados. |
| `POST` | `/api/collaborators/` | Cadastra um profissional. |
| `GET` | `/api/collaborators/{id}/` | Recupera um profissional pelo ID. |
| `PUT` | `/api/collaborators/{id}/` | Substitui os dados de um profissional. |
| `PATCH` | `/api/collaborators/{id}/` | Atualiza parcialmente um profissional. |
| `DELETE` | `/api/collaborators/{id}/` | Exclui um profissional. |

### 3.2. Consultations

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/api/consultations/` | Lista as consultas cadastradas. |
| `POST` | `/api/consultations/` | Cadastra uma consulta vinculada a um profissional. |
| `GET` | `/api/consultations/{id}/` | Recupera uma consulta pelo ID. |
| `PUT` | `/api/consultations/{id}/` | Substitui os dados de uma consulta. |
| `PATCH` | `/api/consultations/{id}/` | Atualiza parcialmente uma consulta. |
| `DELETE` | `/api/consultations/{id}/` | Exclui uma consulta. |

### 3.3. Filtragem por profissional

A listagem de consultas deve aceitar o parâmetro `collaborator_id`:

```http
GET /api/consultations/?collaborator_id=1
```

Comportamento esperado:

- Sem `collaborator_id`: retorna a coleção de consultas, respeitando as regras de acesso da API Key.
- Com `collaborator_id`: retorna somente as consultas associadas ao profissional informado.
- Com um ID válido que não possua consultas: retorna uma coleção vazia (`[]`).
- Com um valor inválido para o parâmetro: retorna erro de validação em JSON (`400 Bad Request`).

O filtro não cria um endpoint adicional: é uma consulta parametrizada sobre a coleção de `consultations`.

## 4. Autenticação e proteção por API Key

**Todas as rotas de `collaborators` e `consultations` exigem uma API Key válida.** Essa exigência vale para todos os métodos HTTP, inclusive `GET`, `POST`, `PUT`, `PATCH` e `DELETE`.

Requisitos:

1. A requisição deve apresentar uma API Key pelo mecanismo de transporte já definido no projeto.
2. A API deve validar a chave antes de executar a operação solicitada.
3. Uma chave ausente, inválida, revogada ou expirada (caso o projeto implemente expiração) não pode acessar os recursos.
4. A validação deve ser aplicada de forma centralizada, preferencialmente por uma classe de autenticação e/ou permissão reutilizável do Django REST Framework, evitando repetir verificações em cada ação do ViewSet.
5. Não deve existir exceção pública para listagem, consulta individual, criação, atualização ou exclusão.

A forma exata do cabeçalho HTTP deve seguir o contrato de autenticação por API Key já adotado no projeto; este documento não define um novo esquema de cabeçalho.

### Respostas de autenticação

- Credencial ausente ou inválida: responder com o status HTTP apropriado para falha de autenticação, em JSON.
- Credencial válida, mas sem autorização para determinada operação ou conjunto de dados: responder com `403 Forbidden`, em JSON.

> **Ponto de atenção:** validar que a API Key é válida e determinar quais dados ela pode acessar são responsabilidades relacionadas, mas distintas. O escopo de acesso por conta/API Key deve respeitar as regras de autorização já definidas no projeto. Caso ainda não exista uma regra de isolamento dos registros por conta, ela deve ser definida antes de disponibilizar dados de diferentes contas pela mesma API.

## 5. Arquitetura da implementação

A implementação será feita com **Django REST Framework**, utilizando `ModelViewSet` para os dois recursos.

Estrutura sugerida para o app:

```text
app/
├── models.py
├── serializers.py
├── views.py
└── urls.py
```

### 5.1. Models

- `Collaborator`: representa a pessoa profissional da saúde e seus dados cadastrais.
- `Consultation`: representa a consulta e possui uma ForeignKey obrigatória para `Collaborator`.

### 5.2. Serializers

- `CollaboratorSerializer`: serializa e valida os campos de `Collaborator`.
- `ConsultationSerializer`: serializa e valida os campos de `Consultation`, incluindo a referência obrigatória ao profissional.

A API deve receber e devolver representações JSON dos recursos. O formato exato do campo de relacionamento no payload — por exemplo, `collaborator` contendo o ID — deve ser mantido consistente entre documentação, serializer e implementação.

### 5.3. ViewSets

- `CollaboratorViewSet(ModelViewSet)`: disponibiliza as operações CRUD de `Collaborator`.
- `ConsultationViewSet(ModelViewSet)`: disponibiliza as operações CRUD de `Consultation` e implementa o filtro por `collaborator_id` em `get_queryset()` ou mecanismo equivalente.

A exigência de API Key deve ser aplicada globalmente ou por configuração comum aos dois ViewSets. A solução escolhida deve garantir que nenhuma ação gerada pelo router fique desprotegida.

### 5.4. URLs

Registrar os dois ViewSets em um router do DRF, associado ao prefixo `/api/`:

- `collaborators` → `CollaboratorViewSet`;
- `consultations` → `ConsultationViewSet`.

## 6. Formato de resposta

Todas as respostas dos endpoints devem ser JSON, inclusive respostas de erro.

A configuração de renderização da API deve restringir os renderers ao `JSONRenderer`, caso a interface navegável do DRF não faça parte dos requisitos do projeto.

Os status HTTP devem refletir o resultado da operação. Como referência:

| Situação | Status esperado |
|---|---:|
| Listagem ou recuperação bem-sucedida | `200 OK` |
| Criação bem-sucedida | `201 Created` |
| Atualização bem-sucedida | `200 OK` |
| Exclusão bem-sucedida | `204 No Content` |
| Dados inválidos | `400 Bad Request` |
| Recurso inexistente | `404 Not Found` |
| API Key ausente ou inválida | `401 Unauthorized` (ou o status definido pelo contrato de autenticação existente) |
| Sem autorização para o recurso | `403 Forbidden` |

No caso de `204 No Content`, a resposta não deve conter corpo.

## 7. Critérios de aceite

- [ ] É possível criar, listar, recuperar, atualizar e excluir `Collaborator`.
- [ ] É possível criar, listar, recuperar, atualizar e excluir `Consultation`.
- [ ] Toda consulta exige um `Collaborator` existente.
- [ ] Um profissional pode estar associado a várias consultas.
- [ ] `GET /api/consultations/?collaborator_id={id}` filtra as consultas pelo profissional.
- [ ] Todas as rotas exigem API Key válida, independentemente do método HTTP.
- [ ] Requisições sem API Key válida são rejeitadas antes da execução da operação.
- [ ] Respostas da API são JSON, exceto respostas `204 No Content`, que não possuem corpo.
- [ ] Erros de validação e de acesso também são retornados em JSON.

## 8. Pontos a confirmar durante a implementação

1. **Escopo da API Key:** confirmar se uma API Key dá acesso a todos os registros ou somente aos registros vinculados à conta proprietária da chave. Não presumir isolamento por conta sem validar a regra de negócio.
2. **Exclusão de profissional com consultas vinculadas:** definir se a exclusão deve ser bloqueada (`PROTECT`/`RESTRICT`), se as consultas também devem ser excluídas (`CASCADE`) ou se haverá outra regra. A escolha deve ser explícita para evitar perda acidental de histórico.
3. **Representação da data:** definir se `date` representa apenas uma data (`DateField`) ou data e horário (`DateTimeField`), conforme o significado de uma consulta no domínio.
4. **Semântica de `PUT`:** tratar como substituição completa do recurso; usar `PATCH` para alterações parciais.

---

**Escopo desta proposta:** desenho das entidades, relacionamento, rotas, filtragem, autenticação obrigatória por API Key e estrutura geral de implementação. Regras não especificadas estão destacadas como pontos a confirmar, em vez de serem assumidas.
