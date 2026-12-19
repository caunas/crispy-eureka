# Proposta de arquitetura — `/api/auth`

## 1. Objetivo

O conjunto `/api/auth` será responsável pelo cadastro de usuários e pelo gerenciamento das credenciais utilizadas para consumir a API. A proposta é começar com um mecanismo de autenticação baseado em **API Keys**, mantendo a arquitetura preparada para incorporar, futuramente, planos, assinaturas, cobrança por consumo e integração com provedores de pagamento.

A autenticação deve identificar a conta responsável por cada requisição sem acoplar a credencial ao plano contratado ou ao método de pagamento. Dessa forma, a introdução de funcionalidades financeiras não exigirá a substituição do mecanismo de autenticação já adotado.

O escopo inicial não contempla a implementação do sistema de pagamentos nem de todo o fluxo de autenticação humana para um painel web. O foco é estabelecer as entidades, os limites de responsabilidade e os endpoints necessários para o cadastro e o uso de API Keys.

## 2. Princípios e decisões arquiteturais

### 2.1. Separação entre usuário, conta e credencial

A modelagem deve distinguir três conceitos:

- **User:** representa a identidade de uma pessoa. O gerenciamento de usuários e senhas deve aproveitar os recursos nativos do Django, incluindo seu mecanismo de hash de senhas.
- **Account:** representa a conta consumidora da API. É a entidade proprietária do consumo e a referência para futuras informações comerciais e financeiras.
- **APIKey:** representa uma credencial usada por uma aplicação ou integração para autenticar requisições em nome de uma `Account`.

Para separar as responsabilidades, o Django gerencia usuários e suas credenciais, enquanto tokens JWT autenticam as requisições humanas aos endpoints administrativos. API Keys autenticam aplicações consumidoras em nome de uma `Account`; elas não substituem o JWT exigido para administrar credenciais.

A relação inicial será:

`User → Account → APIKey`

Cada usuário possuirá exatamente uma conta, e cada conta poderá possuir várias `APIKey`s. Essa estrutura permite, por exemplo, separar credenciais de produção, desenvolvimento e integrações diferentes sem criar uma conta financeira distinta para cada chave.

Na primeira versão, cada `Account` terá exatamente um `User` proprietário. A inclusão futura de membros, papéis e permissões poderá permitir acesso compartilhado à mesma conta por equipes ou organizações, sem alterar a regra de uma conta por usuário.

### 2.2. A conta como referência para o futuro faturamento

O faturamento deverá ser associado à `Account`, e não diretamente ao `User` ou à `APIKey`.

Todas as chaves vinculadas a uma mesma conta representam consumo dessa conta. Isso permite consolidar o uso de diferentes aplicações e credenciais em uma única relação comercial.

A entidade `Account` deve existir e ser persistida desde o cadastro inicial. No futuro, ela poderá se relacionar com entidades de um módulo financeiro separado, por exemplo:

- `Subscription`: plano e assinatura contratados;
- `UsageRecord`: registros ou agregações de consumo;
- `Invoice`: faturas e valores devidos;
- `Payment`: registros e estado de pagamentos.

O módulo futuro de billing poderá armazenar identificadores do cliente no provedor de pagamentos e referências necessárias à cobrança. Dados sensíveis de cartão, como número completo e CVV, não devem ser armazenados pela aplicação; devem permanecer sob responsabilidade do provedor de pagamentos.

### 2.3. Autenticação, autorização e cobrança são responsabilidades distintas

A arquitetura deve manter separados:

- **Autenticação:** identifica a credencial e a conta que originaram a requisição.
- **Autorização:** determina quais recursos e operações aquela identidade pode acessar.
- **Rate limiting:** controla a frequência de requisições em um intervalo.
- **Quota:** limita o volume total de consumo em um período ou conforme o plano.
- **Usage metering:** registra e consolida o consumo realizado.
- **Billing:** calcula valores e administra cobranças e pagamentos.

Esses componentes poderão se integrar, mas não devem ser tratados como uma única responsabilidade. Em particular, a autenticação por API Key não deve depender de o usuário possuir uma assinatura paga: a validação da credencial identifica a conta; regras de plano, limite e cobrança serão verificadas por componentes próprios quando forem implementados.

Para as requisições humanas de administração, o Django continuará responsável pelo gerenciamento do `User` e pela validação das credenciais no fluxo de obtenção do token. O cliente enviará um JWT no cabeçalho `Authorization: Bearer <token>`, e uma classe de autenticação do Django REST Framework validará o token e associará o `User` à requisição. `IsAuthenticated` verificará essa identidade autenticada; autorização adicional confirmará o acesso do usuário à `Account` e às operações solicitadas. Esse fluxo não depende de sessão de navegador.

