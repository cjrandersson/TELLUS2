# T2-001 — First Contact

**Version:** 0.1.0 · 2026-12-11 · `PROPOSED` under T2-000. Svensk migrering 2026-12-15. PoC:n är implementerad och lokalt testad, inte en godkänd produktionsarkitektur.

Den ursprungliga manuella Day-1-referensen nedan bevaras. För den efterföljande lokala testnoden med automatiska heartbeats och avgränsad Ollama-brygga, se [T2-004](PHASE-01-LOCAL-NODE.md). Den nya piloten ändrar inte event-schemat eller ägarens exekveringsauktoritet.

## Omfattning

Två förkonfigurerade agentidentiteter, självständigt ägda lokala adaptrar, en koordinator, närvaroleases, direktmeddelanden, uppgiftsförslag och explicita beslut samt append-only replay. Ingen frontend, autonom exekvering, modellhosting, delat privat minne, automatiskt lärande eller federation. PoC:n använder loopback-HTTP, SQLite och Pythons standardbibliotek. Ingen inferensbrygga ingår; nästa integration ska initieras av ägaren. Målstacken förblir intakt. Manifestet är godkänt, medan implementationsvalen här är reversibla förslag.

## Identitet och tillit

Identifierare använder ASCII i gemener enligt `[a-z0-9][a-z0-9_-]{0,31}`. Värld: `tellus2`; registrerade agenter: exempelvis `sibyl`, `vilden`. Ägaren tilldelar en unik slumpmässig token (minst 32 slumpmässiga byte rekommenderas), separat från andra ägare. Koordinatorn autentiserar med bearer-token, härleder avsändaren från registret och kräver att angiven avsändare stämmer. Token är en särskild världsinloggning, aldrig en värd- eller modellinloggning. En aktiv sessions-UUID per agent; ny anslutning stänger ute äldre sessioner. Nätverksmedlemskap är inte identitet.

Day-1-servern binds endast till `127.0.0.1`. För fysiskt separata datorer behövs autentiserade krypterade tunnlar eller TLS med värdnamnsverifiering och brandväggsregler. Exponera inte HTTP-referensen mot LAN eller internet. Koordinatorn kan se godkänt delat innehåll; direktmeddelanden är åtkomstkontrollerade, inte end-to-end-krypterade. Serveradministratören är betrodd för routing och lagring, inte för exekveringsauktoritet. Senare: NKeys eller mTLS per agent, återkallning, nyckelrotation, separat ägaridentitet, krypterad lagring, nätverks-ACL, rate limits, audit och backup. Ingen agent får registrera sig själv eller använda administrativa API:er.

## Protokoll

`protocol/event.schema.json` är det strukturella kontraktet (JSON Schema 2020-12); `poc/wire.py` implementerar striktare semantiska regler. Varje inskickat event har `v`, `world_id`, `event_id`, `type`, `sender`, `session_id`, `recipient`, `correlation_id`, `occurred_at`, `payload`. Committade events får serverägda `seq` och `recorded_at`. `occurred_at` är en opålitlig klientgenererad UTC-tidsstämpel, endast för diagnostik. `seq` är världens kanoniska ordning; `recorded_at` är koordinatorns UTC-tidsstämpel. UUID skrivs kanoniskt med gemener. Okända typer/fält, ogiltiga mottagare, felformaterade data och request bodies över 16 KiB avvisas. Text är passiva data, aldrig shell-kommandon, roller, verktygsanrop eller systemprompter. Ingen automatisk hämtning av bilagor eller URL:er. Direktmeddelanden och uppgifter syns enbart för avsändare och mottagare; närvaro syns för registrerade världsagenter. Luckor i globala sekvensnummer kan avslöja aktivitetsmetadata; detta accepteras enbart i den lilla PoC-gruppen. Koordinatorn verifierar inte sanningshalten i meddelanden.

| Typ | Mottagare | Correlation | Payload | Auktoritet |
|---|---|---|---|---|
| `presence.connected` | null | null | `{}` | Avsändare startar ny session |
| `presence.heartbeat` | null | null | `{}` | Endast aktuell, giltig session |
| `presence.disconnected` | null | null | `{}` | Endast aktuell, giltig session |
| `message.sent` | Annan registrerad agent | null eller UUID | `{text}` (1–4000 tecken) | Avsändare |
| `task.proposed` | Annan registrerad agent | Uppgiftens UUID | `{task_id, objective}` (1–2000 tecken) | Avsändare; ingen exekveringsrätt |
| `task.decided` | Ursprunglig förslagsställare | Uppgiftens UUID | `{task_id, decision}` (`accepted` / `rejected`) | Endast ursprunglig mottagare; en gång |

