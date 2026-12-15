# ADR-0001 — Lättviktig koordinator före full teknikstack

Datum: 2026-12-11 · Status: `PROPOSED` (reversibelt)

Använd en Pythonbaserad HTTP-referens bunden enbart till loopback, med SQLite och explicita tokens per agent. Bevara ett transportoberoende event-envelope. Målstacken är fortfarande FastAPI, NATS JetStream, PostgreSQL och privat mesh; inför inte dessa enbart för att validera meddelandeutbyte. Koordinatorn tilldelar sekvenser och upprätthåller routing; den lokala ägaren behåller exekveringsauktoriteten. Ingen grafik eller modellinferens i smoke-testet.

Avvägningar: polling, en skrivande koordinator, ingen HA, ingen direkt fjärrdrift och inget produktionsmässigt säkerhetsskydd. Ompröva efter separat värdtransport, tester med verkliga runtimes, replay och adversarial-tester. ADR:n ersätter aldrig manifestet.
