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
| HTTP/SQLite PoC | `IMPLEMENTED` (tidigare lokal version) | Migrering och ny verifiering i separat commit. |
| T2-003 / SVP / EBP | `PROPOSED` | Arkitekturförfining; ej antagna implementationer. |
| SSP-001 | `UNDER_REVIEW` | Kritisk granskning visar luckor i testmetodik och säkerhet. |
| SSP-002 / SSP-EXP-001 | `PROPOSED` | Reviderad sparring och mekanisk pilot; inga experimentresultat. |

## Nästa steg

Migrera och verifiera befintlig PoC utan att ändra dess funktion. Därefter automatiska heartbeats, verklig lokal inferens, avgränsad ägarkontrollerad exekvering och verifierade färdigheter. Forskningsunderlag och förslag migreras separat med kontrollerade källor, tydliga statusar och utan trasiga exportreferenser.

Ingen distribuerad produktionsmiljö, grafisk värld eller autonom färdighetsaktivering är verifierad.