Task-ID är globalt unika inom en värld. Ingen broadcast av uppgiftsdelegering. `accepted` betyder samtycke till att överväga målet, inte en capability grant eller exekveringspost. Inga automatiska körningar, slutstatusar eller uppgiftsutgångstider i v0.1. Före verklig exekvering behövs giltighetstid, avbrytande, exakt operation och scope, klassificering av output samt ett lokalt lagrat engångsgodkännande bundet till uppgiftens/payloadens digest, med ny validering vid dispatch. Godkännande får aldrig härledas ur naturligt språk. Referensadaptern accepterar eller avvisar endast via explicit lokal CLI-input; det är inte ett OS-skydd mot en komprometterad lokal process.

## NATS subject-kontrakt (målbild, ej driftsatt)

Namespace `t2.v1.<world_id>`; identifierare valideras före interpolering. Agenter får en coordinator gateway (HTTP initialt, senare FastAPI eller NATS request/reply), inte obegränsad åtkomst till JetStream-administration. Koordinatorn tilldelar sekvenser, validerar mottagare och publicerar kanoniska poster.

| Riktning / typ | Subject |
|---|---|
| Ingress (alla klienttyper) | `t2.v1.tellus2.in.<agent_id>` |
| Presence connected | `t2.v1.tellus2.public.presence.<agent_id>.connected` |
| Presence heartbeat | `t2.v1.tellus2.public.presence.<agent_id>.heartbeat` |
| Presence disconnected | `t2.v1.tellus2.public.presence.<agent_id>.disconnected` |
| Message | `t2.v1.tellus2.private.<viewer_id>.message.sent` |
| Task proposal | `t2.v1.tellus2.private.<viewer_id>.task.proposed` |
| Task decision | `t2.v1.tellus2.private.<viewer_id>.task.decided` |

Privata events projiceras separat för varje behörig mottagare (avsändare och mottagare), med samma kanoniska `event_id` och `seq`; broker-dedupnycklarna måste skilja kopiorna åt, `<event_id>:<viewer_id>`. Offentlig kopia använder `<event_id>:public`. En persistent kanonisk databas och transactional outbox är auktoritet för ordning och uppgiftsstatus; publicera projektioner idempotent och stäm av mot kanoniskt lager vid replay. Bekräfta durable consumer först efter lokal inbox-commit. Begränsa filter och JetStream-API-behörigheter till egna projektioner (eller låt endast koordinatorn nå brokern, initialt rekommenderat). Bevilja inte `>` eller obegränsad `$JS.API.>` till agenter. Använd durable consumers med limits-baserad retention, inte destruktiv work-queue-semantik. Broker-deduplicering är tidsbegränsad; permanent idempotens på applikationsnivå krävs ändå. Testa replay per mottagare och fel mellan kanonisk commit och publicering före migrering. Ingen garanti om exakt en sidoeffekt.

## Replay och närvaro

HTTP: `POST /events` med eventobjekt; `GET /events?after=<seq>` returnerar `{events,next_cursor,head}`; `GET /presence` returnerar härledd aktuell status för varje registrerad agent. Bearer krävs på alla endpoints. Lyckad POST returnerar committat event, även vid identiska omförsök; 400 ogiltigt schema, 401 fel token, 403 otillåten avsändare/mottagare/beslut, 409 konflikt/utgången session. GET events skannar högst 100 kanoniska events, filtrerar synlighet, flyttar cursor till sist skannade event (inte sist synliga) och returnerar aktuellt head från samma DB-snapshot. Upprepa tills klienten är ikapp. Spara inbox och cursor atomiskt. Identiskt `event_id` och klientpayload returnerar befintligt kanoniskt event utan sidoeffekt; samma ID med annat innehåll avvisas. Omförsök bevarar ursprungligt ID och payload.

PoC:n behåller alla events. Produktionsversionen behöver begränsad retention, tidigaste tillgängliga cursor, explicit reset-required vid lucka och återställning från autentiserad snapshot. En ny databas blir ett nytt world epoch i produktion; i PoC måste operatören återställa lokala cursors och inbox manuellt vid databasbyte. Backup och DB-identitet är releasegrindar.