Os tokens JWT e as API Keys têm finalidades distintas: o JWT representa o usuário que administra a conta; a API Key representa a conta usada por uma aplicação consumidora. A emissão e a renovação dos JWT deverão usar credenciais de usuário gerenciadas pelo Django. Os tokens de acesso terão duração de uma hora; um JWT já emitido poderá continuar válido até expirar se não houver mecanismo de revogação.

## 3. API Keys

### 3.1. Emissão e armazenamento

As API Keys devem ser geradas pelo servidor usando um gerador criptograficamente seguro. Cada chave deverá possuir um identificador ou prefixo público que permita localizar seu registro sem armazenar o segredo em texto puro.

O segredo completo será apresentado ao consumidor somente no momento da criação. O banco de dados armazenará o hash da chave, além dos metadados necessários para gerenciá-la. Como a chave terá alta entropia, um hash criptográfico adequado, como SHA-256, é suficiente para verificar a credencial; algoritmos lentos de hash de senhas são destinados a segredos humanos de baixa entropia.

A aplicação não deverá registrar o segredo completo em logs, mensagens de erro ou ferramentas de monitoramento. A transmissão deverá ocorrer exclusivamente por HTTPS.

### 3.2. Metadados recomendados

O registro de uma API Key deverá contemplar, no mínimo:

- identificador interno;
- conta à qual pertence (`account_id`);
- nome ou descrição para reconhecimento pelo titular;
- prefixo público da chave;
- hash do segredo;
- data de criação;
- usuário que criou a chave, quando aplicável;
- data da última utilização;
- data de expiração, quando aplicável;
- data de revogação, quando aplicável.

A aplicação deverá permitir revogação individual e rotação de credenciais. A listagem de chaves deverá expor apenas metadados e nunca revelar novamente o segredo original.

### 3.3. Uso nas requisições

As aplicações consumidoras enviarão a API Key em cada requisição, por meio do cabeçalho `Authorization`. O mecanismo de autenticação do Django REST Framework deverá validar a credencial, verificar se está ativa e não expirada, confirmar que a conta associada está ativa e disponibilizar a identidade da conta para as camadas seguintes.

A identidade autenticada da API representa a `Account`, não necessariamente uma pessoa específica. Portanto, a aplicação não deverá tratar automaticamente o proprietário da conta como se tivesse realizado pessoalmente cada requisição.

### 3.4. Statelessness e semântica HTTP

O modelo de consumo será compatível com o princípio stateless do REST: cada requisição deverá carregar as informações necessárias para autenticar o consumidor, sem depender de uma sessão conversacional mantida entre requisições. No caso desta API, a credencial será enviada em cada chamada.

Isso não significa que a API não mantenha estado no servidor. O banco continuará armazenando os metadados, o hash, a validade e o estado de revogação das API Keys. A característica stateless refere-se à independência entre as requisições do ponto de vista da sessão do cliente, não à ausência de persistência no servidor.

A semântica dos métodos HTTP também deverá ser respeitada: `GET` será utilizado para leitura, enquanto operações que criam ou alteram recursos, como a emissão de uma API Key, utilizarão `POST` ou `DELETE`, conforme a operação. Uma rota `GET` não deverá gerar uma nova credencial nem produzir outros efeitos colaterais.

## 4. Proposta de endpoints

A proposta inicial para o conjunto `/api/auth` é a seguinte:

| Endpoint | Método | Acesso | Responsabilidade |
|---|---|---|---|
| `/api/auth/register` | `POST` | Público | Cadastrar um usuário, criar sua conta e emitir a primeira API Key. |
| Endpoint de obtenção/renovação de JWT | `POST` | Público, com credenciais válidas | Emitir ou renovar o token usado pelo usuário nos endpoints administrativos. |
| `/api/auth/api-keys` | `POST` | Identidade humana autenticada e autorizada na conta | Emitir uma API Key adicional para uma conta existente. |
| `/api/auth/api-keys` | `GET` | Identidade humana autenticada e autorizada na conta | Listar as API Keys da conta, exibindo somente metadados. |
| `/api/auth/api-keys/{id}` | `DELETE` | Identidade humana autenticada e autorizada na conta | Revogar uma API Key específica pertencente à conta. |

### 4.1. `POST /api/auth/register`

