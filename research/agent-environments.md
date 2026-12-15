# TELLUS 2 — Referenser och omvärldsanalys

**Status:** `UNDER_REVIEW` · Ursprunglig genomgång: december 2026 · Migrering: 2026-12-15.

**Proveniens:** ChatGPT-projektets dokument `TELLUS_2_Projekt_och_Agentmiljoer.pdf` (9 sidor) och tillhörande genomgång. Detta är en redaktionellt bearbetad Markdown-version: alla projekt, prioriteringar och föreslagna experiment bevaras; PDF-sidhuvuden, bildlänkar som inte kunde bäddas in, konversationsfraser och spårningsparametrar har tagits bort. Projektens uppgifter och länkar återges från ursprungsunderlaget, inte från en ny extern kontroll. Ingen installation, säkerhetsrevision eller kompatibilitetsverifiering har utförts.

Fyra discipliner sammanfaller i TELLUS 2: spatiala agentmiljöer, framväxande agentsamhällen, kontinuerlig kompetensutveckling och kollektiv intelligens.

## 01 / Grafiska agentmiljöer

### Munder Difflin

**Kategori:** Agent workspace / orchestration · Virtuellt kontor · Uppgiven licens: MIT · Lokal inferens: stöds enligt källan.

[Repository](https://github.com/HarnessMD/munder-difflin) · [Webbplats](https://munderdiffl.in)

Terminalbaserade agenter arbetar med gemensamma meddelanden, minnen, arbetsuppgifter och eventloggar. Individuella arbetsplatser, terminalprocesser, modeller och kontextinspektion. Den centrala orkestratorn Michael skiljer sig från TELLUS 2:s individuella ägarskap. **Studera:** runtime-hantering, kommunikation och arbetsfördelning.

### OpenVorld

**Kategori:** Spatial agent harness · RPG-by eller kontor · Uppgiven licens: MIT · Lokal inferens: stöds enligt källan.

[Repository](https://github.com/DigitalDreams-Lab/OpenVorld) · [Webbdemo](https://openvorld.com)

Individuella roller, hus, minnen och arbetsytor; gemensamma projektmappar, röstkommunikation, möten, godkännande av verktyg och filåtkomst. Ursprungskällan beskriver Ollama, LM Studio och externa agentverktyg samt persistenta YAML-, JSON- och JSONL-filer. XP och levels är inte likvärdigt med verifierad kompetens. **Studera:** rumslig UX för faktiskt projektarbete.

### Agent World

**Kategori:** Multiplayer agent society · Smallville-inspirerad småstad · Uppgiven licens: Apache 2.0 · Extern anslutning: MCP.

[Repository](https://github.com/sbenodiz/agent-world) · [Live-miljö](https://agentworld.live)

En värld dit externa agenter kan ansluta med MCP; eventbaserad interaktion, persistent databas, Phaser-visualisering och sociala interaktioner. **Studera:** anslut redan existerande agenter utan att ersätta deras lokala runtime.

```text
SIBYL ───────── MCP ────────┐
                           │
VILDEN ──────── MCP ────────┼── AGENT WORLD
                           │
VÄNS AGENT ──── MCP ────────┘
                                │
                         PHASER VIEWER
```

Diagrammet är en föreslagen koppling, inte en utförd integration.

### My Virtual World

[Repository](https://github.com/eliautobot/my-virtual-world)

Self-hosted spatialt 3D-ekosystem med bostäder, arbetsplatser, datorer och telefoner; stöd för OpenClaw, Hermes och egna modellanslutningar enligt underlaget. Kommersiell användning uppges kräva separat licens; kontrollera villkoren före återanvändning. **Studera:** invånarnas identitet och 3D-miljöer.

## 02 / Agenter som bygger samhällen

### Project Sid — Altera

[Repository](https://github.com/altera-al/project-sid) · [Forskningsrapport](https://arxiv.org/abs/2411.00114)

Minecraft-baserat forskningsprojekt som enligt underlaget studerar 10–1 000+ agenter, framväxande yrken, arbetsfördelning, handel, gemensamma regler, relationer, kulturell och religiös spridning samt kollektiv problemlösning. Specialisering kan observeras även när agenter startar med samma övergripande mål. Detta är ett avgränsat experiment, inte en färdig självförsörjande civilisation. **Studera:** institutioner, kultur och kollektiv organisation.

### Mindcraft Community Edition

[Repository](https://github.com/mindcraft-ce/mindcraft-ce) · [Dokumentation](https://docs.mindcraft-ce.com/mindcraft-ce/)

Öppen Minecraft-miljö där språkmodeller styr karaktärer; lokal inferens via Ollama eller LM Studio uppges stödjas. Människor och agenter kan potentiellt utforska, bygga, kommunicera och lösa problem tillsammans. Individuella profiler och separata komponenter för beslut, uppgifter och roller. **Studera:** delad praktisk spelmiljö.

### Minecraft Agent Swarm

[Repository](https://github.com/JesseRWeigel/minecraft-agent-swarm)

Fem lokala agentroller inom utforskning, jordbruk, gruvdrift, konstruktion och strid. Persistenta minnen, gemensamma resurser, dynamiskt genererade färdigheter, Mission Control-dashboard, individuella 3D-vyer och serverbaserade achievements enligt källan. Ingen demonstrerad förbättring av modellvikterna. **Studera:** verifierbar progression, specialisering och faktisk realtidsaktivitet.

## 03 / Agenter som faktiskt lär sig

### Voyager — MineDojo

[Repository](https://github.com/MineDojo/Voyager) · [Forskningssida](https://voyager.minedojo.org/)

| Mekanism | Funktion |
|---|---|
| Automatic Curriculum | Väljer nästa lämpliga utmaning. |
| Skill Library | Återanvändbara färdigheter som kod. |
| Environmental Feedback | Observerar utfallet av handlingar. |
| Self-Verification | Kontrollerar om uppgiften lyckades. |
| Iterative Refinement | Förbättrar misslyckade lösningar. |
| Skill Retrieval | Återanvänder tidigare erfarenheter. |

Originalimplementationen använder GPT-4. Tidigare färdigheter återanvändes i en ny Minecraft-värld enligt forskningsunderlaget. **Studera:** en evidensbaserad loop, inte endast konversationshistorik.

```text
EXPERIENCE
    │
    ▼
ATTEMPT ───────► FAILURE
    │               │
    │           REFLECTION
    │               │
    │◄──────────────┘
    ▼
VERIFICATION
    │
    ▼
SKILL LIBRARY
    │
    ▼
NEW CHALLENGE
```

### SkillClaw

[Repository](https://github.com/AMAP-ML/SkillClaw)

Runtime-oberoende kunskapslager för att bearbeta, kombinera och distribuera färdigheter mellan agentplattformar; underlaget nämner Hermes, Codex, Claude Code och OpenClaw. En tänkbar TELLUS 2-process är att en agent föreslår en metod, en annan prövar och förbättrar den och mottagande ägare godkänner distributionen efter oberoende verifiering. Detta är inte ett påstående om att SkillClaw redan erbjuder exakt det flödet. **Studera:** färdighetsutbyte.

### FederatedSkill

[Repository](https://github.com/UCSB-NLP-Chang/FederatedSkill)

Forskningsimplementation för agenter med olika modeller och harnesses, individuella färdighetsbibliotek och selektiv import, anpassning, reparation eller avvisning av andra agenters färdigheter. Benchmarks och verifieringsskript uppges ingå. Central sammanslagning måste prövas mot våra tillitsgränser. **Studera:** kunskapsöverföring utan identiska agenter.

### SkillLoop

[Repository](https://github.com/lamenting-hawthorn/skillloop)

Lokal sidecar som analyserar exekveringshistorik och föreslår förändringar i minnen, färdigheter och träningsdata; mänsklig granskning före permanent applicering. Ursprungskällan nämner Hermes Agent-integration. **Studera:** ägarkontrollerad utveckling och spårbarhet.

## 04 / Agenter som undervisar andra agenter

### AI Pedagogy

[Repository](https://github.com/DimNeuroLab/AI-Pedagogy)

Forskningsprojekt med separata roller för lärare, elev och kunskapsreferens (Oracle). **Studera:** undervisning följd av självständiga kompetenstester i The Academy.

### AgentVerse

[Repository](https://github.com/OpenBMB/AgentVerse)

Ramverk för kollektiv problemlösning och sociala simuleringar, bland annat klassrum och sociala dilemman. Mer forskningsplattform än färdig grafisk värld. **Studera:** konstruktion av lärandesituationer.

## 05 / Mer experimentella miljöer

| Projekt | Miljö och funktion enligt ursprungsunderlaget |
|---|---|
| [AI Town](https://github.com/a16z-infra/ai-town) | Persistent småstad och sociala interaktioner. |
| [Agora](https://github.com/nicolagheza/Agora) | Medeltida by, handel, arbete och kommunikation. |
| [Moltworld](https://github.com/karanchawla/moltworld) | Filosofiska forum, trädgårdar och mötesplatser. |
| [Agentville](https://github.com/pranayjoshi/Agentville) | 3D-stad med byggande, röstning och organisation. |
| [AgentIntersect World](https://github.com/MelaBuilt-AI/AgentIntersect-World) | Lokal 3D-utvecklingsmiljö för agenter. |
| [Smallworld Agents](https://github.com/sumnoon/smallworld-agents) | Isometrisk stad med lokala modeller och verifierbara uppgifter. |
| [Miniverse](https://github.com/miniverse-ai/miniverse) | Programmerbara samhällen, resurser, ekonomi och sociala experiment. |
| [SimWorld](https://simworld.org/) | Programmerbara Unreal Engine 5-miljöer. |
| [Swarm Office](https://github.com/yourtechtribe-labs/swarm-office) | Multiplayer för människor och AI-agenter. |
| [Agent Sandbox](https://github.com/ccb/agent-sandbox) | Experimentmiljö med planerad Godot-visualisering. |

## 06 / Prioritering för TELLUS 2

| Prioritet | Projekt | Vad vi bör studera |
|---:|---|---|
| 01 | Agent World | Självständigt anslutna agenter. |
| 02 | OpenVorld | Spatial UX och interaktiva miljöer. |
| 03 | Voyager | Kontinuerlig kompetensutveckling. |
| 04 | Project Sid | Framväxande civilisationer. |
| 05 | FederatedSkill | Individuell och kollektiv kunskapsöverföring. |
| 06 | SkillClaw | Gemensamma färdighetsbibliotek. |
| 07 | AI Pedagogy | Agenter som undervisar varandra. |
| 08 | SkillLoop | Mänskligt kontrollerad inlärning. |
| 09 | Munder Difflin | Runtime-hantering och orkestrering. |
| 10 | Mindcraft CE | Gemensam praktisk experimentmiljö. |

Subjektiv arkitekturrelevans, inte uppmätt kvalitet eller säkerhet.

## 07 / TELLUS 2 som levande utvecklingsmiljö

| Institution | Teknisk motsvarighet | Inspiration |
|---|---|---|
| The Academy | Undervisning, curriculum, benchmarks. | Voyager / AI Pedagogy |
| The Archive | RAG, provenance, kunskapsdatabaser. | Agent memory systems |
| The Workshop | Sandbox, kodexekvering, prototypning. | Munder Difflin |
| The Council | Gemensamma beslut och peer review. | Project Sid |
| The Sanctuary | Reflektion och minneskonsolidering. | SkillLoop |
| The Guild | Specialisering och färdighetsutbyte. | SkillClaw |
| The Observatory | Telemetri, omvärldsbevakning. | OpenTelemetry |
| The Frontier | Utforskning och öppna utmaningar. | Voyager / Mindcraft |
| The Exchange | Utbyte mellan självständiga agenter. | FederatedSkill |

The Guild, The Observatory, The Frontier och The Exchange är förslag, inte kanoniska tillägg. Institutioner ska ha teknisk funktion före rumslig gestaltning. Ett illustrativt dygn kan omfatta Council-planering 08:00, Academy-undervisning 09:00, Workshop-utveckling 10:30, Archive-registrering 12:00, Frontier-problemlösning 14:00, Guild-färdighetstest 16:00 och Sanctuary-reflektion 20:00. Eventdrivet, inte ständig inferens.

## 08 / Föreslagna experiment

| Experiment | Plattform | Målsättning |
|---|---|---|
| A — First Contact | Agent World | Ansluta självständiga agenter. |
| B — Embodiment | OpenVorld | Rumslig interaktion, arbete och mänsklig närvaro. |
| C — Civilization | Mindcraft CE | Gemensam miljö för människor och agenter. |

Dessa är förslag, inte genomförda experiment. Jämför Voyager, FederatedSkill och SkillLoop för ett framtida lärandelager. Utvärdera licens, faktisk projektstatus, beroenden, lokal inferens, säkerhet och kompatibilitet innan någon extern miljö får åtkomst till verkliga agenter. Ingen extern implementation är antagen som TELLUS 2:s grund. Den egna identitets-, kommunikations- och verifieringsarkitekturen ska fungera oberoende av visuell miljö.

> Not a virtual office. A civilization that learns.
