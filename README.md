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
| Idade do personagem | `PlayerInfo.Age`; `PlayerInfoService.UpdateYear()` incrementa a idade quando o ciclo sinaliza um novo ano. | `26` antes do recuo anual |
| Data do jogo | `Cycle.CurrentDate`; `CycleSystem.CycleProcess()` avança a data em um dia por ciclo. | `2032-03-26` antes; save editado para `2031-03-26` |
| Data prevista de morte | `PlayerInfo.AgeDeathTime`; `PlayerInfoService.OnLoad()` carrega o campo e `GetLifeTimeLeft()` calcula o intervalo restante. | `2531-03-26`, alvo de 500 anos-calendário a partir da data atual do save |
| Aniversário | `Cycle.Birthday`; é verificado separadamente do incremento anual da idade. | `2026-10-20` |
| Meses de ciclo | `Cycle.MonthCount`; cresce quando a data passa para outro mês. | `97` antes do recuo anual |
| Maior nível de trabalho aberto | `Work.MaxOpenedLevel`; `WorkService` atualiza esse máximo ao aplicar um trabalho de nível superior. | `37` |
| Trabalho atual | `Work.Id`, resolvido para um `WorkPropertyPrototype`; `WorkDynamic.Level` vem de `WorkPropertyPrototype.Level`. | ID `7_3`; nível exato do protótipo ainda não resolvido. |

**Como o relógio progride:** `GameApi.GetDayDuration()` calcula `Cycle.DayInSeconds / TimeManagement.TimeModifier`. `GameApi.DayDone()` compara o tempo real decorrido desde `_lastCycleTick` com essa duração; quando o dia termina e o ciclo está ativo, `CycleSystem.CycleProcess()` avança a data e emite eventos de dia, mês e ano. Ao detectar ano novo, `GameApi` chama `PlayerInfoService.UpdateYear()`, que soma um à idade.

`TimeManagementService` controla pausa e aceleração: pausa usa multiplicador `0`, velocidade normal usa `1`, e aceleração usa o valor `TimeControlSpeedUpValue` (configuração local observada: `3`). No snapshot lido, `TimeModifier` era `1`. Esse multiplicador é separado de `Cycle.DayInSeconds`.

**Limites da evidência:** a configuração local `GeneralSettings` contém `StartAge = 17`, `MaxAge = 1000` e `TimeControlSpeedUpValue = 3`, mas não contém `Cycle.DayInSeconds`. Assim, a fórmula e a relação entre data/idade estão confirmadas no código; os segundos exatos por dia e o nível do emprego atual ainda dependem de localizar a configuração do ciclo e o protótipo correspondente ao `Work.Id`. No save lido antes do recuo anual, `Age = 26` é idade, não nível de carreira; `MaxOpenedLevel = 37` é o maior nível de trabalho aberto, não necessariamente o nível do emprego atual.

### Efeito de alterar data ou idade isoladamente

Os campos são separados no save, mas as consequências não são completamente independentes:

- **Retroceder `Cycle.CurrentDate`:** muda a data carregada sem atualizar automaticamente `PlayerInfo.Age`, `Cycle.MonthCount`, `Cycle.Birthday` ou `PlayerInfo.AgeDeathTime`. Ao carregar, o sistema redefine os marcadores internos de mês e ano a partir da nova data; ciclos de mês/ano podem disparar novamente ao avançar. Além disso, `PlayerInfoService.GetLifeTimeLeft()` calcula o tempo restante usando `AgeDeathTime - CurrentDate`, então retroceder a data altera o tempo de vida restante derivado.
- **Mudar apenas `PlayerInfo.Age`:** não muda `Cycle.CurrentDate`. A idade alimenta `GrowOldState` e condições como `AgeMoreThenCondition`; `UpdateYear()` volta a incrementá-la no próximo ano do jogo. `AgeDeathTime` e `LifeTimeLeft` são campos/cálculos separados, então mudar a idade não recalcula automaticamente esses valores.
- **Mudar `PlayerInfo.AgeDeathTime`:** altera a data absoluta prevista; `GetLifeTimeLeft()` calcula `GetEffectiveAgeDeathTime() - CurrentDate`, e a data efetiva pode incluir meses extras derivados das melhorias do Life Hub. `UpdateMonth()` recalcula o restante e pode antecipar `AgeDeathTime` quando a saúde está abaixo do limite configurado.

Portanto, é tecnicamente possível editar um único campo, mas isso não garante que o comportamento fique isolado. Um teste deve começar com backup integral e conferir idade, data, mês acumulado, condições de idade e tempo de vida restante após carregar. O ensaio de retrocesso abaixo alterou apenas `Cycle.CurrentDate`.

### Ensaio controlado: retrocesso de um dia

