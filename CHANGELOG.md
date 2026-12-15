# Förändringshistorik

## v0.1.0 — Genesis (2026-12-15)

- Etablerat grundstruktur med sju rotfiler, MIT-licens och regler för privat lokal data.
- Bevarat T2-000 ordagrant från grundpaketet 2026-12-11.
- Dokumenterat svensk språkstandard, statusklassificering och gemensam förvaltning av `main`.
- Migrerat befintlig HTTP/SQLite-referens, JSON-scheman och tester utan ändring av källkod. Svenska tekniska förklaringar och ny verifiering i separat commit.

### Dokumentationsmigrering (2026-12-15)

- Bevarat ursprunglig GitHub-initialisering som historisk förälder till Genesis; verifierat att Genesis- och PoC-filträden matchar det lokala paketet.
- Migrerat omvärldsanalysen, T2-003, SSP-001, projektets fullständiga red team-granskning, SSP-002 och SSP-EXP-001 som statusmärkta Markdown-dokument.
- Infört källregister och navigering utan råa chattloggar, trasiga exportreferenser eller privata artefakter. Inga nya arkitekturbeslut, runtimefunktioner eller sparringresultat.

### T2-004 — lokal testnod (utvecklingsbranch)

- Automatisk presence worker med lease-förnyelse, backoff och villkorad återanslutning som inte återtar en övertagen session.
- Manuell, avgränsad Ollama-inferens från en vald inbox-post; endast lokal förhandsvisning.
- 17/17 unittest-tester och separat process-smoke-test på Linux. Ollama-kontrakt verifierat mot testserver/mock, riktig modellinferens kvarstår.

### T2-005 — HOSTED_TRANSITIONAL (utvecklingsbranch)

- Gemensamt inferenskontrakt för Ollama och versionsbunden Ministral 3 8B-backend; ingen T2P-ändring.
- Hostad pilot spärrad till inbyggda syntetiska fixtures, ett manuellt godkänt försök per process, ingen automatisk export eller verktygsåtkomst.
- 22/22 unittest-tester samt process-smoke-test på Linux. Inga verkliga API-anrop eller modellresultat. Övergångslägets driftstatus är föreslagen, inte aktiverad.

### T2-006 — agentoberoende deltagande (utvecklingsbranch)

- Dokumenterat grundarens krav att Sibyl/Vilden aldrig är obligatoriska deltagare eller beroenden.
- Modellfri automatisk presence med `--backend none`; tre valfria identiteter testade över loopback med separat autentisering och routing. Totalt 23/23 unittest-tester och separat process-smoke-test på Linux.
- Prioriterat säker cross-host-onboarding parallellt med frivilliga inferensexperiment. Fysisk fjärrdrift är ännu inte verifierad.
