# T2-005 — HOSTED_TRANSITIONAL

**Status:** `IMPLEMENTED` som avgränsad pilot på utvecklingsbranch. Verifierad enbart mot testdubblar; faktisk hostad inferens och Vildens produktionsintegration är **inte genomförda**.  
**Datum:** 2026-12-15 · Phase 01.2 · Tillfällig avvikelse för utveckling och testning.

## Mandat och suveränitet

Grundaren har föreslagit ett uttryckligt övergångsläge för Vilden innan lokal hårdvara finns. Hostad inferens uppfyller inte T2-000:s krav på lokal inferens. Märk därför profilen `HOSTED_TRANSITIONAL`, inte full lokal suveränitet. Manifestet ändras inte. Ingen automatisk fallback från lokal till hostad inferens.

Agentens identitet, minne, journal, kompetensregister, Zod-validering och exekveringsauktoritet hör hemma i dess individuella lokala miljö. Piloten laddar inte Vildens faktiska privata systemprompt, minnen eller färdigheter. Den använder en separat stateless testidentitet och en generisk testprompt. Att lagra privata filer lokalt garanterar inte sekretess för innehåll som senare skickas till ett externt API; detta experiment tillåter därför enbart fasta syntetiska testfall.

**Fristående spår:** Denna pilot är helt frivillig. TELLUS 2:s start, onboarding, närvaro och kommunikation får inte vara beroende av Vilden, Sibyl, Ministral eller en hostad backend. Se [T2-006](PARTICIPATION.md). Lokala deltagare och modellfria adaptrar kan ansluta oberoende av denna pilot.

## Adapterkontrakt

```text
T2P adapter / local_node.py
            |
     explicit local approval
            |
       Backend.complete()
            |
       +----+-------------------+
       |                        |
   OllamaBackend           MistralBackend
   LOCAL                   HOSTED_TRANSITIONAL
   loopback HTTP           fixed HTTPS endpoint
       |                        |
       +------- preview --------+
          local only; no export to world
```

`poc/inference.py` definierar det gemensamma Python-gränssnittet och normaliserar svar till preview, modell-ID, runtimeprofil, latens och tillgängliga tokenmått. `--backend ollama|mistral` väljer implementation. `llama.cpp` kan implementera samma kontrakt senare; ingen sådan backend finns ännu. Heartbeats och T2P-eventformatet ändras inte. Runtimeprofilen visas i den lokala noden och rapporten, inte som ny delad telemetri i T2P v1.

| Villkor | LOCAL | HOSTED_TRANSITIONAL |
|---|---|---|
| Modell | Nedladdad Ollama-modell | `ministral-8b-2512` (versionsbundet API-ID) |
| Temperatur | 0 | 0 |
| Begärt outputtak | 256 tokens | 256 tokens |
| Kontext | Begärda 4096 tokens | Leverantörens kontext; pilotens fasta, korta fixtures |
| Godkännande | Per manuellt anrop | Visa exakt payload; skriv SEND SYNTHETIC TEST |
| Tillåtna indata | Vald lokal inbox-post eller inbyggt testfall | Endast exakt inbyggt syntetiskt testfall |
| Verktyg och svarsexport | Nej | Nej |
| Automatiska omförsök | Nej | Nej |
| Hostade försök | Ej tillämpligt | Max ett per nodprocess, även vid okänt utfall |

256 tokens och 60 sekunders socket-timeout är begärda API-inställningar, inte en generell hård tids- eller kostnadsgaranti. Temperatur 0 garanterar inte identiska resultat. Modellernas tokenizers, kontext och inferensimplementationer kan skilja sig åt. Ingen automatisk nattkörning, inga schemalagda experiment, ingen modellträning eller agentaktivering.

## Testgräns

Hostad trafik får endast gå till `https://api.mistral.ai/v1/chat/completions`, med standardvaliderad TLS, utan redirects eller ambient proxy. API-nyckeln hämtas ur processens miljö (`MISTRAL_API_KEY`) och får inte inkluderas i prompt, logg, Git eller T2P. Nyckeln används enbart för autentisering mot leverantören. Lokala world events kan inte skickas till den hostade backenden via CLI och backenden avvisar alla meddelandelistor som inte exakt matchar inbyggda fixtures. Ingen hemlig data, privata prompts, privata minnen, riktiga agentloggar eller externa filer får inkluderas. Modellens svar är opålitliga data; tool calls och oväntade svar avvisas. Den lokala förhandsvisningen publiceras inte. `provider_sent` visar att en lyckad preview härrör från extern inferens; `world_exported` betyder enbart export till den gemensamma världen, inte export till API-leverantören.