O save foi lido com o jogo fechado. A data `Cycle.CurrentDate` foi alterada de `2031-11-01` para `2031-10-31`; o backup integral é `global_save.txt.pre-date-rollback-1day.20261127-003835.bak`. A validação do JSON confirmou que apenas a string da data mudou. `PlayerInfo.Age = 25`, `Cycle.MonthCount = 92`, `Cycle.Birthday` e `PlayerInfo.AgeDeathTime` permaneceram iguais.

Após reabrir, a interface mostrou `31 OCT 2031` e carregou a tela de retorno offline. Isso confirma que a data recuada foi carregada e que o jogo chegou à interface sem falha visível. A recompensa exibida é derivada; ela também depende do intervalo offline entre sessões, então a diferença entre os dois prints não pode ser atribuída somente à data recuada. Nenhuma opção de recompensa foi acionada.

Em uma gravação posterior, com o jogo novamente ativo, `Cycle.CurrentDate` estava em `2031-11-06`, `MonthCount` em `93` e a idade continuava `25`. O contador de meses passou de 92 para 93 ao cruzar para novembro; o ciclo retomou e a idade não mudou porque o calendário ainda não cruzou outro ano. Entre a criação do backup e essa gravação transcorreram cerca de 108 segundos e seis dias do jogo, mas esse intervalo não foi uma medição controlada do tempo ativo; por isso, não confirma nem refuta sozinho a hipótese de um segundo por dia.

| Antes | Depois |
|---|---|
| ![Tela antes do recuo: 1 Nov 2031](./assets/idle-guy-tempo-antes-2031-11-01.jpg) | ![Tela depois do recuo: 31 Oct 2031](./assets/idle-guy-tempo-depois-2031-10-31.jpg) |

O ensaio valida a alteração isolada no arquivo e a data exibida após carregar. Não demonstra que todos os sistemas derivados de calendário permaneçam inalterados; os ciclos de mês/ano e cálculos ligados a `CurrentDate` continuam podendo reagir ao novo valor.

### Ensaio controlado: retrocesso de um ano

No save mais recente, lido com o jogo fechado, `Cycle.CurrentDate` estava em `2032-03-26`. Para este ensaio, a data foi recuada exatamente um ano, para `2031-03-26`. O backup integral é `global_save.txt.pre-date-rollback-1year.20261127-004729.bak`. A validação confirmou que só o valor de `Cycle.CurrentDate` mudou; `PlayerInfo.Age = 26`, `Cycle.MonthCount = 97`, `Cycle.Birthday`, `PlayerInfo.AgeDeathTime`, `Work.MaxOpenedLevel = 37` e `Work.Id = 7_3` foram preservados. A alteração foi validada no arquivo, sem reabrir o jogo nem capturar imagens; portanto, o carregamento e as reações em runtime ainda não foram verificados.

### Ensaio controlado: 500 anos de vida restante

Com o jogo fechado, o save indicava `Cycle.CurrentDate = 2031-03-26` e `PlayerInfo.AgeDeathTime = 3009-10-13T21:52:55.7216015-03:00`. A cópia de segurança é `global_save.txt.pre-life-expectancy-500y.20261127-011543.bak`. O teste alterou somente `PlayerInfo.AgeDeathTime`, para `2531-03-26T00:00:00-03:00`, exatamente 500 anos-calendário após `CurrentDate`. `PlayerInfo.Age = 26`, `Cycle.MonthCount = 97` e a data do jogo permaneceram iguais. `Life.PurchasedUpgrades` estava vazio; pelo cálculo estático em `LifeService`, não havia bônus de meses de vida vindo de upgrades comprados.

Para o teste de carregamento, `Idle Guy.exe` foi iniciado diretamente e encerrado normalmente após cerca de 25 segundos; não foram capturadas imagens. `Player.log` confirmou que a inicialização Unity carregou `data.unity3d` e encerrou o sistema de entrada sem falha fatal registrada. Como a execução direta não obteve usuário EOS e `SteamAPI_Init()` falhou, não foi possível confirmar a estimativa exibida na interface. Após o encerramento, o save ainda continha a data prevista de 2531, com idade 26, data do jogo 2031-03-26 e `MonthCount` 97. Portanto, o teste confirma persistência do campo no arquivo e carregamento inicial da aplicação, mas a confirmação visual dentro da sessão iniciada pela Epic continua pendente.

### Progressão de trabalho e ganhos

A inspeção estática do `Assembly-CSharp.dll` confirmou que `WorkDynamic.Level` vem do nível do protótipo associado ao trabalho atual, enquanto `Work.MaxOpenedLevel` registra o maior nível de trabalho desbloqueado. `WorkService.GetNextPrototypes()` procura protótipos do nível atual mais um e filtra os que ainda não satisfazem os gatilhos exigidos. Portanto, o ID atual `7_3` e o máximo aberto `37`, sozinhos, não revelam o nível exato nem qual requisito impede o próximo emprego.

