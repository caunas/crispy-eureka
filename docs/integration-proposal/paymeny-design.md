# Proposta de arquitetura --- Usage Metering e cobrança por requisição válida

## 1. Objetivo

Esta proposta descreve a evolução comercial da API para permitir a
cobrança pelo uso efetivo dos recursos disponibilizados.

O modelo escolhido é **cobrança por requisição válida**: cada chamada
que atender aos critérios de contabilização definidos pelo produto gera
uma unidade de consumo atribuída à conta responsável. Ao final do
período de faturamento, o consumo é consolidado, precificado e
convertido em uma cobrança por meio da integração com o Asaas.

A implementação aproveitará a arquitetura de autenticação existente,
especialmente a relação `User → Account → APIKey`.

A `Account` será a unidade comercial e financeira. As `APIKey`s
identificarão as credenciais técnicas utilizadas pelas integrações e
permitirão rastrear a origem do consumo.

O Asaas será utilizado como provedor de pagamentos. Ele não será
responsável por medir requisições, decidir quais chamadas são faturáveis
ou calcular o consumo da API. Essas responsabilidades permanecerão no
domínio da aplicação.

## 2. Escopo e premissas

### 2.1. Modelo comercial

O produto adotará exclusivamente a **tarifação por requisição válida**,
sem assinatura fixa ou franquia incluída nesta etapa.

-   Cada requisição faturável representa uma unidade de consumo.
-   O preço unitário será definido pela aplicação.
-   O consumo será consolidado por conta e período de faturamento.
-   Ao final do período, a aplicação calculará o valor devido e
    solicitará ao Asaas a criação de uma cobrança.
-   O pagamento será acompanhado por meio dos eventos de Webhook
    disponibilizados pelo Asaas.

O valor unitário, a periodicidade do fechamento, o vencimento e a
política para contas inadimplentes deverão ser definidos como
configurações do produto. Não devem ser codificados diretamente no
mecanismo de autenticação.

### 2.2. Fora do escopo

Não fazem parte desta proposta:

-   Assinaturas com valor fixo recorrente.
-   Franquias de requisições incluídas em planos.
-   Tarifação progressiva ou por categoria de endpoint.
-   Créditos pré-pagos.
-   Rate limiting por plano.
-   Painel financeiro ou portal de autoatendimento.
-   Armazenamento de dados de cartão pela aplicação.

Esses recursos poderão ser avaliados posteriormente, sem alterar o
princípio de que a `Account` é a unidade comercial.

## 3. Responsabilidades dos componentes

  -----------------------------------------------------------------------
  Componente                          Responsabilidade
  ----------------------------------- -----------------------------------
  Authentication                      Validar a API Key e identificar a
                                      `Account` e a chave utilizada.

  Authorization                       Verificar se a conta pode executar
                                      a operação solicitada.

  Usage Metering                      Identificar e registrar as
                                      requisições faturáveis.

  Usage Aggregation                   Consolidar o consumo por conta e
                                      período.

  Billing                             Aplicar o preço unitário e calcular
                                      o valor devido.

  Asaas Integration                   Criar e consultar clientes e
                                      cobranças no provedor.

  Webhook Handler                     Receber e processar alterações de
                                      estado comunicadas pelo Asaas.
  -----------------------------------------------------------------------

Autenticação, autorização, contabilização e cobrança são
responsabilidades relacionadas, mas independentes. A autenticação não
deverá conter regras específicas de preço ou pagamento.

## 4. Identificação da conta consumidora

A API Key continua sendo a credencial apresentada pelo consumidor em
cada chamada. Após sua validação, a aplicação deverá disponibilizar às
camadas seguintes:

-   Identificador da `Account`.
-   Identificador da `APIKey`.
-   Estado da conta e da credencial.
-   Identificador de correlação da requisição, quando disponível.

A cobrança será consolidada por `Account`, e não por usuário ou API Key.

Uma conta poderá possuir diversas chaves para integrações distintas.
Todas contribuirão para o mesmo consumo comercial, mas a origem de cada
chamada continuará rastreável por meio da API Key.

``` text
Account: Clínica Exemplo
│
├── APIKey: Sistema de agendamento
│   └── Requisições faturáveis: 1.200
├── APIKey: Aplicativo mobile
│   └── Requisições faturáveis: 3.400
└── APIKey: Integração externa
    └── Requisições faturáveis: 400

Consumo consolidado da Account: 5.000 requisições
```