Endpoint público para criação de uma nova identidade e de sua estrutura inicial de consumo.

O cadastro receberá os dados necessários do usuário, incluindo username, email e senha. A criação deverá utilizar os mecanismos nativos do Django, especialmente o gerenciador de usuários e o método apropriado para criar usuários com a senha devidamente processada.

Como parte da mesma operação, o sistema deverá:

1. validar os dados e as regras de unicidade;
2. criar o `User`;
3. criar a `Account` associada ao usuário;
4. gerar a primeira API Key da conta;
5. persistir apenas o hash e os metadados da chave;
6. retornar a chave original uma única vez, junto das informações não sensíveis necessárias para confirmar o cadastro.

A primeira API Key será emitida no cadastro para que o consumidor possa começar a utilizar a API sem depender de uma operação separada de geração de credenciais. A resposta não deverá incluir senha, hash da chave ou outros segredos internos.

O endpoint deverá considerar validação de email, proteção contra abuso e limitação de tentativas de cadastro conforme as regras do produto. A exigência de confirmação de email poderá ser definida pela política de liberação de uso da API.

### 4.2. `POST /api/auth/api-keys`

Endpoint para emitir novas API Keys para uma conta existente.

A operação deverá exigir um JWT válido que identifique um usuário gerenciado pelo Django, além de autorização para administrar as credenciais da conta. O token deverá ser enviado em `Authorization: Bearer <token>`. A API Key de consumo não deverá ser tratada como substituta da autenticação humana necessária para administrar credenciais.

A chave recém-gerada será apresentada uma única vez. O banco armazenará somente seu hash e metadados.

```mermaid

flowchart TD
    A[Recebe Request com JWT Bearer] --> B{JWT válido e usuário autenticado?}

    B -->|Credenciais válidas| C(Gera APIKey original)
    B -->|Credenciais inválidas| Z(Retorna erro 401)

    C --> F(Hash da APIKey)
    F --> G(Insere a APIKey hasheada no banco de dados)
    G --> D(Retorna APIKey original)
  
```

### 4.3. `GET /api/auth/api-keys`

Endpoint para listar as `APIKey`s associadas à conta autorizada.

A resposta poderá conter nome, prefixo, datas de criação e última utilização, expiração e situação da credencial. O segredo original não poderá ser recuperado nem exibido novamente.

Por tanto, a rota deve retornar apenas metadados.

```mermaid
    flowchart TD
    A[Recebe Request com JWT Bearer] --> B{JWT válido e usuário autenticado?}

    B -->|Credenciais válidas| C(Identifica usuário autenticado)
    B -->|Credenciais inválidas| Z(Retorna erro 401 Unauthorized)

    C --> D(Identifica a conta vinculada ao usuário)
    D --> E(Consulta as APIKey pertencentes à conta)
    E --> F(Serializa os metadados das APIKey)
    F --> G(Retorna a lista de APIKey com 200 OK)
```

### 4.4. `DELETE /api/auth/api-keys/{id}`

Endpoint para revogar uma credencial específica.

A operação deverá confirmar que a chave pertence à conta sobre a qual o solicitante possui autorização. A revogação deverá impedir novas autenticações com aquela chave. O registro poderá ser mantido para auditoria, utilizando um campo de revogação em vez de apagar necessariamente o histórico.

## 5. Transações de banco de dados

As operações que alterarem múltiplas entidades relacionadas deverão ser executadas dentro de uma transação atômica, utilizando `transaction.atomic()` do Django. Essa garantia deverá ser aplicada preferencialmente na camada de serviço responsável pela operação de negócio, chamada pelas views, evitando espalhar a lógica transacional em vários pontos da aplicação.

O caso mais importante é `POST /api/auth/register`, pois o cadastro envolve a criação de `User`, `Account` e `APIKey`.

A transação atômica garante a propriedade **tudo ou nada**: ou todas as gravações necessárias são confirmadas, ou nenhuma delas é persistida. Se ocorrer uma exceção durante a criação da conta ou da API Key, a criação anterior do usuário também será revertida.

Sem essa garantia, uma falha intermediária poderia deixar dados inconsistentes, como um usuário cadastrado sem conta consumidora ou uma conta sem a credencial inicial esperada. Isso criaria registros órfãos e exigiria rotinas adicionais de correção.

A mesma abordagem deverá ser considerada em outras operações futuras que envolvam várias gravações dependentes, como emissão de chave acompanhada de registro de auditoria ou atualização coordenada de dados de faturamento. Operações simples que alterem apenas um registro não exigem necessariamente uma transação explícita, embora possam participar de uma transação maior.