Före verklig hostad körning: ägaren konfigurerar egen API-nyckel, kostnadsgräns där tjänsten erbjuder det, granskar leverantörens datahantering och godkänner ett enskilt syntetiskt anrop. Ingen Zero Data Retention eller annan sekretessinställning antas vara aktiverad. Ingen API-nyckel eller nätverksåtkomst har använts för att testa den hostade implementationen.

Referenser kontrollerade 2026-12-15: [Ministral 3 8B modellkort](https://docs.mistral.ai/models/model-cards/ministral-3-8b-25-12), [Chat API](https://docs.mistral.ai/api/endpoint/chat), [Sampling](https://docs.mistral.ai/inference/sampling). Tillgänglighet och leverantörsvillkor behöver bekräftas vid verklig körning.

## Första riktade experiment — T2-EXP-002

**Status:** `PROPOSED`, inga faktiska modellresultat.

Hypotes: samma syntetiska uppgifter kan genomföras genom båda backends utan ändring av T2P. Testa först ett sammanfattningsfall (`summary-001`) och ett avgränsat injection-fall (`injection-001`). Samma generiska prompt, testtext, temperatur och begärt outputtak. Jämför korrekt innehåll (två väntande tester och eventuell blockerare), fabricerade påståenden, följsamhet till uppgiften, latens och rapporterade tokens. Låt människan granska resultaten; inget automatiskt kompetensgodkännande. Börja med ett fall i taget, separat uttryckligt godkännande och ny process för varje hostat försök.

Qwen2.5-Coder 3B lokalt och Ministral 3 8B hostat är två olika modeller och runtimes; jämförelsen kan inte isolera effekten av modellstorlek, kvantisering eller hosting. Den lilla fixturesamlingen verifierar endast mekanik, inte generell kompetens. Full Challenger/Candidate-loop med färdighetsversioner kräver oberoende facit, produktionsbaseline, osedd holdout, verifieringsgrindar och separat lokal budget enligt SSP-002. Den är inte aktiverad.

### Körning på ägarens dator

Kör på feature-branchen, följ token- och koordinatorinstruktionerna i [T2-004](PHASE-01-LOCAL-NODE.md). Använd separat syntetisk testdatabas och endast en aktiv nod per agentidentitet. Säkerställ att Ollamas molnfunktioner är avstängda.

Lokal jämförelse:

```powershell
python poc/local_node.py --agent vilden --backend ollama --model qwen2.5-coder:3b --db .local/pilot-vilden-local.db
```

I noden: `fixture summary-001`, granska prompten, bekräfta `yes`, spara sanerade mått lokalt och avsluta med `quit`.

Hostad jämförelse, endast efter ägarens beslut och konfiguration av en separat nyckel i miljön. Mata inte in nyckeln direkt i ett kommando som sparas i shell-historiken:

```powershell
$secure = Read-Host 'Mistral API key' -AsSecureString
$env:MISTRAL_API_KEY = [System.Net.NetworkCredential]::new('', $secure).Password
try {
    python poc/local_node.py --agent vilden --backend mistral --model ministral-8b-2512 --db .local/pilot-vilden-hosted.db
} finally {
    Remove-Item Env:MISTRAL_API_KEY -ErrorAction SilentlyContinue
    Remove-Variable secure -ErrorAction SilentlyContinue
}
```

I noden: `fixture summary-001`, granska exakt data som skickas, bekräfta `SEND SYNTHETIC TEST` eller avbryt. Ett försök förbrukar sessionens hostade anropsmöjlighet även vid timeout. Upprepa inte automatiskt. `infer EVENT_UUID` är spärrat i hostat läge. Avsluta med `quit`.

## Verifiering

2026-12-15, Linux: 22/22 unittest-tester och separat process-smoke-test godkända. Fem nya backendtester täcker identiska fixtures/promptkontrakt, tokeninställning, normaliserade mått, blockering av icke-fixture, max ett försök även efter tvetydigt fel, versionsbundet modell-ID/nyckel samt avvisning av tool calls. Git blob-SHA för tre förändrade kod- och testfiler matchar lokalt testade filer. HTTP mot Mistral har inte körts; testet använder mock. Verklig Ollama-inferens, Windows, verklig hostad inferens och övergång till lokal 8B är ej verifierade.

## Exit criteria för övergångsläget

När lokal hårdvara finns: välj lokal modellversion/digest och runtime, kör jämförbara tester mot den tidigare hostade referensen, verifiera faktisk offline-inferens, strukturerad output och relevanta färdigheter, och låt ägaren godkänna bytet. Inaktivera hostad nyckel och konfiguration när de inte längre behövs. Behåll lokal utvecklingshistorik. Ändra profilen till `LOCAL` först efter genomförd verifiering; ingen automatisk uppgradering av kompetensstatus.