## 5. Critério de requisição válida

A expressão **requisição válida** precisa ter uma definição técnica
explícita para que o consumidor compreenda o que será cobrado.

Como regra inicial, será considerada faturável a requisição que:

1.  Chegar a um endpoint de negócio incluído na política de tarifação.
2.  Apresentar uma API Key válida, ativa e não expirada.
3.  Pertencer a uma `Account` habilitada para consumir a API.
4.  Passar pelas verificações de autorização aplicáveis à operação.
5.  Alcançar uma resposta HTTP de sucesso (`2xx`).

Por essa regra, não serão contabilizadas:

-   Requisições sem credencial ou com API Key inválida.
-   Requisições rejeitadas por autenticação ou autorização.
-   Requisições rejeitadas por validação ou regra de negócio, quando
    retornarem `4xx`.
-   Requisições que terminarem em erro de servidor (`5xx`).
-   Endpoints operacionais, como liveness e readiness.
-   Rotas administrativas ou internas explicitamente excluídas da
    tarifação.
-   Redirecionamentos (`3xx`).

A lista de endpoints sujeitos à cobrança deverá ser explícita. Não se
deve presumir que toda rota da aplicação é faturável apenas por estar
protegida por API Key.

### 5.1. Considerações sobre a resposta HTTP

O status HTTP é um critério operacional inicial, não uma definição
universal de sucesso de negócio. Uma operação pode produzir um efeito
persistente e, ainda assim, terminar em erro durante a resposta. Da
mesma forma, uma repetição causada por timeout pode representar uma nova
chamada HTTP para uma operação já executada.

Por isso, a implementação deverá avaliar idempotência e consistência
entre a operação de negócio e o registro de consumo. Quando uma operação
suportar chave de idempotência, as repetições da mesma operação não
deverão produzir cobranças duplicadas.

A política comercial deverá ser documentada publicamente antes de
habilitar cobrança real.

## 6. UsageRecord

### 6.1. Finalidade

`UsageRecord` será a entidade responsável por registrar uma unidade de
consumo faturável.

O registro deverá permitir responder:

-   Qual conta consumiu a API?
-   Qual API Key originou a requisição?
-   Qual operação foi executada?
-   Quando ocorreu o consumo?
-   Qual foi o resultado HTTP?
-   A unidade já foi contabilizada?
-   A qual período de faturamento pertence?

O `UsageRecord` é um registro de consumo, não uma cobrança financeira.
Ele não deverá depender de uma resposta do Asaas para ser criado.

### 6.2. Atributos propostos

  -----------------------------------------------------------------------
  Campo                               Finalidade
  ----------------------------------- -----------------------------------
  `id`                                Identificador interno do registro.

  `account_id`                        Conta responsável pelo consumo.

  `api_key_id`                        Credencial que originou a
                                      requisição.

  `request_id`                        Identificador único da requisição
                                      para rastreabilidade e
                                      deduplicação.

  `method`                            Método HTTP utilizado.

  `endpoint`                          Identificação normalizada da rota,
                                      sem parâmetros sensíveis.

  `response_status`                   Status HTTP final observado.

  `units`                             Quantidade de unidades de consumo;
                                      inicialmente `1`.

  `unit_price`                        Preço unitário aplicado no momento
                                      da contabilização.

  `currency`                          Moeda utilizada no cálculo,
                                      inicialmente BRL.

  `occurred_at`                       Momento em que a requisição
                                      ocorreu.

  `billing_period`                    Período ao qual o consumo será
                                      atribuído.

  `created_at`                        Momento de persistência do
                                      registro.
  -----------------------------------------------------------------------

O preço unitário deve ser preservado no registro ou em uma referência
imutável à versão de preço utilizada. Isso evita que uma alteração
futura de tarifa modifique retroativamente o valor de consumo já
registrado.

Os registros não deverão armazenar API Keys em texto puro, cabeçalhos de
autorização, senhas, payloads completos ou outros dados sensíveis. A
identificação da rota deverá utilizar um padrão normalizado, como
`/api/collaborators/{id}/`, evitando armazenar valores de parâmetros que
possam conter dados pessoais.

### 6.3. Integridade e deduplicação