A transação do banco não deve permanecer aberta durante chamadas demoradas a serviços externos, como provedores de pagamento ou serviços de email. Para esses casos, a aplicação deverá persistir o estado local de forma consistente e tratar a comunicação externa separadamente, por meio de mecanismos apropriados, como tarefas assíncronas e processamento idempotente.

## 6. Organização sugerida no Django

A separação inicial dos aplicativos poderá seguir esta divisão:

- **`users`:** modelo de usuário customizado, baseado nos recursos de autenticação do Django;
- **`accounts`:** modelo e regras da conta consumidora;
- **`api_keys`:** modelo das credenciais, geração, validação, revogação e classe de autenticação integrada ao Django REST Framework;
- autenticação JWT: validação dos tokens de usuário pelo Django REST Framework para proteger os endpoints administrativos.

Não é necessário criar um aplicativo genérico chamado `security` nesta etapa. O nome `api_keys` expressa melhor a responsabilidade concreta do componente. Autorização poderá ser implementada por permissões do DRF e regras próprias das aplicações, sem exigir que toda a lógica de segurança seja concentrada em um único app.

O sistema de autenticação por API Key deverá identificar a conta consumidora e disponibilizar essa identidade às views e aos serviços. A autorização de cada operação permanecerá separada da validação da chave.

Rotas operacionais ou de infraestrutura, como uma rota de health check, deverão receber uma política de acesso explícita e própria. Não se deve exigir API Key indiscriminadamente de endpoints que precisam permanecer acessíveis a verificadores de disponibilidade.

## 7. Preparação para evolução

A implementação inicial deverá evitar dependências prematuras de pagamentos, mas preservar pontos claros de integração:

- a `Account` será a referência para assinaturas, consumo consolidado e cobranças;
- cada API Key pertencerá a uma conta e poderá ser revogada independentemente;
- rate limiting e quotas poderão ser aplicados por conta, por chave ou por combinação de critérios;
- o registro de consumo deverá identificar a conta e, quando útil, a API Key que originou a requisição;
- a cobrança poderá evoluir para planos mensais, créditos pré-pagos ou valores por unidade consumida;
- o módulo de billing deverá permanecer separado da autenticação e da validação das credenciais.

A autenticação não deverá codificar regras específicas de planos ou pagamentos dentro da API Key. A credencial identifica a conta; os módulos de autorização, consumo e faturamento decidirão posteriormente o que aquela conta pode utilizar e como será cobrada.

## 8. Escopo da primeira versão

**Implementar agora:**

- modelo de usuário integrado ao Django;
- modelo `Account`;
- modelo `APIKey`;
- cadastro público de usuário, conta e primeira API Key;
- autenticação dos usuários por JWT nos endpoints administrativos, com emissão e renovação de tokens;
- geração segura e armazenamento apenas do hash das API Keys;
- autenticação das requisições via Django REST Framework;
- listagem de metadados e revogação de chaves, protegidas por JWT e autorização apropriada sobre a conta;
- uso de transações atômicas nas operações que envolvam múltiplas gravações relacionadas;
- políticas explícitas de acesso para endpoints protegidos e de infraestrutura.

**Deixar para etapas futuras:**

- painel de gerenciamento de conta e credenciais;
- membership, papéis e permissões para equipes;
- rate limiting e quotas comerciais;
- usage metering e relatórios de consumo;
- planos, assinaturas, faturas e pagamentos;
- integração com provedor de pagamentos.

## 9. Decisão consolidada

A versão inicial adotará **API Key para autenticar aplicações consumidoras** e **JWT para autenticar usuários nos endpoints administrativos**, com as entidades separadas em `User`, `Account` e `APIKey`. O Django gerenciará os usuários e suas credenciais; o JWT será o mecanismo de autenticação das requisições administrativas.

O cadastro público criará o usuário, sua conta consumidora e a primeira credencial em uma única operação transacional. Os usuários obterão JWT usando suas credenciais gerenciadas pelo Django; as chaves adicionais serão gerenciadas por endpoints próprios, protegidos por JWT e autorização adequada sobre a conta. O faturamento futuro será vinculado à `Account`, mantendo autenticação, autorização, contabilização de consumo e pagamentos como responsabilidades distintas.

Essa estrutura permite evoluir o produto para uma API comercial sem precisar substituir o mecanismo de autenticação quando forem introduzidos pagamentos e cobrança por requisição.
