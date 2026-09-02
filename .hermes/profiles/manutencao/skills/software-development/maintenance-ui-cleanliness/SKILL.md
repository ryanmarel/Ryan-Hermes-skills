---
name: maintenance-ui-cleanliness
description: Refinar interfaces de sistemas operacionais de manutenção, PCM, oficina, equipamentos e dashboards administrativos para remover aparência genérica de IA ou template SaaS sem prejudicar densidade, legibilidade e fluxo de trabalho. Usar ao criar, revisar ou ajustar telas com excesso de cards, arredondamentos, sombras, badges, textos explicativos, títulos repetidos, filtros genéricos, uniformidade artificial ou estados pouco relacionados ao domínio industrial. Não usar como base isolada para landing pages, campanhas ou interfaces experimentais.
---

# Maintenance UI Cleanliness

Produzir uma interface que pareça projetada a partir do trabalho real de manutenção. Tratar clareza operacional, velocidade de leitura e previsibilidade como critérios de beleza.

## Princípios obrigatórios

- Preservar funcionalidades, dados, identidade visual e regras de negócio existentes.
- Fazer cada elemento justificar sua presença por uma tarefa, decisão ou estado do sistema.
- Preferir estrutura, alinhamento, espaçamento e contraste a enfeites.
- Diferenciar telas pela atividade executada, não por decoração aleatória.
- Usar dados reais disponíveis. Não inventar KPIs, alertas, categorias ou exemplos para preencher espaço.
- Manter consistência global sem forçar todas as telas a terem a mesma composição.
- Evitar transformar sistema operacional em landing page, portfólio ou painel SaaS genérico.

## Fluxo de refinamento

### 1. Entender a operação

Identificar antes de editar:

- usuário principal da tela;
- decisão ou ação mais frequente;
- informação que precisa ser percebida primeiro;
- risco de erro, atraso ou perda de contexto;
- comportamento em desktop e mobile;
- componentes e padrões já consolidados no produto.

Se o repositório tiver dados, componentes ou telas existentes, inspecioná-los antes de propor conteúdo ou estrutura.

### 2. Fazer auditoria visual

Classificar cada bloco como essencial, secundário, contextual ou decorativo. Procurar especificamente:

- cards aninhados ou usados apenas como moldura;
- título repetido no menu, cabeçalho, breadcrumb e conteúdo;
- subtítulo que explica o óbvio;
- badges aplicados a valores normais ou estáticos;
- sombras e bordas competindo entre si;
- botões com o mesmo peso para ações de importâncias diferentes;
- filtros que ocupam mais espaço que o resultado;
- espaçamento excessivo que reduz a quantidade útil de dados;
- componentes genéricos onde o domínio pede um estado próprio.

Não remover em massa. Consolidar primeiro; eliminar apenas o que não ajuda a compreender, decidir ou agir.

### 3. Definir a hierarquia pela tarefa

Organizar a tela em três níveis no máximo:

1. contexto da página e ações principais;
2. conteúdo operacional;
3. detalhes, ajuda e ações secundárias.

Manter uma ação primária evidente por região. Usar ações perigosas ou irreversíveis com distinção sem torná-las visualmente dominantes antes da hora.

### 4. Aplicar linguagem visual disciplinada

#### Superfícies

- Usar o fundo da página como superfície padrão.
- Usar card apenas quando houver agrupamento semântico, seleção, comparação ou interação independente.
- Evitar card dentro de card. Preferir divisores, cabeçalhos de seção ou mudança de espaçamento.
- Manter a maior parte das superfícies sem sombra; reservar sombra para elementos realmente elevados, como menus, gavetas, popovers e diálogos.
- Usar bordas discretas para separar regiões densas.

#### Forma

- Adotar poucos raios de borda e aplicá-los conforme função, não por hábito.
- Evitar pílulas em controles comuns. Reservar formato de pílula para tags, estados compactos ou seleção segmentada.
- Não arredondar tabelas, barras, filtros e todos os botões com o mesmo raio grande.

#### Tipografia e cor

- Respeitar a fonte e as cores institucionais existentes; no contexto CBM, preservar Segoe UI e a paleta definida pelo produto.
- Criar hierarquia principalmente com tamanho, peso e contraste; evitar uma coleção de cores decorativas.
- Usar cor semântica para condição, prioridade, risco e seleção.
- Não depender apenas de cor para comunicar estado.
- Manter rótulos curtos, específicos e próximos do dado ou controle correspondente.

#### Ícones e texto

- Usar ícone quando ele acelerar reconhecimento ou economizar espaço sem gerar ambiguidade.
- Não colocar ícone em todo título, card, campo e botão.
- Evitar slogans, saudações, textos promocionais e instruções permanentes para ações autoexplicativas.
- Exibir ajuda quando necessária, de forma contextual e discreta.

### 5. Tratar componentes operacionais

#### Tabelas e listas

- Priorizar comparação vertical, alinhamento e leitura por varredura.
- Definir larguras por natureza do conteúdo; não distribuir colunas igualmente.
- Manter identificadores e campos críticos visíveis quando houver rolagem horizontal.
- Colocar ações de linha no final e evitar vários botões coloridos por registro.
- Usar densidade confortável para leitura, sem transformar cada linha em card.
- Exibir vazio, carregamento, erro, ausência de permissão e nenhum resultado filtrado como estados distintos.

#### Filtros

- Mostrar primeiro os filtros usados com frequência.
- Agrupar filtros avançados em área expansível, gaveta ou popover quando economizar espaço.
- Exibir filtros ativos e oferecer limpeza previsível.
- Evitar grande card de filtros quando uma barra compacta resolve a tarefa.