O `request_id` deverá possuir uma restrição de unicidade adequada ao
escopo definido pela aplicação. A persistência deverá impedir que a
mesma requisição lógica gere mais de um `UsageRecord`.

O identificador poderá ser gerado pela aplicação e propagado entre logs,
processamento e registro de consumo. Cabeçalhos fornecidos pelo cliente
não deverão ser considerados confiáveis sem validação.

A deduplicação de requisições HTTP repetidas exige uma política própria:
um identificador de correlação identifica uma tentativa; uma chave de
idempotência identifica uma operação lógica repetível. Quando houver
suporte a idempotência no endpoint, a mesma operação não deverá ser
faturada novamente apenas porque o consumidor repetiu a chamada.

### 6.4. Momento da contabilização

A contabilização deverá ocorrer após a aplicação conhecer o resultado
final da operação e confirmar que os critérios de faturamento foram
atendidos.

A implementação deverá evitar que uma falha na gravação do `UsageRecord`
produza consumo silenciosamente perdido. Também deverá evitar que uma
falha posterior na resposta HTTP gere duplicidade em uma retentativa.

A estratégia de persistência --- transação no mesmo banco, registro
transacional de saída ou mecanismo assíncrono durável --- deverá ser
escolhida conforme o fluxo de execução e os requisitos de consistência.
Não se deve manter uma transação de banco aberta durante chamadas ao
Asaas.

## 7. Consolidação e cálculo do consumo

O consumo será agregado por `Account` e período de faturamento.

Exemplo ilustrativo:

  API Key                    Requisições válidas
  ------------------------ ---------------------
  Sistema de agendamento                   1.200
  Aplicativo mobile                        3.400
  Integração externa                         400
  **Total da conta**                   **5.000**

Considerando um preço unitário hipotético de R\$ 0,01:

``` text
5.000 requisições × R$ 0,01 = R$ 50,00
```

O cálculo deverá utilizar precisão decimal apropriada para valores
monetários, evitando operações financeiras baseadas em ponto flutuante
binário.

A consolidação deverá possuir um estado que impeça o mesmo período de
ser faturado mais de uma vez. Um período fechado não deverá aceitar
novos registros silenciosamente; eventuais ajustes deverão seguir um
procedimento explícito de correção ou faturamento complementar.

A aplicação deverá preservar a memória de cálculo: quantidade de
unidades, preço aplicado, período e valor total. Essa informação será
útil para auditoria, suporte e contestação de cobranças.

## 8. Integração com o Asaas

### 8.1. Papel do provedor

O Asaas será responsável por registrar o pagador e processar a cobrança.
O sistema local continuará sendo a fonte de verdade para:

-   Quantidade de requisições faturáveis.
-   Preço por unidade.
-   Período de consumo.
-   Valor calculado.
-   Relação entre consumo e conta.

A integração deverá ficar isolada em um módulo ou serviço próprio,
evitando que views, serializers ou componentes de autenticação realizem
chamadas diretamente ao provedor.

### 8.2. Cadastro do cliente

Cada `Account` que participar do faturamento deverá possuir uma
referência ao cliente correspondente no Asaas, por exemplo
`asaas_customer_id`.

O cadastro deverá ser reutilizado em cobranças futuras. A aplicação não
deverá criar um novo cliente no Asaas a cada fechamento de período.

O identificador interno da conta poderá ser enviado no campo
`externalReference` do cadastro para facilitar a conciliação entre os
sistemas.

A documentação do Asaas informa que clientes duplicados podem ser
criados. Portanto, a aplicação deverá persistir e reutilizar o
identificador retornado, além de tratar timeouts e respostas
inconclusivas antes de repetir uma criação.

### 8.3. Criação da cobrança

Após consolidar o período e calcular o valor devido, a aplicação poderá
criar uma cobrança por meio do endpoint de pagamentos do Asaas.

A requisição utiliza, entre outros, os campos:

-   `customer`: identificador do cliente no Asaas.
-   `billingType`: forma de pagamento aceita pelo produto.
-   `value`: valor calculado pela aplicação.
-   `dueDate`: vencimento da cobrança.
-   `description`: descrição do consumo faturado.
-   `externalReference`: identificador interno do fechamento ou da
    fatura.