Durante o trabalho ativo, `WorkHub.Update(seconds)` acumula experiência de trabalho usando o tempo decorrido e o modificador `WorkExpBoost`, limitado de 1 a 100; depois chama `WorkService.IncreaseWorkExperience()`. Para o período offline, `WorkHub.ApplyOfflineTime(interval)` calcula experiência como `interval × OfflineWorkExpK`; a configuração local identificada para `OfflineWorkExpK` é `0.2`. A renda offline do trabalho usa o salário atual multiplicado pelas horas offline. O salário, por sua vez, considera modificadores e bônus do trabalho, relacionamentos e melhorias. Esses caminhos foram confirmados estaticamente; não alterei experiência, emprego ou salário neste ensaio.

### Habilidades: força e QI

Antes do ensaio das demais habilidades, `Skills.Skills` continha 12 entradas com ID, status, nível, boost e progresso. `strength` e `iq` já estavam no **nível 50** pelo teste anterior; as outras dez tinham níveis entre 11 e 31. `Progress` indica uma habilidade ativa e `Paused`, uma parada.

`SkillService.OnLoad()` combina cada `Id` salvo com o protótipo da habilidade e restaura nível, valor de progresso, status e boost. `SkillService.OnSave()` persiste esses dados. Enquanto a habilidade está em `Progress`, `SkillHub.Update(dt)` chama a progressão. A experiência usa `dt × boost × modificador de experiência × (1 + melhoria de experiência / 100)`, com boost e modificador limitados a 1–100. O limiar por nível vem de `GeneralSettings.SkillExpTargets`; o código seleciona o índice correspondente ao nível e sinaliza a subida quando o valor acumulado alcança esse alvo.

O método `SkillService.SetLevel(skill, level)` aceita níveis não negativos, zera o progresso acumulado e recalcula o alvo; quando a habilidade já está desbloqueada, preserva o status e o boost. `GetTarget()` limita o índice ao intervalo da lista, então o código não confirma que 50 seja o limite de design do jogo; o alvo configurado ainda precisa ser conferido.

#### Ensaio controlado: todas as 12 habilidades no nível 50

| Habilidade | ID salvo | Antes | Depois |
|---|---|---:|---:|
| Força | `strength` | 50 | 50 |
| QI | `iq` | 50 | 50 |
| Carisma | `charisma` | 31 | 50 |
| Atração | `attractiveness` | 30 | 50 |
| Sorte | `luck` | 30 | 50 |
| Resistência | `endurance` | 30 | 50 |
| Resistência ao estresse | `stress` | 30 | 50 |
| Criatividade | `creation` | 30 | 50 |
| Ambição | `ambition` | 30 | 50 |
| Determinação | `determination` | 12 | 50 |
| Empatia | `empathy` | 11 | 50 |
| Liderança | `leadership` | 28 | 50 |

Com o jogo fechado, criei o backup `global_save.txt.pre-all-skills-level-50.20261127-014014.bak`. As dez habilidades restantes passaram para nível 50 e tiveram o progresso parcial (`Value`) zerado, acompanhando `SkillService.SetLevel()`. As duas já no nível 50 permaneceram iguais. Status e `BoostLevel = 3` foram preservados, inclusive `Paused` em determinação e empatia. A comparação validou alterações somente em `Level` e `Value` das dez entradas; a contagem continuou em 12.

Depois abri o jogo pela Epic, fechei a tela de retorno sem escolher recompensa e conferi o painel Habilidades. A interface exibiu Força, QI, Carisma, Atração e Sorte no nível 50; após fechar o jogo, o save confirmou as 12 habilidades no nível 50. **Não há teto de 50 confirmado:** `SetLevel()` aceita valores não negativos e `GetTarget()` limita o índice à última posição da tabela de experiência. Na tela, as habilidades visíveis no nível 50 ainda exibiam tempo até o próximo alvo.

| Antes | Depois |
|---|---|
| ![Habilidades antes: força e QI em 50; demais níveis visíveis no topo](./assets/idle-guy-skills-before-upper.jpg) | ![Habilidades depois: habilidades visíveis no nível 50](./assets/idle-guy-skills-after-upper.jpg) |

Captura complementar do painel antes da alteração, mostrando habilidades do meio da lista: ![Habilidades antes: sorte, resistência, estresse, criatividade e ambição](./assets/idle-guy-skills-before-lower.jpg)

O modelo `SkillPrototype` contém nome, descrição, chave, custo, estrelas e requisitos, mas não um campo explícito de efeito numérico. Sabemos como as habilidades progridem e como o save registra seus níveis, mas ainda falta rastrear onde os IDs `strength` e `iq` são consumidos para afetar requisitos, atributos ou outras mecânicas. Os valores exatos de `SkillExpTargets` também dependem de extrair a configuração correspondente do catálogo Unity.

