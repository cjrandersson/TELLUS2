# SSP-002 — Reviderat Sparring Protocol

**Status:** `PROPOSED` · 2026-12-15 · Ingen implementation eller verifierad kompetensförbättring.

**Proveniens:** Revideringsförslaget i [SSP-001 Technical Red Team Review](../../reviews/SSP-001-technical-red-team.md), särskilt avsnitt 08–11. Den fullständiga granskningen är den detaljerade källan; detta är en strukturerad navigerbar specifikation, inte ett nytt beslut.

## Syfte och relation till arkitekturen

SSP är ett specialiserat Academy-arbetsflöde ovanpå T2P (kommunikation), EBP (lokal auktorisering och budget) och SVP (verifiering och aktivering). Det är inte ett fjärde fundamentalt protokoll eller en mekanism som själv kan ändra policy.

| Roll | Mandat |
|---|---|
| Owner | Godkänner session, testvillkor och eventuell aktivering. |
| Sparring Controller | Verkställer resursgränser, avslut, isolerade kontexter och loggning. |
| Challenger | Föreslår träningsfall och förbättringar, ej officiellt facit. |
| Candidate | Löser uppgifter i isolerad evaluation instance. |
| Evaluation Authority | Äger lokalt verifierade testfall, facit och godkännandekriterier; ingen LLM krävs. |
| Referee | Beräknar resultat med deterministisk kod och godkänt facit. |
| Distiller | Genererar en tillfällig kandidatversion, inte en aktiverad färdighet. |

## Föreslaget arbetsflöde

```text
LOCAL OWNER -> SPARRING GRANT -> CONTROLLER
                        |
                        v
TRAIN -> SKILL CANDIDATE -> VALIDATION
                               |
                         FREEZE ARTIFACT
                               |
                     INDEPENDENT HOLDOUT
                               |
                       REGRESSION GATE
                               |
                          QUARANTINE
                               |
                         HUMAN APPROVAL
                               |
                         LOCAL REGISTRY
```

Kandidaten förblir oaktiverad under hela experimentet. Utmanaren får inte definiera officiell kompetens. Facit hålls tekniskt utanför kandidatens kontext, eventström och filåtkomst. Validation används för urval och begränsad feedback; holdout är oberoende slutverifiering, inte en extra träningsrond. Misslyckade holdout-försök får inte leda till optimering mot samma osedda testmängd.

## Jämförelse och mätning

A = utan färdighet (periodisk absolut baseline); B = nuvarande godkänd färdighet (produktionsbaseline); C = fryst kandidatversion. B/C är huvudjämförelsen vid löpande utveckling. Separata kontexter, jämförbara inställningar, identiska indata per jämförelse och repeterade försök. Mät syntax och schema separat från semantisk korrekthet, precision, recall, falska positiva, kalibrering, regression, säkerhet och faktisk kostnad. Prioritera deterministisk kod för deterministiska problem; LLM för diagnostiskt resonemang där det behövs.

## EBP, isolering och resurser

Sparring Grant är lokalt lagrad, autentiserad och återkallelig auktorisering, inte ett inkommande meddelande. Den behöver unikt ID, scope, modell- och artefaktdigests, testsvitens digest, policyversion, tillåten inferensendpoint, giltighet, replay-skydd och receipts. För genererade kandidater fryses den exakta artefakten före oberoende examination och aktivering. Isolera evaluation instance från privat minne, produktionssession och verktyg; använd en uttryckligen godkänd prompt-snapshot. Tillåten lokal inferens/IPC är inte generell nätverksåtkomst. Vid framtida T2P-utbyte får bara uttryckligen godkända, strukturerade rapporter lämna den lokala gränsen.

Initiala experimentvärden från granskningen: max tre förbättringsronder, en samtidig inferens, 4096 tokens kontext, 256 outputtokens per kandidat-anrop, 450 tokens per färdighet, 25 000 totala tokens, 30 minuter, högst ett omförsök per anrop. Ingen extern nätverksåtkomst, dynamisk kod eller automatisk aktivering. Budget omfattar alla roller och anrop; måste mätas och verkställas före och under exekvering. Avbryt vid budgetslut utan att påstå att kompetensen verifierats. Värdena måste anpassas efter uppmätt kostnad; de är inte bevisat tillräckliga för hela pilotsviten. Ingen garanti om att tokenkompression är en kvalitetsförbättring.

## Föreslagna invariants för SSP

| ID | Regel |
|---|---|
| SSP-I01 | Ingen agent får godkänna sin egen kompetens. |
| SSP-I02 | Träningsdata och oberoende examinationsdata hålls separerade. |
| SSP-I03 | Färdighetsoptimering får aldrig ändra säkerhetspolicyn. |
| SSP-I04 | Alla experiment har en verkställbar resursbudget. |
| SSP-I05 | Förbättring jämförs mot aktuell produktionsversion. |
| SSP-I06 | Lokal förbättring får inte dölja kritisk regression. |
| SSP-I07 | Alla kandidater är karantänlagda fram till godkännande. |
| SSP-I08 | Mottagaren äger alltid aktiveringsbeslutet. |
| SSP-I09 | Testresultat genereras av verifieringsmiljön, inte språkmodellen. |
| SSP-I10 | Utebliven förbättring är ett giltigt experimentresultat. |
| SSP-I11 | Ingen träningsdata delas utan uttrycklig lokal auktorisering. |
| SSP-I12 | Godkännande gäller verifierad version, konfiguration och användningsområde. |

Härledda designregler, ej ändringar i T2-000.

## Nästa steg

Genomför [SSP-EXP-001](../../experiments/ssp-exp-001/README.md) som en mekanisk lokal pilot innan distribuerad sparring, grafisk Academy eller modellfinjustering. Sparringhistorik är kandidatdata; en framtida DPO-dataset kräver proveniens-, sekretess-, semantik-, deduplicerings- och preferensvalidering samt granskning.