O `externalReference` deverá apontar para um identificador estável do
faturamento local, permitindo conciliação e investigação de operações.

A criação da cobrança não significa que o pagamento foi realizado. O
estado financeiro deverá ser atualizado a partir das notificações do
Asaas ou de consultas de reconciliação.

### 8.4. Idempotência na criação de cobranças

A aplicação deverá impedir que retentativas de processamento de um mesmo
período criem cobranças duplicadas.

Antes de solicitar uma nova cobrança, deverá verificar se já existe uma
operação de faturamento ou cobrança associada ao período. O
identificador local deverá permanecer estável entre tentativas.

Em caso de timeout ou resposta inconclusiva, a aplicação deverá
consultar ou reconciliar a operação no Asaas antes de enviar uma nova
criação. Não se deve presumir que a ausência de resposta significa
ausência de cobrança.

### 8.5. Credenciais e ambientes

A chave de API do Asaas deverá ser armazenada exclusivamente em variável
de ambiente ou mecanismo de gerenciamento de segredos. Ela é
independente das API Keys emitidas aos consumidores da aplicação.

A integração deverá ser desenvolvida e validada inicialmente no Sandbox
do Asaas. A URL-base de Sandbox é:

`https://api-sandbox.asaas.com/v3`

A URL de produção deverá ser configurada separadamente. Credenciais e
dados de Sandbox não deverão ser misturados com os de produção.

## 9. Webhooks e atualização do pagamento

### 9.1. Fluxo de eventos

O Asaas disponibiliza Webhooks para notificar a aplicação sobre
alterações no ciclo de vida das cobranças.

``` text
Asaas
  |
  | POST Webhook
  v
Endpoint de Webhook
  |
  v
Validação do token de autenticação
  |
  v
Persistência do evento recebido
  |
  v
Verificação de duplicidade
  |
  v
Processamento do evento
  |
  v
Atualização do estado local do pagamento
```

O endpoint deverá responder adequadamente ao recebimento e não deverá
executar processamento demorado de forma síncrona quando isso puder
comprometer a entrega. Uma estratégia de persistência durável seguida de
processamento assíncrono poderá ser adotada.

### 9.2. Segurança

O Webhook deverá validar o cabeçalho `asaas-access-token` contra o
segredo configurado para aquele endpoint.

Esse segredo é específico do Webhook e não deve ser confundido com a
chave de API utilizada pela aplicação para chamar o Asaas ou com as API
Keys dos consumidores.

O segredo deverá ser armazenado com segurança e nunca registrado em
logs.

### 9.3. Idempotência dos eventos

O Asaas pode realizar novas tentativas de entrega. O processamento
deverá ser idempotente.

O identificador único do evento recebido deverá ser persistido com
restrição de unicidade. Se o mesmo evento for entregue novamente, a
aplicação deverá reconhecer a duplicidade e evitar aplicar a mesma
transição financeira mais de uma vez.

A ordem de chegada também deverá ser considerada: o estado local não
pode regredir indevidamente por causa de um evento atrasado. Quando
necessário, a aplicação deverá consultar o estado atual da cobrança no
Asaas antes de aplicar uma transição ambígua.

### 9.4. Estado financeiro local

A aplicação deverá manter uma representação local do pagamento,
associada ao período de consumo faturado e ao identificador da cobrança
no Asaas.

O estado local deverá distinguir, no mínimo, cobrança criada, aguardando
pagamento, recebida/confirmada, vencida, cancelada e estornada, conforme
os eventos e estados efetivamente disponibilizados pelo provedor.

A nomenclatura interna deverá ser normalizada e mapeada explicitamente
para os estados externos do Asaas. Não se deve tratar a criação da
cobrança como confirmação de recebimento.

## 10. Entidades propostas

  -----------------------------------------------------------------------
  Entidade                            Responsabilidade
  ----------------------------------- -----------------------------------
  `Account`                           Unidade comercial proprietária do
                                      consumo.

  `APIKey`                            Credencial técnica que originou a
                                      requisição.

  `UsageRecord`                       Registro individual de uma unidade
                                      faturável.

  `UsagePeriod`                       Consolidação e fechamento do
                                      consumo de uma conta em determinado
                                      período.

  `Payment`                           Representação local da cobrança e
                                      de seu estado no Asaas.

  `WebhookEvent`                      Registro de eventos recebidos para
                                      processamento idempotente.
  -----------------------------------------------------------------------

