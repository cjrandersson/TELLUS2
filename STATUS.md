# Projektstatus

Uppdaterad 2026-12-15 · Genesis · Fas 01 — First Contact

## Statusklassificering

| Status | Betydelse |
|---|---|
| `PROPOSED` | Framlagt förslag, inte antaget. |
| `UNDER_REVIEW` | Under granskning; öppna frågor kvarstår. |
| `ACCEPTED` | Godkänt beslut, inte nödvändigtvis implementerat. |
| `IMPLEMENTED` | Kod finns, men verifieringskrav kan kvarstå. |
| `VERIFIED` | Dokumenterade tester stödjer en uttryckligen avgränsad funktion. |
| `REJECTED` | Avvisat med motivering. |
| `SUPERSEDED` | Ersatt av senare dokumenterat beslut. |
| `DEPRECATED` | Under utfasning. |

## Utgångsläge

| Underlag | Status | Kommentar |
|---|---|---|
| T2-000, manifest och sex invariants | `ACCEPTED` | Oförändrad grund. |
| Genesis, repositoryregler | `ACCEPTED` | Kompakt rot, svensk dokumentation och gemensam förvaltning. |
| T2-001 / ADR-0001 | `PROPOSED` | Day-1-referens och teknisk specifikation; målstacksval är utbytbara. |
| HTTP/SQLite PoC | `VERIFIED` (lokal referens) | Syntetiska testfall på Linux; se [testrapport](docs/TEST-REPORT.md). |
| T2-006 / agentoberoende deltagande | `ACCEPTED` (krav) / `VERIFIED` (lokal testsvit) | Tre oberoende demonstrationsidentiteter utan Sibyl/Vilden; modellfri närvaro. [Onboarding och fjärrpilot](docs/PARTICIPATION.md). |
| T2-004 / automatisk presence | `VERIFIED` (avgränsad lokal testsvit) | Automatisk lease, återanslutning med fencing; ingen verifierad fjärrdrift. |
| T2-004 / Ollama-brygga | `IMPLEMENTED` | HTTP-kontrakt och mocktest passerar. Verklig inferens återstår; se [pilot](docs/PHASE-01-LOCAL-NODE.md). |
| Vilden — `HOSTED_TRANSITIONAL` | `PROPOSED` (drift) / `IMPLEMENTED` (pilot) | Tillfällig brygga med Ministral 3 8B; ej aktiverad. Endast syntetiska testfall, ingen faktisk hostad inferens. [T2-005](docs/HOSTED-TRANSITIONAL.md). |
| [T2-003 / SVP / EBP](docs/proposals/T2-003-architectural-refinement.md) | `PROPOSED` | Arkitekturförfining; ej antagna implementationer. |
| [SSP-001](docs/proposals/SSP-001-original-proposal.md) | `UNDER_REVIEW` | [Kritisk granskning](reviews/SSP-001-technical-red-team.md) visar luckor i testmetodik och säkerhet. |
| [SSP-002](docs/proposals/SSP-002-revised-proposal.md) / [SSP-EXP-001](experiments/ssp-exp-001/README.md) | `PROPOSED` | Reviderad sparring och mekanisk pilot; inga experimentresultat. |
| [Omvärldsanalys](research/agent-environments.md) | `UNDER_REVIEW` | Migrerad; externa referenser inte nyverifierade. |

## Nästa steg

Den befintliga PoC:n är migrerad och omtestad utan funktionsändring. Nästa steg: prioritera säker onboarding och First Contact mellan två fysiska datorer parallellt med frivillig lokal/hostad inferensutvärdering (T2-EXP-002). Vildens närvaro eller hårdvara är inget beroende. Därefter avgränsad ägarkontrollerad exekvering och verifierade färdigheter. Ingen öppen eller schemalagd hostad körning. Forskningsunderlag, projektkällan och förslag är migrerade till Markdown. Se [källregister](docs/SOURCES.md). Nästa arkitektursteg är att välja en avgränsad pilot och pröva budgeten; ingen ny funktion påstås verifierad.

Ingen distribuerad produktionsmiljö, grafisk värld eller autonom färdighetsaktivering är verifierad.
