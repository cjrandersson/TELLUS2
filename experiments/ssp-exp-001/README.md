# SSP-EXP-001 — Minimal lokal sparringpilot

**Status:** `PROPOSED` · Ej genomförd · Inga faktiska mätresultat.

**Proveniens:** Avsnitt 09–10 i [SSP-001-granskningen](../../reviews/SSP-001-technical-red-team.md), underordnad [SSP-002](../../docs/proposals/SSP-002-revised-proposal.md).

## Hypotes

Kan en lokalt genererad, komprimerad färdighet förbättra en mindre språkmodells resultat på tidigare osedda uppgifter inom strikt resursbudget?

| Parameter | Föreslagen initial konfiguration |
|---|---|
| Modell | Qwen2.5-Coder 3B |
| Challenger | Sibyl Evaluation Instance |
| Candidate | Vilden Evaluation Instance |
| Referee | Lokal Python-validator |
| Testdata | Syntetisk, lokalt verifierad |
| Train | 8 testfall |
| Validation | 8 separata testfall |
| Holdout | 12 tidigare osedda testfall |
| Regression | 6 testfall |
| Sparringronder | Max 3 |
| Skill budget | Max 450 tokens |
| Samtidiga inferensanrop | 1 |
| Automatisk aktivering | Nej |
| Nätverkskoordinator | Behövs inte initialt |

Samtliga värden är experimentförslag. De två rollerna kan använda samma modell sekventiellt med separata kontexter. En Python-runner, Ollama, lokala filer och en genomtänkt testsvit räcker för hypotesen. EDIFACT-diagnostik är en möjlig mekanisk testdomän med objektiva facit, inte ett argument för att använda LLM istället för en parser eller kalenderkod. Välj uppgifter som också prövar diagnostiskt resonemang och falska positiva.

## Grindar före start

Lokalt ägarbeslut; syntetiska och verifierade fixtures; oberoende Evaluation Authority; tekniskt åtskilda indata/facit; separata TRAIN/VALIDATION/HOLDOUT/REGRESSION; pinning av modell, konfiguration, färdighet och testversion; strikt budget och isolerad evaluation instance utan produktionsminnen eller verktyg. Beräkna realistiskt antal anrop (inklusive jämförelsegrupper, upprepningar och alla roller) före start. Den föreslagna budgeten kan kräva en mindre testomgång eller en separat godkänd budget; inget automatiskt överskridande.

## Mätning och avslut

Jämför nuvarande godkänd version med kandidat under jämförbara villkor; använd no-skill som referens när relevant. Fryst kandidat prövas på oberoende holdout och regressionssvit. Redovisa antal anrop, semantisk korrekthet, precision/recall, säkerhetsutfall, tokenförbrukning, latens och osäkerhet. En liten pilot verifierar endast mekaniken inom sitt testområde, inte generell kompetens. Karantän och mänsklig granskning även efter godkänt test; ingen automatisk aktivering.

Rapporten ska kunna visa utebliven förbättring, avbruten session eller avvisad kandidat. Illustrativ morgonrapport finns i granskningen, avsnitt 10; den är inte experimentdata.

## Föreslagen framtida filstruktur

När implementation behövs: runner.py, referee.py, session.json, godkända syntetiska train/validation/regression-fixtures och testinstruktioner. Oberoende privata holdout-facit, kandidater, privata rapporter och runtime-state lagras utanför publikt Git. Endast ägargodkända, sanerade resultat får publiceras. Inga tomma kodfiler eller påhittade resultat skapas i förväg.
