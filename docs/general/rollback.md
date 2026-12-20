# Estratégia de Rollback

## 1. Contexto da infraestrutura

Arquitetura considerada:

- **Aplicação:** Django + Django REST Framework
- **Servidor WSGI:** Gunicorn
- **Containerização:** Docker
- **Hospedagem:** Render
- **Banco de dados:** PostgreSQL
- **CI/CD:** GitHub Actions + Poetry
- **Fluxo de branches:** `feature/*` → `develop` → `master`
- **Produção:** vinculada à branch `master`

## 2. Objetivo

Definir um procedimento simples e operacional para recuperar a aplicação após uma implantação problemática, reduzindo o tempo de indisponibilidade e evitando que a recuperação da aplicação cause inconsistências no banco de dados.

A estratégia contempla duas camadas:

1. Rollback da aplicação.
2. Recuperação e compatibilidade do banco de dados.

## 3. Rollback da aplicação

O Render mantém o histórico de deployments do serviço, permitindo selecionar uma versão anterior da aplicação.

### Procedimento

1. Identificar o deployment que introduziu o problema.
2. Acessar o histórico de deployments do serviço no Render.
3. Selecionar um deployment anterior conhecido como saudável.
4. Executar o rollback.
5. Verificar se a aplicação voltou a responder corretamente.
6. Investigar e corrigir o problema no código, em `develop`.
7. Abrir um PR de `develop` para `master` após a correção e validação.

### Cuidados

- O rollback do deployment não corrige o código-fonte no repositório.
- Verificar o estado do deploy automático após o rollback: o comportamento pode depender da configuração e do fluxo utilizado no Render.
- Registrar o deployment restaurado e o motivo da operação.
- Não considerar o incidente encerrado antes de validar a aplicação.

## 4. Rollback e recuperação do banco de dados

**Rollback da aplicação não significa rollback do banco de dados.**

Uma nova versão pode executar migrations antes de apresentar erros. Nesse cenário, retornar ao deployment anterior não reverte automaticamente as alterações feitas no PostgreSQL.

### Exemplos de alterações

| Tipo de alteração | Estratégia |
| --- | --- |
| Migration aditiva | Geralmente manter a alteração e preservar compatibilidade com versões anteriores. |
| Migration reversível | Avaliar a reversão controlada, considerando os dados afetados. |
| Migration destrutiva | Exigir plano de recuperação e backup validado antes da execução. |

### Estratégia recomendada: Expand and Contract

Adotar mudanças de esquema compatíveis entre versões durante o processo de implantação:

1. **Expand:** adicionar campos, tabelas ou estruturas sem remover as antigas.
2. **Deploy:** publicar código compatível com as estruturas antigas e novas.
3. **Migrate:** migrar os dados necessários de forma controlada.
4. **Contract:** remover estruturas antigas somente em uma implantação posterior, depois de confirmar que não são mais utilizadas.

Essa abordagem reduz o risco de uma reversão de código deixar a aplicação incompatível com o esquema atual do banco.

## 5. Política operacional

| Situação | Ação recomendada |
| --- | --- |
| API indisponível após deployment | Avaliar rollback imediato para o último deployment saudável. |
| Erros 5xx generalizados após deployment | Investigar o impacto e considerar rollback. |
| Erro isolado em endpoint | Avaliar correção direcionada, sem necessariamente reverter toda a aplicação. |
| Migration incompatível | Avaliar compatibilidade, reversão controlada ou recuperação do banco. |
| Vazamento de credenciais | Revogar ou rotacionar as credenciais afetadas e corrigir a configuração. |

A decisão deve considerar o impacto, a extensão do incidente e a possibilidade de perda ou corrupção de dados.

## 6. Checklist de implementação

- [ ] Documentar o procedimento de rollback no Render.
- [ ] Identificar como localizar o último deployment saudável.
- [ ] Documentar as verificações pós-rollback.
- [ ] Definir uma política de compatibilidade de migrations.
- [ ] Definir a política de backup e recuperação do PostgreSQL.
- [ ] Documentar o procedimento de correção e novo deployment.
- [ ] Verificar o comportamento do deploy automático após um rollback.

## 7. Escopo e decisão arquitetural

Para o escopo atual, o rollback manual pelo Render é suficiente, desde que o procedimento seja documentado e testado.

Não é necessário implementar agora um mecanismo próprio de rollback automatizado. A plataforma já oferece recursos de histórico e recuperação de deployments que atendem à necessidade operacional inicial.

O backup e o recovery do PostgreSQL devem ser tratados como mecanismos complementares e distintos do rollback da aplicação. Eles completam a estratégia de recuperação de desastres.

## 8. Observação sobre testes e migrations

Se o pipeline de CI utiliza SQLite enquanto a integração e a produção utilizam PostgreSQL, é necessário ter atenção especial às diferenças entre os mecanismos dos bancos.

As migrations e operações específicas do PostgreSQL devem ser validadas em um ambiente compatível com o banco utilizado em produção, sempre que possível.
