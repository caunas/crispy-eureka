# Testes funcionais — fluxo de autenticação humana

## Pré-condições

- API disponível em `http://localhost:8000` e banco de dados acessível.
- Cada cenário que cria usuário usa username e email inéditos.
- Os corpos das requisições são JSON (`Content-Type: application/json`).

## Testes

### 1. Cadastro cria usuário, conta e primeira API Key

**Objetivo:** validar o cadastro público e a emissão inicial da credencial de consumo.

**Passos:**

1. Enviar `POST /api/auth/register` com:

   ```json
   {
     "username": "ana",
     "email": "ana@example.com",
     "password": "Correct-Horse-Battery-42!"
   }
   ```
2. Guardar o valor de `api_key` retornado para uso nos próximos passos.

**Resultado esperado:** HTTP `201 Created`; resposta contém `user` (id, username e email), `account.id`, `api_key` e `api_key_prefix`. A chave não deve ser vazia e seu prefixo deve corresponder ao início indicado pelo formato da chave. O cadastro cria uma conta e uma chave associadas ao usuário.

### 2. Cadastro rejeita dados inválidos ou duplicados

**Objetivo:** verificar que erros de validação não criam cadastros incompletos.

**Passos:**

1. Enviar `POST /api/auth/register` com uma senha inválida, por exemplo `123`.
2. Enviar novamente com um email já cadastrado e outro username.

**Resultado esperado:** HTTP `400 Bad Request` para cada requisição inválida ou duplicada. Nenhum usuário, conta ou chave adicional deve ser criado por essas tentativas.

### 3. Login humano fornece JWT para administrar chaves

**Objetivo:** validar a autenticação humana e o acesso às rotas de administração.

**Passos:**

1. Enviar `POST /api/auth/token/` com `username` e `password` válidos do cadastro.
2. Guardar o `access` retornado.
3. Enviar `GET /api/auth/api-keys` com `Authorization: Bearer <access>`.

**Resultado esperado:** login retorna HTTP `200 OK` com `access` e `refresh`. A listagem retorna HTTP `200 OK` e apenas metadados das chaves da conta; não deve expor `api_key` nem `key_hash`.

### 4. Credenciais inválidas não autenticam

**Objetivo:** impedir acesso administrativo sem credenciais humanas válidas.

**Passos:**

1. Enviar `POST /api/auth/token/` com username existente e senha incorreta.
2. Enviar `POST /api/auth/api-keys` com JSON `{"name":"Integração"}` sem JWT.

**Resultado esperado:** login retorna HTTP `400 Bad Request` sem tokens. A emissão sem autenticação retorna HTTP `401 Unauthorized` (ou o status de autenticação configurado pelo DRF) e não cria chave.

### 5. Usuário autenticado gera API Key adicional

**Objetivo:** validar a emissão de uma nova chave por um usuário autenticado.

**Passos:**

1. Obter um `access` conforme o teste 3.
2. Enviar `POST /api/auth/api-keys` com `Authorization: Bearer <access>` e `{"name":"Integração de teste"}`.
3. Guardar o `api_key` retornado.
4. Consultar `GET /api/auth/api-keys` com o mesmo Bearer.

**Resultado esperado:** criação retorna HTTP `201 Created` com metadados e a chave original. A listagem inclui a nova chave e seus metadados, mas não retorna novamente o segredo nem seu hash.

### 6. Usuário autenticado revoga uma API Key

**Objetivo:** validar a revogação individual de uma chave pertencente à própria conta.

**Passos:**

1. Obter o id da chave criada no teste 5 pela listagem autenticada.
2. Enviar `DELETE /api/auth/api-keys/{id}` com `Authorization: Bearer <access>`.
3. Repetir a listagem autenticada.

**Resultado esperado:** DELETE retorna HTTP `204 No Content`. A chave permanece registrada como revogada e a listagem informa seu estado revogado. Repetir o DELETE mantém o resultado sem reativar a chave.

## Testes complementares

- **Isolamento entre contas:** com um segundo usuário, confirmar que a listagem não mostra chaves da primeira conta e que tentar revogar uma chave alheia retorna `404 Not Found`, sem alterar essa chave.
- **Revogação impede uso da chave:** após revogar uma API Key, tentar autenticar uma chamada a um endpoint protegido por API Key e confirmar que a credencial é recusada. Este teste depende de existir uma rota de consumo protegida por API Key.
