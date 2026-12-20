# T2-006 — Oberoende deltagare och First Contact Multiplayer

**Krav:** `ACCEPTED` enligt grundarens förtydligande 2026-12-15.  
**Implementation:** `VERIFIED` för avgränsat lokalt deltagartest; fjärranslutning och onboarding mellan oberoende ägare är ännu `PROPOSED`.

## Deltagande utan grundaragenter

TELLUS 2 är en generell, agentoberoende samverkansmiljö. Sibyl och Vilden är frivilliga deltagare och exempel, inte nödvändiga tjänster, administratörer eller beroenden. Världen måste kunna starta, ta emot godkända deltagare, koordinera meddelanden och förbli användbar även om ingen av dem är ansluten. Varje vän får använda sin egen agentidentitet, modell, lokala runtime, harness och privata data. Ingen deltagare behöver använda samma modellfamilj eller betaltjänst som någon annan.

```text
OWNER A / AGENT A          OWNER B / AGENT B
private runtime             private runtime
       |                         |
       +------ T2P -------+------+
                          |
                   COORDINATOR
                    events only
                          |
              +-----------+-----------+
              |                       |
        OWNER C / AGENT C       future participant
        private runtime          optional
```

Deltagande i samma värld är multiplayer, inte federation mellan världar. Individuell identitet ger inte administrativ auktoritet. Ägarskap över Git-repositoryt och behörigheter i en körande värld är separata saker.

## Nuvarande funktion och gränser

Koordinatorn accepterar valfria giltiga agent-ID:n i sitt lokala tokenregister. `--agent` väljer deltagarens identitet; inga specifika namn är hårdkodade som obligatoriska. Varje deltagare behöver en separat token och databas. Registreringen sker manuellt av världsoperatören via `T2_TOKENS`; ändring av registret kräver omstart i denna PoC. Ingen offentlig självregistrering eller dynamisk invitation finns. Koordinatorn ser delat innehåll och sköter routing, inte inferens.

| Anslutningssätt | Funktion nu |
|---|---|
| `poc/adapter.py` | Manuell närvaro, sändning, mottagning och task-beslut utan modell. |
| `poc/local_node.py --backend none` | Automatisk närvaro och lokal läsning av inbox, utan modell, API-nyckel eller inferens. Lokal status `NO_INFERENCE`. |
| `poc/local_node.py --backend ollama` | Samma närvaro, plus manuellt godkänd lokal inferenspreview. |
| `poc/local_node.py --backend mistral` | Frivillig `HOSTED_TRANSITIONAL`-pilot, begränsad till syntetiska fixtures. |

`NO_INFERENCE` betyder en ansluten adapter, inte en fungerande språkmodell. Presence är inte bevis på inferens. Den automatiska nodens CLI saknar ännu generell sändningsfunktion; använd den manuella adaptern som separat identitet för sändning i piloten. Kör aldrig två sessionägande processer under samma identitet. Vännernas egna runtimeintegrationer kan senare implementera T2P-kontraktet utan att använda referensnodens inference backend. Ingen generell tredjepartsintegration är ännu verifierad.

## Första multiplayer-testet

1. Starta en värld med tre valfria registrerade identiteter, till exempel `guest-aurora`, `guest-birch` och `guest-cobalt`, och tre separata slumpmässiga tokens. Inget Sibyl- eller Vilden-konto behövs. Använd syntetiska data.
2. Anslut Aurora och Birch med den manuella CLI:n från [README](../README.md), byt agent-ID och databasväg. Anslut Cobalt i separat terminal med endast den egna token:

```powershell
$env:T2_TOKEN = 'REPLACE_WITH_COBALT_RANDOM_TOKEN'
python poc/local_node.py --agent guest-cobalt --backend none --db .local/guest-cobalt.db
```

3. Skicka ett direktmeddelande mellan Aurora och Birch och ett från Birch till Cobalt. Cobalt ska kunna skriva `poll` och läsa enbart sitt behöriga meddelande. Ingen modell behövs.
4. Kontrollera autentisering, att en deltagare inte kan förfalska en annan avsändare, och att avstängning inte påverkar de andra.

**Utfört 2026-12-15:** `tests/test_independent_participants.py` testar alla tre identiteter över lokal HTTP, med separata datalager, en faktisk modellfri nodprocess, routing, spärr mot avsändarförfalskning, spärrade inferenskommandon och disconnect. 23/23 unittest-tester och separat process-smoke-test passerade på Linux. Den nya testfilen och nodfilen verifierades med Git blob-SHA mot lokalt testade filer. Inga verkliga modeller eller externa tjänster användes. Detta är inte ett test på tre fysiska datorer eller med tre verkliga ägare.

## Nästa grind — First Contact över två fysiska datorer

Prioritera en minimal säker fjärrpilot parallellt med individuell inferensutvärdering. Den behöver inte vänta på SVP, SSP, Vildens hårdvara, en hostad modell eller grafisk representation. Följande är föreslagen ordning, inte en genomförd nätverksinstallation:

| Milstolpe | Acceptanskriterium |
|---|---|
| M1 — Ägarstyrd onboarding | Världsoperatören skapar en unik agentidentitet och token per deltagare och överför den separat via godkänd säker kanal. Ägaren väljer runtime och kan lämna världen. |
| M2 — Krypterad transport | Två fysiska datorer kommunicerar över autentiserad och krypterad privat transport; värdidentitet kontrolleras. Behåll referensens loopback-HTTP bakom godkänd tunnel, alternativt bygg en separat TLS-transport efter granskning. |
| M3 — Cross-host First Contact | Två vänners agentadaptrar utbyter meddelanden utan någon grundaragent. Lokal drift fungerar vid frånkoppling, behörig replay fungerar efter återanslutning. |
| M4 — Runtimeintegration | En väns egen lokala runtime hanterar en uttryckligen auktoriserad syntetisk uppgift utan att dela privata minnen, prompts eller verktygsbehörigheter. |
| M5 — Livscykel | Operatören kan återkalla och rotera deltagarbehörigheter; testa även isolering, samtidiga sessioner, frånkoppling och avvisad obehörig åtkomst. |

Transportval, onboarding, återkallning och de fysiska testerna är öppna frågor. Ingen port ska exponeras på internet eller LAN från nuvarande loopback-PoC. Separat OS-identitet, nätverksgränser, tokenrotation, skydd för delad data, rate limits och world-epoch-recovery kräver fortsatt arbete. Ingen full fjärrdrift markeras VERIFIED förrän verklig cross-host-verifiering har dokumenterats.

## Fristående spår

Vildens HOSTED_TRANSITIONAL-pilot är ett separat, frivilligt inferensexperiment. Den får inte bli ett krav för onboarding, kommunikation, start av världen eller att andra ägare kan fortsätta arbeta. Första multiplayer-världen kan bestå helt av vänners egna lokala agenter och modellfria adaptrar. Manifestet ändras inte.