#### Formulários

- Agrupar campos por decisão ou etapa real, não por simetria visual.
- Marcar obrigatoriedade e erro junto ao campo.
- Manter ações de salvar e cancelar previsíveis.
- Evitar placeholders como substitutos permanentes de rótulos.
- Em cadastro de equipamento, destacar a identificação e usar seleções oficiais para Tipo, Marca, Modelo e Empresa; filtrar Modelo pela Marca escolhida.
- Se a regra do domínio exigir maiúsculas, aplicar a transformação no campo e também na API; a aparência em maiúsculas não substitui a normalização persistida.
- Comunicar conflito de identificador junto ao formulário, com o campo problemático; não usar mensagem genérica de erro.

#### Dashboards

- Mostrar apenas indicadores que apoiem uma decisão ou acompanhamento definido.
- Dar mais área a exceções, tendências e pendências acionáveis do que a números de vaidade.
- Evitar fileiras uniformes de cards quando tabela, faixa de status ou resumo textual for mais eficiente.
- Não transformar todo valor em badge, gráfico ou bloco colorido.

## Estados próprios de manutenção

Expressar o vocabulário real do produto, por exemplo: aguardando peça, em diagnóstico, liberado, parado, mobilizado, desmobilizado, vencido, programado e em execução. Usar somente estados existentes na regra de negócio.

Para estados relevantes, combinar quando disponível:

- rótulo específico;
- cor semântica;
- data ou tempo na condição;
- responsável ou origem;
- próxima ação possível.

Evitar substituir estados reais por rótulos vagos como `Ativo`, `Pendente` ou `Sucesso` quando o domínio oferecer informação mais precisa.

## Responsividade

- Tratar mobile como reorganização da tarefa, não miniatura do desktop.
- Usar menu lateral em gaveta quando necessário.
- Manter ações principais acessíveis sem cobrir conteúdo.
- Permitir rolagem horizontal em tabelas quando preservar colunas for mais correto que convertê-las em cards.
- Empilhar filtros e campos segundo prioridade e sequência de uso.
- Verificar alvos de toque, quebra de texto, menus, diálogos e teclados móveis.

## Limites antiaparência de IA

Evitar, salvo justificativa funcional clara:

- gradientes decorativos e brilho artificial;
- glassmorphism;
- hero em tela interna;
- ilustrações de preenchimento;
- números gigantes sem contexto;
- excesso de emojis;
- sombras suaves em toda superfície;
- bordas arredondadas exageradas;
- layout simétrico demais para dados assimétricos;
- texto de marketing em fluxo operacional;
- microanimações que atrasem leitura ou ação;
- placeholder fictício apresentado como dado real.

Não interpretar esta lista como ordem para deixar tudo quadrado, cinza ou sem personalidade. A identidade deve vir da marca, do conteúdo, da hierarquia e dos estados do domínio.

## Critérios de aceitação visual do Ryan

- Tratar aparência de template SaaS/IA como defeito de produto, não apenas preferência estética.
- Priorizar sinais do domínio de manutenção: códigos, estados, exceções, filtros e ações reais.
- Em mobile, nunca resolver tabela larga comprimindo colunas. Preservar leitura com rolagem horizontal e largura mínima por conteúdo, especialmente a partir de Tipo, Marca e Modelo.
- Preferir composição funcional e variada entre telas, sem repetir automaticamente o mesmo raio, sombra, card ou distribuição simétrica.
- Se o usuário apontar que algo está comprimido, verificar larguras renderizadas e o CSS efetivamente carregado antes de declarar correção.

## Revisão anti-template e validação responsiva

- Separar sempre três evidências: compilação/lint, comportamento HTTP/API e aparência renderizada. Build verde ou HTTP 200 não aprova visualmente uma tela.
- Se a revisão visual não tiver screenshot ou DOM de navegador real, declarar a limitação e reportar apenas os achados estruturais confirmados.
- Para tabela larga em mobile, não usar somente `min-width`: definir largura por coluna conforme o conteúdo real, preservar cabeçalho e usar rolagem horizontal. Se o usuário relatar compressão, medir ou inspecionar o CSS efetivamente carregado antes de fazer novo ajuste.
- Para Next.js publicado, validar o modo de execução. Não usar `next dev` como origem pública quando HMR/WebSocket puder interferir no carregamento; construir e servir o frontend em modo produção.
- Para menu mobile em gaveta, validar abertura, fechamento por backdrop/Escape, fechamento ao navegar e devolução do foco ao botão de origem.
- Em relatórios, listar problemas por impacto operacional: leitura/ação, acessibilidade, densidade/template, depois acabamento visual.

## Implementação segura

- Reutilizar componentes e tokens existentes antes de criar variantes.
- Centralizar ajustes recorrentes em tokens, estilos ou componentes compartilhados quando isso não alterar telas fora do escopo.
- Evitar reescrita ampla quando uma correção localizada resolve o problema.
- Preservar acessibilidade, foco, teclado, contraste, ordenação, filtros e comportamento de formulários.
- Não esconder ações ou dados necessários apenas para obter uma captura mais limpa.

## Validação visual

Depois de implementar, ler [references/visual-review-checklist.md](references/visual-review-checklist.md) e validar a tela em largura desktop e mobile. Corrigir problemas observados antes de concluir.

Descrever no encerramento:

- o que foi simplificado;
- qual hierarquia operacional passou a guiar a tela;
- quais comportamentos e dados foram preservados;
- quais limitações permaneceram por falta de dado, regra ou contexto.