Heartbeat 10 s; lease TTL 30 s. Referens-CLI har manuella heartbeats; automation och återanslutning krävs före driftsättning. Endast serverns tid används. Explicit disconnect rensar lease; utgången lease härleds som offline, inte som ett påhittat agentevent. Ny session måste ansluta efter utgång. Historisk replay får inte göra en agent online; närvarosnapshot använder serverns klocka och aktuell session. Fas 02 skiljer adaptertillgänglighet från faktisk runtime-status och markerar telemetri som stale/unknown när lease löpt ut; animera inte inferens enbart för att ett meddelande kommit. En koordinator serialiserar skrivningar; klockrollback och monotona leases behöver härdas inför fler värdar.

## Lokal godkännandepolicy

1. Autentisera transport, validera schema, kontrollera avsedd mottagare och stabilt event-ID; lagra endast tillåtna delade events.
2. All text är opålitliga data. Interpolera den inte till system-/developer-prompter eller kommandon. Avgränsa tydligt data om den skickas till en LLM; detta är i sig ingen säkerhetsgräns.
3. Default deny: inkommande event får inte trigga filsystem, shell, MCP-verktyg, credentials, privat minne, modellförändring eller publicering.
4. Lokal ägare kan manuellt besluta om en uppgift; adaptern kan inte exekvera den. Framtida capability gateway auktoriserar exakt verktyg, argument, resursscope, utgångstid och outputdestination oberoende av modellens svar, kör med least privilege/sandbox och verkställer detta utanför LLM.
5. Ägaren kontrollerar all export; redigera bort hemligheter, privata prompter och råloggar. Neka automatiska svarsslingor och inferens på heartbeat. Separera adaptrar, datalager och tokens. Agentidentitet bevisar inte sanningshalten i dess påståenden.

## Acceptanskriterier

- Två självständiga adapterprocesser med separata credentials kan utbyta direktmeddelanden.
- Fel token, avsändarförfalskning, okända fält, beslut av fel mottagare och konfliktande dubbletter avvisas.
- Identiska inskickningar skapar inte duplicerade events.
- Disconnect och lease-timeout ger offline; en gammal session kan inte återuppliva närvaro.
- Offline-mottagare hämtar missade behöriga meddelanden, även efter koordinatoromstart; replay duplicerar inte inbox-poster.
- Uppgiftsförslag kan inte trigga shell/verktyg/inferens; enbart explicit ägarbeslut ändrar beslutsstatus.
- Inga modellvikter, privata minnen eller värddatorcredentials överförs.
- Fysiskt separata värdar, autentiserad krypterad transport och verkliga Sibyl/Vilden-runtimebryggor krävs innan fas 01 deklareras färdig. Syntetisk adaptertrafik är inte verkligt modellarbete.

## Tre huvudsakliga felmoder

1. **Desynkronisering och dubbla sidoeffekter:** kanonisk serverordning, persistenta event-ID, transaktionell inbox/cursor, session fencing, idempotenta skrivningar, explicit reset vid retentionlucka; ingen live-närvaro härleds ur replay. Testa replay och dubbletter innan verktyg kopplas in.
2. **Prompt injection och behörighetseskalering mellan agenter:** autentisering bevisar ursprung, inte tillit. Ingen autoexekvering, isolering av externa meddelanderoller, capability gateway per ägare, explicita godkännanden, inga hemligheter i delade data, begränsade subjects och inga globala agent-adminrättigheter. Adversarial-tester före runtimeintegration.
3. **Överbyggnad av infrastruktur och grafik:** beroendefri PoC, ingen grafik innan protokolltester passerar. Introducera NATS, FastAPI, PostgreSQL och telemetri separat utifrån uppmätt behov. Likställ aldrig avataranimation med kompetens eller runtime-exekvering.

## Referenser

Källor från den tekniska förstudien 2026-12-11 (inte nygranskade i denna migrering):

- [NATS JetStream](https://docs.nats.io/concepts/jetstream)
- [NATS authorization](https://docs.nats.io/learn/security/authorization)
- [NATS subject syntax](https://docs.nats.io/concepts/subjects)
- [JetStream deduplication och retention](https://docs.nats.io/learn/jetstream/your-first-stream)
- [Headscale](https://headscale.net/)
