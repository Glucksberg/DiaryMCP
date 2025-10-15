# DiaryMCP v2 (WIP)

Ramo `v2`: reconstrução completa do DiaryMCP a partir do zero.

- Plano e escopo: veja `docs/v2.md`.
- Objetivo: reestruturar arquitetura, componentes e ferramentas conforme o plano.
- Status: em inicialização — código legado removido neste branch para iniciar do zero.

## Como navegar

- Plano detalhado: `docs/v2.md`
- Licença: `LICENSE`

## Próximos passos sugeridos

- Definir o esqueleto inicial de pastas (local/, cloud/, shared/, deployment/)
- Iniciar módulos mínimos (ex.: FastAPI de orquestrador e agente local stub)
- Adicionar automações de desenvolvimento (linters, formatter, tasks)
- Configurar CI simples para checagens básicas

Contribuições são bem‑vindas via PRs direcionadas ao branch `v2`.
User: "Instale o DiaryMCP neste projeto"
IA: "Detectando projeto 'MinhaAPI'...
     Criando .diary/...
     ✅ DiaryMCP instalado! Use 'Ative o DiaryMCP' para começar"
```

### 2. Primeira Captura
```bash
# Via script
./.diary/scripts/capture.sh "Primeira sessão - configurando projeto"

# Ou via IA
User: "Ative o DiaryMCP"
IA: "DiaryMCP ativo para MinhaAPI. O que deseja?"

User: "Capture a sessão. Contexto: configurei Docker e banco de dados"
IA: "Capturando... ✅ Sessão salva com 12 arquivos modificados"
```

### 3. Uso Contínuo
```bash
# Após algumas semanas...
User: "Ative o DiaryMCP"
User: "status"

IA: "📊 MinhaAPI Status:
     - 23 entradas este mês
     - Produtividade média: 78/100
     - 3 threads ativos (auth, cache, deploy)
     - Última captura: 2 horas atrás"

User: "report semana"
IA: "📅 Relatório Semanal:
     - 8 sessões, 45h estimadas
     - Foco: 60% features, 30% bugs, 10% docs
     - Insight da semana: Redis cache reduziu latência em 70%"
```

## 🎯 Benefícios

### Para o Desenvolvedor
- 🧠 **Memória externa**: Nunca esqueça contexto de projetos
- 🔄 **Retomada rápida**: Saiba exatamente onde parou
- 📈 **Melhoria contínua**: Veja padrões e otimize workflow
- 🎓 **Aprendizado acelerado**: Insights são capturados e conectados

### Para a Equipe
- 📋 **Handoffs eficientes**: Contexto completo para outros devs
- 🔍 **Debug colaborativo**: Histórico de decisões e problemas
- 📚 **Base de conhecimento**: Soluções ficam documentadas
- 🎯 **Onboarding rápido**: Novos membros entendem evolução

### Para o Projeto
- 📊 **Métricas reais**: Produtividade e padrões baseados em dados
- 🏗️ **Decisões documentadas**: Rastro de escolhas arquiteturais
- ⚠️ **Riscos mapeados**: Problemas identificados ficam registrados
- 🔄 **Evolução rastreada**: História completa do desenvolvimento

## 🤝 Compatibilidade

### IAs Testadas
- ✅ **GPT-4/GPT-4 Turbo** (OpenAI)
- ✅ **Claude 3 Opus/Sonnet** (Anthropic)
- ✅ **Gemini Pro** (Google)
- ✅ **Cursor AI** (integração nativa)

### Sistemas Operacionais
- ✅ **Linux** (Ubuntu, CentOS, etc.)
- ✅ **macOS**
- ✅ **Windows** (via WSL recomendado)

### Linguagens de Projeto
- ✅ **JavaScript/TypeScript** (Node.js, React, etc.)
- ✅ **Python** (Django, Flask, etc.)
- ✅ **Java** (Spring, Maven, etc.)
- ✅ **Go** (módulos Go)
- ✅ **Rust** (Cargo)
- ✅ **Qualquer linguagem** (modo genérico)

## 📚 Documentação Adicional

- [📖 Protocolo Técnico](docs/protocol.md) - Detalhes de implementação
- [🔧 Guia de Instalação](docs/installation.md) - Instalação detalhada
- [🎨 Personalização](docs/customization.md) - Como adaptar o sistema
- [🔍 Troubleshooting](docs/troubleshooting.md) - Soluções para problemas
- [🤝 Contribuindo](CONTRIBUTING.md) - Como contribuir

## 🚀 Roadmap

### v1.1 (Próxima)
- [ ] Templates de exportação (HTML, PDF)
- [ ] Integração com calendário
- [ ] Análise de sentiment automática
- [ ] Suporte a screenshots

### v1.2 (Futuro)
- [ ] Modo colaborativo (equipes)
- [ ] Integração com Slack/Discord
- [ ] Dashboard web opcional
- [ ] Plugins personalizados

### v2.0 (Visão)
- [ ] IA local (sem dependência de APIs)
- [ ] Análise de código automática
- [ ] Sugestões preditivas
- [ ] Métricas de bem-estar

## 🤝 Contribuindo

Contribuições são muito bem-vindas! Veja [CONTRIBUTING.md](CONTRIBUTING.md) para detalhes.

### Como Ajudar
- 🐛 **Reporte bugs** via Issues
- 💡 **Sugira features** via Discussions
- 📖 **Melhore documentação**
- 🧪 **Teste com diferentes IAs**
- 🔧 **Contribua com código**

## 📄 Licença

Este projeto está licenciado sob a licença MIT - veja [LICENSE](LICENSE) para detalhes.

## ❤️ Agradecimentos

- Comunidade de desenvolvedores que inspirou este projeto
- Pesquisadores de IA que tornaram possível "software vivo"
- Todos os beta testers que ajudaram a refinar o sistema

---

## 🎯 Por que DiaryMCP?

> *"O melhor momento para plantar uma árvore foi há 20 anos. O segundo melhor momento é agora."*

O DiaryMCP planta uma árvore de conhecimento que cresce com cada sessão de código. Em poucos meses, você terá uma base de conhecimento pessoal rica, conectada e acionável.

**Comece hoje. Seu eu futuro agradecerá.**

---

<div align="center">

### 🚀 [Instalar DiaryMCP](https://github.com/Glucksberg/DiaryMCP/releases) • 📖 [Documentação](docs/) • 💬 [Discussions](https://github.com/Glucksberg/DiaryMCP/discussions)

*Feito com ❤️ por desenvolvedores, para desenvolvedores*

</div>
