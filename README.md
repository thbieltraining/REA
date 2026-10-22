# 🔬 REA + MCP — diário de aprendizagem

> Um registro prático de engenharia reversa estática: integração do **Reverse Engineer Anything (REA)** com **MCP**, análise seletiva de um jogo Unity autorizado e aprendizados semanais.

![REA](https://img.shields.io/badge/REA-Reverse%20Engineer%20Anything-6c5ce7?style=for-the-badge)
![MCP](https://img.shields.io/badge/MCP-Model%20Context%20Protocol-0984e3?style=for-the-badge)
![Análise](https://img.shields.io/badge/análise-estática-00b894?style=for-the-badge)

## 🧭 Neste diário

- [Sobre o projeto](#-sobre-o-projeto)
- [Objetivo e escopo](#-objetivo-e-escopo)
- [Semana 1 — REA, MCP e VS Code](#-semana-1--rea-mcp-e-vs-code)
- [Semana 2 — Unity, DLL e análise direcionada](#-semana-2--unity-dll-e-análise-direcionada)
- [Ferramentas praticadas](#-ferramentas-praticadas)
- [Próximos passos](#-próximos-passos)

## 🧩 Sobre o projeto

**REA** (*Reverse Engineer Anything*) reúne ferramentas que ajudam agentes de IA a investigar aplicações, binários e assemblies .NET, inclusive quando o código-fonte original não está disponível. As conclusões devem estar apoiadas em evidências, com seus limites claramente descritos. [Conheça o projeto REA](https://github.com/morluto/rea).

**MCP** (*Model Context Protocol*) conecta o agente a ferramentas especializadas. Neste projeto, o servidor MCP do REA foi configurado no VS Code para permitir análises direcionadas.

## 🎯 Objetivo e escopo

Documentar a integração do REA via MCP no VS Code e o uso de análise estática para entender sistemas de um jogo Unity autorizado. O estudo serve como referência de engenharia para criar mecânicas originais em um projeto próprio no Roblox Studio.

> **Escopo:** o jogo não foi executado. A DLL, os saves e os dados instalados não foram modificados. As conclusões descrevem parâmetros observados e caminhos de código analisados; não substituem testes de comportamento em runtime.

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
- Para listar e descompilar tipos C#, foi usado `ilspycmd`. A versão mais recente não era compatível com o .NET SDK 6 instalado; foi usada a versão compatível **ILSpy CLI 8.2.0.7535**.
- A inspeção direcionada encontrou componentes de ganhos offline, renda, trabalho, negócios, imóveis, ações, ciclo de vida e melhorias.

### Inspeção seletiva dos dados Unity

- Como o REA não disponibilizou um leitor de Unity AssetBundle/TextAsset nesta sessão, o **UnityPy** foi configurado em um ambiente Python.
- O UnityPy reconheceu `data.unity3d` como **Unity 6000.4.11f1** e enumerou 44.891 objetos. A busca foi limitada ao TextAsset `GeneralSettings` (`path_id 599`), sem exportar o bundle inteiro.

| Parâmetro | Valor observado | Leitura inicial |
|---|---:|---|
| `MaxOfflineTime` | `86400` | Limite de 24 horas |
| `MinOfflineTime` | `180` | Mínimo de 3 minutos |
| `MaximalOfflineReward` | `1000000` | Teto-base da recompensa |
| `OfflineRewardK` | `[0.6, 0.6, 0.55, 0.08]` | Coeficientes por fonte de renda |

### Modelo de ganhos offline reconstruído

O código seleciona os coeficientes nesta ordem: trabalho (`0`), negócio (`1`), imóveis (`2`) e ações (`3`). Cada fonte calcula sua parte; o jogo soma os resultados e ajustes de eventos, aplica o teto e arredonda. A opção de anúncio oferece o dobro do valor limitado. A recompensa da poupança é calculada separadamente.

```text
teto efetivo = MaximalOfflineReward + valor atual de AdditionalOfflineCap
```

`AdditionalOfflineCap` é uma melhoria com níveis, e seu nível é persistido. O valor de cada nível vem de uma lista configurada no protótipo da melhoria. **Pendente:** extrair essa lista para confirmar o crescimento exato do teto.

O ciclo de vida salva intervalos offline locais e de servidor. Quando ambos existem, o método analisado retorna o menor intervalo. O cálculo offline não consulta diretamente a idade; possíveis efeitos indiretos da idade sobre salários ou progresso ainda precisam ser investigados.

## 🧰 Ferramentas praticadas

| Ferramenta / conceito | Uso no estudo |
|---|---|
| **REA MCP** | Inspeção seletiva de assemblies gerenciadas e navegação de evidências |
| **VS Code** | Configuração do cliente MCP, leitura de logs e instruções para um agente especializado |
| **Node.js/npm e `npx`** | Execução do assistente de configuração do REA |
| **.NET SDK e ILSpy CLI (`ilspycmd`)** | Listagem de tipos e leitura de código C# reconstruído da DLL |
| **Python e UnityPy** | Leitura direcionada de um TextAsset em um bundle Unity |
| **SHA-256, MVID e cobertura** | Identificação do artefato e controle do escopo da análise |

## 🧪 Próximos passos

- Extrair a lista de valores da melhoria `AdditionalOfflineCap`.
- Investigar se a idade afeta salários ou progresso por caminhos indiretos.
- Registrar novas descobertas e evidências nas próximas semanas.

---

<sub>Diário de aprendizagem sobre REA, MCP e análise estática de software.</sub>