### 10.1. Relacionamentos conceituais

``` text
Account
  |
  +----< APIKey
  |
  +----< UsageRecord >---- APIKey
  |
  +----< UsagePeriod
              |
              +----< Payment
                         |
                         +----< WebhookEvent
```

O relacionamento entre `UsageRecord` e `APIKey` deve preservar a
rastreabilidade da credencial utilizada. A conta também deverá estar
identificada diretamente no registro de consumo para facilitar
agregações e auditoria, com integridade garantida entre as referências.

A referência ao cliente do Asaas poderá ser armazenada em `Account` ou
em uma entidade de integração associada à conta, conforme a evolução do
domínio. O identificador externo não deve substituir a chave primária
interna.

## 11. Consistência, falhas e auditoria

A integração envolve dois sistemas independentes: o banco de dados da
aplicação e a API do Asaas. Não existe uma transação atômica única que
englobe ambos.

Por isso, o fluxo deverá ser resiliente a falhas parciais:

-   Se a criação da cobrança falhar, o período consolidado deverá
    permanecer disponível para nova tentativa.
-   Se o Asaas criar a cobrança, mas a resposta se perder, a aplicação
    deverá reconciliar a operação antes de repetir a criação.
-   Se um Webhook for entregue mais de uma vez, o evento deverá ser
    processado uma única vez.
-   Se o processamento do Webhook falhar após a persistência, deverá
    existir uma forma de reprocessamento.
-   Se houver divergência entre o estado local e o provedor, deverá
    existir um procedimento de reconciliação.

Logs deverão conter identificadores de correlação, conta, período e
referências externas necessárias à investigação, sem registrar segredos
ou dados sensíveis desnecessários.

## 12. Etapas sugeridas de implementação

1.  **Definição comercial:** formalizar o preço unitário, período de
    faturamento, vencimento e política de inadimplência.
2.  **UsageRecord:** implementar o registro de consumo, critérios de
    requisição válida, deduplicação e testes.
3.  **Consolidação:** agrupar registros por conta e período, calcular
    valores e impedir fechamento duplicado.
4.  **Asaas --- clientes:** cadastrar e relacionar cada conta faturável
    ao respectivo cliente externo.
5.  **Asaas --- cobranças:** criar cobranças a partir dos períodos
    consolidados, com rastreabilidade e proteção contra duplicidade.
6.  **Webhooks:** receber, validar, persistir e processar eventos de
    pagamento de forma idempotente.
7.  **Reconciliação:** tratar timeouts, falhas parciais e divergências
    entre o estado local e o Asaas.
8.  **Ativação comercial:** habilitar a cobrança em produção somente
    após testes no Sandbox e validação dos fluxos de falha.

## 13. Referências oficiais

-   [Asaas --- Introdução ao fluxo de
    cobranças](https://docs.asaas.com/docs/guia-de-cobrancas)
-   [Asaas --- Cadastro de
    clientes](https://docs.asaas.com/docs/criando-um-cliente)
-   [Asaas --- Criar nova
    cobrança](https://docs.asaas.com/reference/criar-nova-cobranca)
-   [Asaas --- Introdução aos
    Webhooks](https://docs.asaas.com/docs/about-webhooks)
-   [Asaas --- Criar Webhook pela
    API](https://docs.asaas.com/docs/criar-novo-webhook-pela-api)
-   [Asaas --- FAQ de
    Webhooks](https://docs.asaas.com/docs/faq-de-webhooks)

------------------------------------------------------------------------

## Decisão consolidada

A evolução comercial da API adotará **cobrança por requisição válida**,
com contabilização local por meio de `UsageRecord`. Cada registro
identificará a conta, a API Key, a operação, o resultado e o período de
consumo.

O consumo será consolidado por `Account`, precificado pela aplicação e
convertido em cobrança no Asaas ao final do período definido. O Asaas
será responsável pelo processamento financeiro e pela comunicação dos
eventos de pagamento; a aplicação continuará responsável pela medição,
cálculo, integridade e rastreabilidade do consumo.

A autenticação por API Key permanecerá independente do mecanismo de
faturamento. Essa separação permite monetizar a API sem acoplar a
validação das credenciais ao provedor de pagamentos.
