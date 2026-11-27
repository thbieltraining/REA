# 🔬 REA + MCP — diário de aprendizagem

> Um registro prático de engenharia reversa estática: integração do **Reverse Engineer Anything (REA)** com **MCP**, análise seletiva de um jogo Unity autorizado e aprendizados semanais.

![REA](https://img.shields.io/badge/REA-Reverse%20Engineer%20Anything-6c5ce7?style=for-the-badge)
![MCP](https://img.shields.io/badge/MCP-Model%20Context%20Protocol-0984e3?style=for-the-badge)
![Análise](https://img.shields.io/badge/análise-estática-00b894?style=for-the-badge)

![Banner REA](./assets/rea-banner.png)

## 🧭 Neste diário

- [Sobre o projeto](#-sobre-o-projeto)
- [Objetivo e escopo](#-objetivo-e-escopo)
- [Atividade do repositório](#-atividade-do-repositório)
- [Semana 1 — REA, MCP e VS Code](#-semana-1--rea-mcp-e-vs-code)
- [Semana 2 — Unity, DLL e análise direcionada](#-semana-2--unity-dll-e-análise-direcionada)
- [Ferramentas praticadas](#-ferramentas-praticadas)
- [Próximos passos](#-próximos-passos)

## 🧩 Sobre o projeto

**REA** (*Reverse Engineer Anything*) reúne ferramentas que ajudam agentes de IA a investigar aplicações, binários e assemblies .NET, inclusive quando o código-fonte original não está disponível. As conclusões devem estar apoiadas em evidências, com seus limites claramente descritos. [Conheça o projeto REA](https://github.com/morluto/rea).

**MCP** (*Model Context Protocol*) conecta o agente a ferramentas especializadas. Neste projeto, o servidor MCP do REA foi configurado no VS Code para permitir análises direcionadas.

## 🎯 Objetivo e escopo

Documentar a integração do REA via MCP no VS Code e o uso de análise estática para entender sistemas de um jogo Unity autorizado. O estudo serve como referência de engenharia para criar mecânicas originais em um projeto próprio no Roblox Studio.

> **Escopo:** a DLL e os dados Unity foram analisados estaticamente. O jogo também foi aberto para observações e ensaios educativos no save local serializado, sempre com backup anterior. A DLL e os dados instalados não foram modificados. Os ensaios de save não alteram diretamente a memória RAM e não testam sincronização de nuvem/servidor.

## 📈 Atividade do repositório

O gráfico abaixo resume os commits dos últimos 30 dias e os autores encontrados no histórico Git local. Para atualizar a imagem depois de novos commits, execute `python scripts/generate_commit_chart.py` e envie a atualização de `assets/commit-activity.svg` junto com o README.

![Gráfico de atividade e commits por autor](./assets/commit-activity.svg)

## 📅 Semana 1 — REA, MCP e VS Code

### O que foi feito

- Clonado e aberto o projeto REA no VS Code.
- Configurado o servidor para o cliente VS Code com `rea-agents setup` e reiniciado o editor.
- Confirmado nos logs que o servidor iniciou e anunciou **170 ferramentas**.
- Criado `.github/agents/REA.agent.md` com orientações para escolher ferramentas compatíveis, fazer consultas seletivas, citar evidências e explicitar limites.

### Aprendizados

- Uma extensão MCP e um servidor MCP são componentes diferentes; instalar uma extensão não configura automaticamente o servidor desejado.
- O agente precisa conhecer o alvo e a pergunta antes de escolher ferramentas. Consultas amplas podem custar mais ou exceder limites do analisador.
- Uma análise clara separa **evidência observada**, **inferência** e **informação ainda desconhecida**.

## 🕹️ Semana 2 — Unity, DLL e análise direcionada

### Identificação do alvo

- Localizada a instalação autorizada de **Idle Guy** e a pasta `Idle Guy_Data`.
- Identificados `Assembly-CSharp.dll` e `data.unity3d` como artefatos relevantes para análise estática.
- Registrados o SHA-256 e o MVID da DLL para vincular as conclusões ao mesmo artefato.

### Inspeção da DLL gerenciada

- Uma consulta ampla do REA atingiu um limite de representação de metadados; a análise foi restringida a tipos exatos.
- O REA identificou uma assembly Unity/Mono gerenciada e permitiu inspecionar tipos, métodos, campos, chamadas e acessos selecionados.
- Uma seleção posterior de dez tipos ligados ao teto offline e às fontes de renda teve cobertura completa: 74 campos, 131 métodos, 857 arestas de chamada e 1.241 acessos a campos.
- Para listar e descompilar tipos C#, foi usado `ilspycmd`. A versão mais recente não era compatível com o .NET SDK 6 instalado; foi usada a versão compatível **ILSpy CLI 8.2.0.7535**.
- A inspeção direcionada encontrou componentes de ganhos offline, renda, trabalho, negócios, imóveis, ações, ciclo de vida e melhorias.

### Inspeção seletiva dos dados Unity

- Como o REA não disponibilizou um leitor de Unity AssetBundle/TextAsset nesta sessão, o **UnityPy** foi configurado em um ambiente Python.
- O UnityPy reconheceu `data.unity3d` como **Unity 6000.4.11f1** e enumerou 44.891 objetos. A busca foi limitada ao TextAsset `GeneralSettings` (`path_id 599`), sem exportar o bundle inteiro.
- Para localizar a configuração de hard upgrades, o código revelou o endereço `HardUpgradeConfig`; o UnityPy então leu somente esse objeto no bundle Addressables `configs_assets_all_d047595194e17595fc74a8595ef508db.bundle` (`path_id 6232024465751705134`).

| Parâmetro | Valor observado | Leitura inicial |
|---|---:|---|
| `MaxOfflineTime` | `86400` | Limite de 24 horas |
| `MinOfflineTime` | `180` | Mínimo de 3 minutos |
| `MaximalOfflineReward` | `1000000` | Teto-base da recompensa |
| `OfflineRewardK` | `[0.6, 0.6, 0.55, 0.08]` | Coeficientes por fonte de renda |

### Modelo de ganhos offline reconstruído

`GenerateOfflineResult` chama os provedores nesta ordem e aplica o coeficiente correspondente: trabalho (`K[0]`), negócios (`K[1]`), imóveis (`K[2]`) e ações (`K[3]`). Cada fonte calcula sua parte e arredonda para cima; o resultado de trabalho também é limitado a zero como mínimo. Depois, o jogo soma as fontes e ajustes de eventos, aplica o teto e arredonda. A opção de anúncio oferece o dobro do valor limitado. A recompensa da poupança é calculada separadamente.

```text
teto efetivo = MaximalOfflineReward + valor atual de AdditionalOfflineCap
```

`AdditionalOfflineCap` é uma melhoria com níveis, e seu nível é persistido. O REA rastreou o fluxo: `HardUpgradeService` lê `HardUpgradeConfig.Upgrades`, restaura o nível salvo em `PersistentData.HardUpgrade.Upgrades` e recalcula o valor do protótipo; ao subir de nível, incrementa o nível e calcula o valor novamente.

O código de `OfflineService` consulta o slot `15` do conjunto de melhorias. A enumeração `HardUpgradeType`, conferida com `ilspycmd`, associa o valor `15` a `AdditionalOfflineCap`. Assim, a regra do teto fica confirmada: o valor-base do TextAsset é somado ao valor atual dessa melhoria.

`HardUpgradePrototype.GetValue` busca o valor em `Values` pelo índice do nível; níveis negativos retornam zero e, se o nível ultrapassar o tamanho da lista, o código usa o último valor disponível. A rotina de carregar e melhorar converte o nível salvo em índice usando `level - 1`, então o primeiro nível consulta `Values[0]`.

O objeto Addressables `HardUpgradeConfig` contém a entrada `Type: 15`, `Key: Clock`, `Title: upgrade_additional_offline_cap`, `MaxLevel: 5`, com os seguintes valores por nível:

| Nível | Acréscimo ao teto | Teto efetivo com base de 1.000.000 | Custo configurado |
|---:|---:|---:|---:|
| 0 | — | 1.000.000 | — |
| 1 | 1.000.000 | 2.000.000 | 3 gemas |
| 2 | 10.000.000 | 11.000.000 | 6 gemas |
| 3 | 100.000.000 | 101.000.000 | 12 gemas |
| 4 | 1.000.000.000 | 1.001.000.000 | 18 gemas |
| 5 | 10.000.000.000 | 10.001.000.000 | 24 gemas |

O código de compra envia o custo desse upgrade ao fluxo de gasto de gemas. Os tetos efetivos da tabela são calculados somando o valor-base (`MaximalOfflineReward`) ao valor de `Values` daquele nível.

O ciclo de vida salva intervalos offline locais e de servidor. Quando ambos existem, o método analisado retorna o menor intervalo; esse intervalo alimenta os cálculos por fonte descritos abaixo.

### Renda offline por fonte

| Fonte | Renda-base e tempo usados no cálculo offline | Coeficiente | Modificadores identificados |
|---|---|---:|---|
| Trabalho | Salário atual × tempo em horas | `K[0]` | O salário pode refletir modificadores de trabalho, premium, relação, hard upgrade e tier. Sem trabalho ativo, o provedor retorna zero. |
| Negócios | `AutoIncome` × tempo em horas | `K[1]` | Nível, tier, protótipo e modificadores formam a renda-base. Um gerente global ativo e encontrado aplica `OfflineEfficiency`. |
| Imóveis | `IncomePerMinute` × tempo em horas | `K[2]` | Imóveis comprados, premium, hard upgrade de imóveis e modificador de renda de investimento alteram a taxa-base. |
| Ações | `IncomePerMinute` × tempo em minutos | `K[3]` | Quantidade de ações, multiplicador de renda, hard upgrade de ações e modificador de renda de investimento alteram a taxa-base. |

**Diferença de unidade a verificar:** o provedor de imóveis multiplica um campo chamado `IncomePerMinute` por horas, enquanto o provedor de ações multiplica `IncomePerMinute` por minutos. O relatório registra as operações encontradas no código, sem presumir qual conversão seria pretendida.

**Verificação cruzada:** o resumo do REA sugeriu que negócios sem gerente ativo poderiam render zero. A descompilação com ILSpy mostrou que o método calcula `AutoIncome × horas` primeiro e retorna esse valor-base se não houver gerente ativo resolvido; `OfflineEfficiency` só multiplica o valor quando o gerente é encontrado.

O REA não encontrou referência direta à idade nos métodos selecionados de geração offline e renda-base. Efeitos indiretos por mudanças em salário, nível, estado ou modificadores permanecem em aberto. As fórmulas e referências foram inspecionadas estaticamente; os valores finais dependem do estado do jogador e das configurações carregadas.

### Onde o saldo de dinheiro fica

| Papel | Campo / caminho observado | Significado |
|---|---|---|
| Saldo em memória | `DynamicData.Currency.Money.Value` (`Currency.BaseCurrency.Value`, tipo `double`) | Quantidade atual de dinheiro da carteira durante a sessão. |
| Saldo salvo | `PersistentData.Currency.Currencies[CurrencyType.Money]` | Valor da carteira serializado no save. `CurrencySaveContainer.Currencies` é um dicionário de moedas para valores `double`. |
| Total gasto | `DynamicData.Currency.TotalSpentMoney` / `CurrencySaveContainer.TotalSpentMoney` | Estatística acumulada de gastos; não é o saldo atual. |
| Métricas de renda | `IncomeContainer.Dynamic.Income`, `Spent`, `Profit` e `LastTransaction` | Valores calculados pelo sistema de renda; são distintos da carteira. |

O fluxo normal de saldo passa por `CurrencyService`: `Add` credita, `Spent` verifica se há saldo suficiente e debita, e `Set` atribui um valor. O serviço carrega e salva o saldo pela chave `CurrencyType.Money`. As recompensas offline passam por `RewardHub.ApplyOfflineIncome` → `ApplyMoneyReward` → `CurrencyService.Add`; a renda e o gasto do ciclo também chegam ao serviço de moeda pelas operações de `GameApiIncomeSideEffects`. A descompilação identifica ainda um caminho de concessão durável que altera a moeda dinâmica diretamente; portanto, `CurrencyService` é o fluxo central, mas não o único caminho interno.

### Leitura do saldo salvo

Depois de fechar o jogo normalmente, foi localizado o save da instalação Epic em:

```text
%USERPROFILE%\AppData\LocalLow\Heatherglade\Idle Guy\egssave\global_save.txt
```

O arquivo é Base64. A leitura foi feita em memória, sem criar uma cópia decodificada, e o valor foi extraído do caminho `PersistentData → Currency → Currencies → Money`:

| Observação | Valor |
|---|---:|
| Saldo salvo (`double`) | `6109.066695563495` |
| Parte inteira em hexadecimal | `0x17DD` |
| Bits IEEE 754 do `double` | `0x40B7DD1112F5E000` |
| Interface observada durante a sessão | `6,02k` (arredondado) |

O valor salvo é uma fotografia do momento em que o jogo gravou o arquivo; o saldo em memória continua aumentando enquanto a renda está ativa. A interface arredonda a quantia, por isso o número salvo permite uma leitura mais precisa do que o rótulo `k`.

Uma leitura posterior, após a sessão mostrada nas capturas, encontrou `6117.666696690023` no mesmo campo. O saldo variou porque a renda continuou ativa entre as gravações.

### Registro visual e experimento x10

As capturas registram o saldo arredondado em `6.11k` e a tela de retorno, que oferece `+13` ou `+26` ao escolher a opção x2. A tela é evidência visual; o valor exato vem da leitura do save.

![Saldo exibido como 6.11k](./assets/idle-guy-saldo-6-11k.png)

![Resumo de ganhos offline](./assets/idle-guy-recompensa-offline.png)

Para um teste reversível, o valor `Money` no save foi multiplicado por 10: `6117.666696690023` → `61176.66696690023`. A substituição foi feita no número serializado dentro do Base64; uma cópia de segurança do arquivo original foi criada como `global_save.txt.pre-x10.20261126-221911.bak` na mesma pasta. A validação confirmou que o JSON continua legível e que `Star`, `Ticket` e `Gem` não mudaram. O jogo permaneceu fechado durante a alteração.

Após reabrir o jogo, a interface mostrou `61.2k`, confirmando visualmente que o valor alterado foi carregado. A quantia é arredondada e continuou crescendo durante a sessão; a captura confirma a ordem de grandeza, não um saldo exato posterior à abertura.

![Saldo x10 carregado pelo jogo, exibido como 61.2k](./assets/idle-guy-saldo-x10-confirmado.png)

### Segundo teste educativo: `Money` em 1 milhão e `Gem` em 10 mil

Este teste altera o **save local serializado**, não a memória RAM do processo. Antes da alteração, o arquivo continha `Money = 61199.366967745125` e `Gem = 0.0`; foram gravados `Money = 1000000.0` e `Gem = 10000.0`. O arquivo original foi preservado como `global_save.txt.pre-money1m-gem10k.20261126-222707.bak`, na pasta do save.

Antes da gravação, o jogo estava fechado. A validação confirmou que o Base64 e os JSONs continuam legíveis, que apenas os números de `Money` e `Gem` mudaram e que `Star` e `Ticket` permaneceram iguais. **Conferência após reabrir: pendente.**

Após reabrir, a interface mostrou `1m` e `10k`. A tela principal carregou e o objetivo de emprego nível 4 permaneceu visível; a tela de retorno offline também abriu e apresentou uma recompensa de trabalho. Não foi possível concluir que todas as mecânicas continuam corretas apenas com essas observações.

![Save local carregado: 1m de dinheiro e 10k de diamantes](./assets/idle-guy-teste-money1m-gem10k.png)

O nome `global_save.txt` não basta para concluir que o save seja global ou sincronizado com servidor. Este experimento verifica a aceitação do save local e alguns sinais visuais de progresso; não testa sincronização em nuvem, validação de compras nem todos os sistemas do jogo.

### Terceiro ensaio educativo: valores altos em `Money` e `Gem`

Com o jogo fechado, os valores encontrados no save antes deste ensaio eram `Money = 17222065.373536136` e `Gem = 3446.0`. Ambos foram definidos como `999999999.0`. O backup anterior à alteração é `global_save.txt.pre-money-gem-999999999.20261126-232707.bak`, na pasta local do save.

A validação confirmou que o Base64 e os JSONs continuam legíveis, que apenas os números de `Money` e `Gem` mudaram e que `Star = 70.0` e `Ticket = 0.0` foram preservados. Depois de reabrir, o usuário relatou que o jogo carregou corretamente e que algumas funções voltaram a funcionar; não foi feita captura de tela neste ensaio.

Uma leitura posterior do save, enquanto o jogo estava aberto, encontrou `Money = 666758198.6335753` e `Gem = 999999766.0`. São valores persistidos em um momento posterior, não uma leitura da memória viva nem prova de sincronização externa. O ensaio não permite concluir se valores semelhantes seriam aceitos por serviços externos ou pela nuvem.

### Idade, nível de trabalho e calendário do jogo

O save e o código usam campos distintos para idade, data do jogo e progresso de trabalho:

| Conceito | Campo ou regra identificada | Última observação no save |
|---|---|---|
| Idade do personagem | `PlayerInfo.Age`; `PlayerInfoService.UpdateYear()` incrementa a idade quando o ciclo sinaliza um novo ano. | `24` |
| Data do jogo | `Cycle.CurrentDate`; `CycleSystem.CycleProcess()` avança a data em um dia por ciclo. | `2030-05-29` |
| Aniversário | `Cycle.Birthday`; é verificado separadamente do incremento anual da idade. | `2026-10-20` |
| Meses de ciclo | `Cycle.MonthCount`; cresce quando a data passa para outro mês. | `74` |
| Maior nível de trabalho aberto | `Work.MaxOpenedLevel`; `WorkService` atualiza esse máximo ao aplicar um trabalho de nível superior. | `26` |
| Trabalho atual | `Work.Id`, resolvido para um `WorkPropertyPrototype`; `WorkDynamic.Level` vem de `WorkPropertyPrototype.Level`. | ID `4_5_1_3_1_3`; nível exato do protótipo ainda não resolvido. |

**Como o relógio progride:** `GameApi.GetDayDuration()` calcula `Cycle.DayInSeconds / TimeManagement.TimeModifier`. `GameApi.DayDone()` compara o tempo real decorrido desde `_lastCycleTick` com essa duração; quando o dia termina e o ciclo está ativo, `CycleSystem.CycleProcess()` avança a data e emite eventos de dia, mês e ano. Ao detectar ano novo, `GameApi` chama `PlayerInfoService.UpdateYear()`, que soma um à idade.

`TimeManagementService` controla pausa e aceleração: pausa usa multiplicador `0`, velocidade normal usa `1`, e aceleração usa o valor `TimeControlSpeedUpValue` (configuração local observada: `3`). No snapshot lido, `TimeModifier` era `1`. Esse multiplicador é separado de `Cycle.DayInSeconds`.

**Limites da evidência:** a configuração local `GeneralSettings` contém `StartAge = 17`, `MaxAge = 1000` e `TimeControlSpeedUpValue = 3`, mas não contém `Cycle.DayInSeconds`. Assim, a fórmula e a relação entre data/idade estão confirmadas no código; os segundos exatos por dia e o nível do emprego atual ainda dependem de localizar a configuração do ciclo e o protótipo correspondente ao `Work.Id`. `Age = 24` é idade, não nível de carreira; `MaxOpenedLevel = 26` é o maior nível de trabalho aberto, não necessariamente o nível do emprego atual.

## 🧰 Ferramentas praticadas

| Ferramenta / conceito | Uso no estudo |
|---|---|
| **REA MCP** | Inspeção seletiva de assemblies gerenciadas e navegação de evidências |
| **VS Code** | Configuração do cliente MCP, leitura de logs e instruções para um agente especializado |
| **Node.js/npm e `npx`** | Execução do assistente de configuração do REA |
| **.NET SDK e ILSpy CLI (`ilspycmd`)** | Listagem de tipos e leitura de código C# reconstruído da DLL |
| **Python e UnityPy** | Leitura direcionada de TextAssets e objetos de configuração em bundles Unity/Addressables |
| **SHA-256, MVID e cobertura** | Identificação do artefato e controle do escopo da análise |

## 🧪 Próximos passos

- Resolver o nível do trabalho atual cruzando `Work.Id` com seu `WorkPropertyPrototype`.
- Localizar o valor configurado de `Cycle.DayInSeconds` para calcular segundos reais por dia do jogo.
- Verificar se idade ou calendário afetam salário, empregos ou progresso por caminhos indiretos.
- Registrar novas descobertas e evidências nas próximas semanas.

---

<sub>Diário de aprendizagem sobre REA, MCP e análise estática de software.</sub>
