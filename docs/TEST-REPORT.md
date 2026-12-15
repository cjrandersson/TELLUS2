# T2-002 — Verifieringsprotokoll

**Status:** `VERIFIED` för den lokala referensprototypens nedanstående tester; inte för fas 01 i sin helhet.

## Ursprunglig verifiering — 2026-12-11

I artefaktmiljön (Linux, Python 3.13) passerade 7/7 automatiserade tester samt smoke-test med separata processer. Båda JSON-schemana kontrollerades strukturellt; ett exempelmeddelande validerades med JSON Schema Draft 2020-12 (byggtidskontroll, inget runtimeberoende).

## Omtestning inför migrering — 2026-12-15

`python -m unittest discover -s tests -v`: **7/7 godkända**.

- Autentisering och avvisning av falsk avsändare.
- Identiskt omförsök och konfliktande event-ID.
- Offline-replay över koordinatoromstart, privat routing och cursorförflyttning.
- Persistent outbox-omförsök efter osäker commit.
- Avvisning av okända fält.
- Session fencing, avvisning av gamla sessioner och lease-timeout.
- Auktoritet för uppgiftsbeslut och passiv behandling av injection-text.

`python tests/process_smoke.py`: **PASS**. Separata koordinator-/CLI-processer, separata tokens/databaser, offline-leverans och persistent replay-cursor.

Båda JSON-schemana godkändes av `Draft202012Validator.check_schema` vid omtestningen. Källkod, scheman och testfiler är oförändrade från ursprungspaketet.

## Ej verifierat

Windows, separata fysiska datorer, verklig Sibyl/Vilden-inferens, MCP, NATS/FastAPI/PostgreSQL, krypterad nätverksdrift, skalbarhet, produktionsmässig hotmodell och komprometterad koordinator. Manuella heartbeats och återställning av outbox är kvarstående begränsningar. Testdata är syntetiska; inga produktionsagenter har ändrats. Detta är inte en säkerhetsrevision eller en slutförd fas 01.
