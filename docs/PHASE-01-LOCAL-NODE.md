# T2-004 — Automatisk närvaro och lokal inferensbrygga

**Status:** `IMPLEMENTED` på utvecklingsbranch; `VERIFIED` för avgränsade närvaro- och HTTP-kontraktstester på Linux. Verklig Ollama-inferens är inte verifierad.  
**Omfattning:** föreslagna delmilstolpar 01.1–01.2 i [T2-003](proposals/T2-003-architectural-refinement.md).  
**Datum:** 2026-12-15.

**Senare tillägg:** [T2-005](HOSTED-TRANSITIONAL.md) inför ett gemensamt backendkontrakt och fasta syntetiska fixtures för lokala/hostade jämförelser. Den nedanstående beskrivningen av lokal inbox-inferens och 17 tester är det ursprungliga T2-004-steget. Hostat läge är en separat avgränsad pilot; inga inkommande världsevents kan skickas dit.

**Agentoberoende deltagande:** [T2-006](PARTICIPATION.md) tillåter valfria registrerade identiteter och modellfri närvaro med `--backend none`. Exemplen nedan är inte obligatoriska identiteter. Det senare avgränsade deltagartestet och totalsviten 23/23 dokumenteras där.

## Varför detta steg?

Separera närvaro från inferens. En agentadapter ska förnya sin session även när modellen arbetar långsamt. Ett inkommande event är fortfarande ett meddelande, inte en instruktion att automatiskt köra inferens, verktyg eller publicera ett svar.

```text
COORDINATOR (127.0.0.1:8765)
       |
       +-- presence worker: connect / heartbeat / disconnect
       |
       +-- local inbox: poll, select event
                           |
                     human confirmation
                           |
                     Ollama /api/chat
                     127.0.0.1:11434
                           |
                     local preview only
```

## 01 / Presence worker

`poc/local_node.py` etablerar en ny sessions-UUID vid explicit programstart och skickar heartbeats i en separat tråd (10 sekunders intervall efter framgångsrikt anrop, 30 sekunders TTL hos koordinatorn). Vid temporära nätverksfel visas `unknown` och omförsök sker med exponentiell backoff upp till 10 sekunder. Osäkra connect-kvitton återförsöks med samma event-ID; ett nytt heartbeat krävs före online-status.

Om den egna sessionens lease gått ut skapas en ny session med headern `X-T2-Previous-Session`. Koordinatorn jämför i samma SQLite-transaktion att den föregående sessionen är aktuell, aktiv och utgången. Om en annan session tagit över, eller om sessionen explicit stängts av, stoppas worker; den försöker inte återta identiteten. Explicit ny programstart får fortfarande ansluta enligt det tidigare PoC-mandatet.

Vid normalt avslut skickas disconnect best effort. Vid krasch eller förlorad förbindelse gäller serverns TTL. `online` är senaste bekräftade adapternärvaro, inte bevis på aktuell modellaktivitet eller att Ollama är tillgänglig. Lokal status kan vara inaktuell mellan pulser. Heartbeatintervall är inte en realtidsgaranti.

Detta är en transportlokal utökning av HTTP-referensen; befintligt JSON-event-schema ändras inte. Automatisk world-epoch-recovery och distribuerad klockhantering ingår inte. Använd en enda aktiv skrivande process per agentidentitet; starta inte legacy-CLI connect/heartbeat för samma identitet samtidigt som node-processen.

## 02 / Ollama-brygga

Endast en manuellt vald inkommande `message.sent` till aktuell agent får skickas till `POST /api/chat` efter uttrycklig lokal bekräftelse. Ingen automatisk inferens vid mottagning, ingen verktygslista, ingen shellkod, inga privata produktionsprompter eller minnen. Inga svar exporteras till världen. Modellsvaret är opålitliga data, även om det ser ut som instruktioner eller verktygsanrop. Rapporterade tokenmått återges när servern tillhandahåller dem.

| Parameter | Pilotvärde |
|---|---|
| Endpoint | http://127.0.0.1:11434/api/chat |
| Kontext | 4096 tokens (begärd runtimeinställning) |
| Generering | max 256 tokens (begärd runtimeinställning) |
| Indata | högst 1500 tecken per testmeddelande |
| Temperatur | 0 |
| HTTP-timeout | 60 s |
| Samtidighet | Ett manuellt inferensanrop per node-process |
| Svar | Lokal JSON-escaped förhandsvisning, ingen export |

Timeout är en socket-timeout, inte en hård total tidsbudget eller garanti för att serverns generering avbryts. Detta är inte EBP eller SSP:s verkställbara budgetsystem. Systemtexten och JSON-avgränsningen är inte en säkerhetsgräns mot prompt injection; den faktiska begränsningen är att bryggan saknar verktygs- och exportfunktioner.

