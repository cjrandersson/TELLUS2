# Källregister och migreringsproveniens

Migrering 2026-12-15. Git är nu källan för projektets publicerbara dokumentation. Dokumenten nedan härrör från TELLUS 2-arbetsytan i ChatGPT; konversationshistoriken är inte ett runtimeberoende.

| Ursprungligt underlag | Destination | Migreringsform |
|---|---|---|
| TELLUS2-Genesis.bundle, grundcommit 93a46673353f7d3d36da67c285eb2067844e275b | Rotens sju filer | Identiskt filträd d9c41c7dcf02be5ccd0a382bbec09f225995e249; ny commit med befintlig GitHub-historik som förälder. |
| TELLUS2-Genesis.bundle, PoC-commit b24c484383c9fb1e7e1e391945ae2a2f1e8fe1eb | poc/, protocol/, tests/ och fasdokumentation | Identiskt filträd bd1f5c7c0c69cb872c5d2d0aba806a73273e5c9b vid PoC-commit; ny commit med GitHub-Genesis som förälder. |
| TELLUS-2_v0.1.0.zip och separata MANIFESTO/README/PHASE-01/TEST-REPORT-exporter | Genesis och PoC ovan | Grundpaketet har redan migrerats via Genesis; dupliceras inte. |
| TELLUS_2_Projekt_och_Agentmiljoer.pdf (slutlig 9-sidig export) | [research/agent-environments.md](../research/agent-environments.md) | Redaktionell Markdown med alla projekt, prioriteringar och experiment; källänkar utan spårning. |
| T2-003, arkitekturförfiningen i konversationen | [docs/proposals/T2-003-architectural-refinement.md](proposals/T2-003-architectural-refinement.md) | Strukturerad svensk återgivning av de tolv avsnitten; exemplen är hypotetiska. |
| Grundarens SSP-001-utkast i konversationen | [SSP-001 original](proposals/SSP-001-original-proposal.md) | Redaktionellt bevarat historiskt förslag med granskningsvarning. |
| SWE - Creating a Shared Agent Environment.txt (projektets uppladdade källtext) | [reviews/SSP-001-technical-red-team.md](../reviews/SSP-001-technical-red-team.md) | Hela källgranskningen inläst; metadata, länkspårning och personlig formulering städade. |
| SSP-002-revidering och SSP-EXP-001 i källgranskningen | [SSP-002](proposals/SSP-002-revised-proposal.md), [experimentplan](../experiments/ssp-exp-001/README.md) | Strukturerade härledda arbetsdokument, med hänvisning till granskningen som detaljerad källa. |

Inga binära PDF-dubbletter, renderingsbilder, råa konversationsloggar eller privata agentmiljöer publiceras. Externa länkar är bevarade från respektive källa; deras aktualitet och projektens påstådda funktionalitet har inte verifierats på nytt vid migreringen. Framtida forskning behöver egen källkontroll och licensgranskning. Status följer [STATUS.md](../STATUS.md). Fullständig manifesttext bevaras oförändrad; svenska redaktionella dokument är inte nya antagna beslut.

## Verifiering vid migration

2026-12-15: det lokala Genesis-paketet klonades och First Contact kördes på Linux. Sju av sju unittest-tester, separat process-smoke-test och schema-check för båda JSON-schemana passerade. GitHub-filträdets SHA för Genesis respektive PoC jämfördes med de lokala träden och matchade exakt. Detta verifierar filintegritet och de avgränsade lokala testerna, inte produktionsdrift, faktisk modellinferens eller framtida SSP/SVP/EBP.