## 🧰 Ferramentas praticadas

| Ferramenta / conceito | Uso no estudo |
|---|---|
| **REA MCP** | Inspeção seletiva de assemblies gerenciadas e navegação de evidências |
| **VS Code** | Configuração do cliente MCP, leitura de logs e instruções para um agente especializado |
| **Node.js/npm e `npx`** | Execução do assistente de configuração do REA |
| **.NET SDK e ILSpy CLI (`ilspycmd`)** | Listagem de tipos e leitura de código C# reconstruído da DLL |
| **Python e UnityPy** | Leitura direcionada de TextAssets e objetos de configuração em bundles Unity/Addressables |
| **SHA-256, MVID e cobertura** | Identificação do artefato e controle do escopo da análise |

## 🧪 Experimentos e próximos passos

- **Experimento concluído — substituir o último transporte por um supercarro original:** a configuração `TextAsset` `Transport` tem 45 protótipos. `EnvironmentScreenService.ProcessNodes()` ordena os itens pelo `SortOrder`; o alvo escolhido é `ID 31`, `SortOrder 32`, chave `transport_stat_modifier_14`. O ícone do menu é um `Sprite` 2D no bundle Addressables `transport_assets_transport_stat_modifier_14_73ef91949d34e090f41aaa1fe7ed5399.bundle`; a entrada anterior é um helicóptero (`transport_stat_modifier_13`, ordem 31). O carro original verde-petróleo e âmbar foi criado sem reproduzir um modelo ou marca específica.

![Conceito original de supercarro em três quartos](./assets/idle-guy-original-supercar-concept.png)

![Versão lateral panorâmica do supercarro para a cena principal](./assets/idle-guy-original-supercar-sideview.png)

Na primeira alteração, o ícone do menu ficou branco: além do tamanho da textura, o `Player.log` revelou um CRC mismatch e o Addressables recusou o bundle. Corrigimos o tamanho/compressão DXT5 e o CRC no catálogo local; a captura enviada depois confirmou o supercarro no card do Jato Executivo.

A imagem grande da cena usava outra variante. O código de `MainScreenService.SwitchTransport()` chama `SetMainTransportSprite()`, que prioriza a chave `transport_stat_modifier_14.steam` quando ela existe. Essa variante estava no bundle `packedassets2_assets_all_e798bae01f43203b56b85e5dafcead57.bundle` e continha o jatinho visto na cena. Aplicamos a arte lateral do supercarro nessa Sprite, usando uma malha de carro já existente no jogo, preservando a dimensão da textura (1728 × 836), o DXT5 e a chave Addressables. O bundle atualizado tem SHA-256 `2a9e5453c8906ba983ade829081dd8f68639e9b2ed5d6a320a58f86c0f9e67a0`; o CRC da entrada no catálogo da cópia de teste foi atualizado de `c6224689` para `a10bf93c`. Os bundles e catálogo anteriores têm backups fora do repositório. A instalação da Epic e o save não foram alterados por esta etapa.

**Validação visual confirmada em 27/11/2026:** após reabrir a cópia de teste, o supercarro apareceu no card do Jato Executivo e no lugar do jatinho na cena principal. Os prints abaixo registram os dois resultados. O teste alterou somente bundles e o catálogo de Addressables na cópia isolada. Ainda falta comparar o save antes/depois da sessão para registrar a integridade do progresso. Não distribuir bundles ou assets extraídos do jogo.

![Supercarro no card do Jato Executivo, na aba Transporte](./assets/idle-guy-supercar-menu.png)

![Supercarro substituindo o jatinho na cena principal](./assets/idle-guy-supercar-scene.png)

- **Próximo experimento — jogo instalado pelo Google Play Games:** o usuário informou que tem outro jogo em mente. O título e o alvo específico ainda serão identificados antes de iniciar a análise, pois a plataforma e o formato do pacote podem mudar o caminho de inspeção.
- Resolver o nível do trabalho atual e os requisitos do próximo emprego cruzando `Work.Id` com os protótipos correspondentes.
- Rastrear consumidores dos IDs `strength` e `iq` para identificar efeitos e requisitos no jogo.
- Obter `GeneralSettings.SkillExpTargets` para confirmar o teto planejado e o custo de experiência por nível.
- Localizar o valor configurado de `Cycle.DayInSeconds` para calcular segundos reais por dia do jogo.
- Validar a estimativa de 500 anos na interface ao abrir o jogo pela Epic e conferir se eventos de saúde ou Life Hub recalculam `AgeDeathTime`.
- Verificar se idade ou calendário afetam salário, empregos ou progresso por caminhos indiretos.
- Registrar novas descobertas e evidências nas próximas semanas.

---

<sub>Diário de aprendizagem sobre REA, MCP e análise estática de software.</sub>