**Lokalt endast:** loopback-adress är inte i sig bevis på att Ollama inte vidarebefordrar till molnet. Innan pilotens riktiga inferens ska operatören stänga av Ollamas molnfunktioner (`OLLAMA_NO_CLOUD=1` i serverns miljö eller `disable_ollama_cloud: true` i Ollamas serverkonfiguration), starta om Ollama, kontrollera serverloggen (`Ollama cloud disabled: true`) och använda en redan nedladdad ren testmodell. Kör helst med blockerad extern nätverksåtkomst för att verifiera lokalitet. Ingen automatisk model pull utförs. Modellnamnsfiltret är bara ett försiktighetsskydd, inte bevis på en lokal modell.

Källor: [Ollama Chat API](https://docs.ollama.com/api/chat), [API Introduction](https://docs.ollama.com/api/introduction), [Local FAQ](https://docs.ollama.com/faq), kontrollerade 2026-12-15.

## 03 / Körinstruktioner (Windows/PowerShell)

Kör från repositoryts rot på feature-branchen. Använd endast syntetiska testmeddelanden.

1. Kör `ollama list` och välj en redan installerad testmodell, exempelvis `qwen2.5-coder:3b`. Säkerställ local-only enligt ovan. Lämna Ollama bunden till loopback.
2. Generera två slumpmässiga tokens med Python-kommandot i [README](../README.md). Starta koordinatorn i terminal 1 (ersätt platshållare med egna tokenvärden):

```powershell
$env:T2_TOKENS = '{"sibyl":"REPLACE_WITH_FIRST_RANDOM_TOKEN","vilden":"REPLACE_WITH_SECOND_RANDOM_TOKEN"}'
python poc/coordinator.py --db .local/pilot-world.db
```

3. Starta Vildens isolerade testnod i terminal 2:

```powershell
$env:T2_TOKEN = 'REPLACE_WITH_SECOND_RANDOM_TOKEN'
python poc/local_node.py --agent vilden --model qwen2.5-coder:3b --db .local/pilot-vilden.db
```

4. I terminal 3: anslut en separat demonstrationsidentitet och skicka syntetisk testdata.

```powershell
$env:T2_TOKEN = 'REPLACE_WITH_FIRST_RANDOM_TOKEN'
python poc/adapter.py --agent sibyl --db .local/pilot-sibyl.db connect
python poc/adapter.py --agent sibyl --db .local/pilot-sibyl.db send vilden 'Summarize: Project A has two pending test cases.'
```

Sibyl i terminal 3 använder fortfarande manuell presence; anslut på nytt före sändning om 30 sekunder passerat. Kör inte den CLI-processen under Vildens identitet.

5. I terminal 2: skriv `poll`, läs det verkliga event-ID:t för meddelandet, skriv `infer EVENT_UUID` (ersätt EVENT_UUID), och bekräfta med `yes`. Kontrollera att ett verkligt modellsvar visas lokalt, med event-ID, modellnamn, tidsmått och eventuella tokenmått. Världen får inget automatiskt svar.
6. Låt Vilden vara ansluten längre än 30 sekunder; kontrollera närvaro från terminal 3 med `python poc/adapter.py --agent sibyl --db .local/pilot-sibyl.db presence`. Stoppa och starta om koordinatorn med samma databas. Verifiera återanslutning och att en gammal session inte tar över en ny. Testa även `quit` i terminal 2 och verifiera offline. Använd inte produktionsdatabas eller riktiga agentcredentials.

## 04 / Verifieringsresultat

Testat på Linux med Python 3.13, 2026-12-15, på en lokal klon av Genesis PoC med samma källfiler som utvecklingsbranchens implementation. Git blob-SHA för de tre förändrade kod-/testfilerna matchar det lokalt testade innehållet.

| Test | Resultat |
|---|---|
| Befintlig First Contact-svit | 7/7 |
| Nya presence-/inference-tester | 10/10 |
| Total unittest-svit | 17/17 |
| Separat process-smoke-test | PASS |
| Verklig lokal Ollama-modell | EJ KÖRD |
| Windows och separata värdar | EJ KÖRDA |

Nya tester täcker lease-förnyelse och utgång, session fencing, atomisk återanslutningsprecondition och konkurrerande reconnect, förlorat connect-kvitto, explicit disconnect, HTTP-transportkontrakt, heartbeat under simulerad blockerande inferens, recipient-/eventtypvalidering och avvisning av tool calls. Ollama-svaret i testerna kommer från lokal testserver eller mock, inte en språkmodell.

```sh
python -m unittest discover -s tests -v
python tests/process_smoke.py
```

Nästa acceptansgrind: genomför körinstruktionerna på ägarens dator med riktig nedladdad modell; registrera sanerat modell-ID/digest, runtimeversion, tid, tokenmått, verifierad offline-inferens och sessionstest. Ingen produktionsagent eller privat konfiguration får ändras. Ingen automatisk aktivering eller export. Först därefter kan verklig lokal inferens markeras `VERIFIED`.
