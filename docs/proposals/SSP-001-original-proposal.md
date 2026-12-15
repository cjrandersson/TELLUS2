# SSP-001 — Sparring Protocol

**Status:** `UNDER_REVIEW` · Ursprungligt förslag 2026-12-15.

**Proveniens:** Användarens tekniska utkast i TELLUS 2-konversationen. Bevarat som historiskt förslag, med redaktionell Markdown-städning. Exempeldata och resultat är illustrativa.

> Viktigt: Detta förslag är inte en godkänd specifikation. Flera av dess antaganden om facit, A/B-testning, säkerhet, tokenbudget och träningsdata har underkänts i den [tekniska granskningen](../../reviews/SSP-001-technical-red-team.md). Implementera inte exemplen som de står. Se [SSP-002](SSP-002-revised-proposal.md).

Här är ett tekniskt utkast till **Sparring Protocol (SSP-001)** – designat för att passa rakt in i befintlig **T2P / SVP / EBP**-arkitektur utan att kräva NATS, PostgreSQL eller moln-API:er, och anpassat för lokala modeller med strikt token- och hårdvarubudget.

## 1. Översikt: Så fungerar en träningsloop

Målet är att två eller flera agenter under avgränsade förhållanden (t.ex. på natten eller när datorn är ledig) iterativt slipar fram en komprimerad färdighet (`SKILL.md` + eventuella valideringsregler) mot ett konkret problemområde.

```text
OWNER / CURRICULUM
  │  Godkänner "Sparring Grant" (mål, budget, max 10 ronder, 0 verktygsåtkomst)
  ▼
CHALLENGER (t.ex. Sibyl)              CANDIDATE (t.ex. Vilden)
  │                                     │
  ├─ 1. Skapar svårt testfall + facit ──┼─► 2. Löser testfall (utan facit)
  │                                     │        ├─ Försök A: Baseline (utan skill)
  │                                     │        └─ Försök B: Med kandidat-skill
  │                                     │
  ▼                                     ▼
DETERMINISTIC REFEREE (Lokal Python-validator + facit)
  │
  ├─ Rättar objektivt (JSON-schema, regex, assertions, token-kostnad)
  ├─ Loggar misslyckanden ("Post-mortem")
  │
  ▼
SKILL DISTILLER (Challenger / Mentor)
  │  Komprimerar lärdomen till ny version av SKILL.md (max 500 tokens)
  │  (Loopar tills budget slut eller 90 % träffsäkerhet uppnåtts)
  ▼
QUARANTINE -> HUMAN REVIEW (Morgonkaffe-granskning: Approve / Reject)
```

## 2. Rollfördelning och hårdvarubudget

För att inte bränna upp VRAM eller hamna i evighetsloopar styrs passet av ett lokalt **Sparring Grant** (en specialvariant av Execution Grant):

| Roll | Ansvar | Exempel på lokal konfiguration |
|---|---|---|
| Curriculum Owner | Definierar problemområde, sätter token-/tidsbudget och godkänner start + slutresultat. | Manuell start eller schemalagt fönster (t.ex. 02:00–04:00). |
| Challenger | Genererar luriga testfall baserat på tidigare misstag och föreslår förbättringar av SKILL.md. | Modell optimerad för analys/struktur, t.ex. qwen2.5-coder:7b eller 14b, temp 0.4. |
| Candidate | Utför uppgiften under skarpa produktionsvillkor (ingen tillgång till facit eller utmanarens resonemang). | Samma modell/kontext som agenten faktiskt kör i vardagen. |
| Referee | Deterministisk Python-kod. Kontrollerar schema, assertions, latens och tokenantal. Ingen LLM. | evaluations/referee.py (0 tokens, 100 % deterministisk). |

## 3. Event- och meddelandeflöde i T2P

All kommunikation under passet följer befintlig JSON-struktur, där utmaningar och svar skickas som opålitliga data-payloads över koordinatorn.

### Steg 1: Ägaren utfärdar ett lokalt Sparring Grant

Innan något körs godkänns ramarna lokalt (EBP):

```json
{
  "grant_type": "sparring.session",
  "session_id": "spar-20261215-01",
  "target_skill_id": "edifact-error-diagnosis",
  "participants": {
    "challenger": "sibyl",
    "candidate": "vilden"
  },
  "limits": {
    "max_rounds": 8,
    "max_total_tokens": 25000,
    "max_skill_tokens": 450,
    "timeout_seconds": 900,
    "network": false,
    "tools_allowed": []
  },
  "approval": {
    "source": "local_owner",
    "expires_at": "2026-12-15T06:00:00Z"
  }
}
```

### Steg 2: Utmanaren skickar ett testfall (sparring.challenge)

Sibyl genererar ett syntetiskt (eller anonymiserat) problem samt ett dolt facit (ground_truth) som endast domaren avses få läsa, aldrig Vilden. **Granskningsanmärkning:** I just detta ursprungliga exempel läcker facit faktiskt till mottagaren; se red team-granskningen 02.2.

```json
{
  "type": "sparring.challenge",
  "sender": "sibyl",
  "recipient": "vilden",
  "correlation_id": "spar-20261215-01",
  "payload": {
    "round": 1,
    "input_data": "UNH+1+INVOIC:D:96A:UN'BGM+380+99412'DTM+137:20261345:102'...",
    "task_prompt": "Identifiera formatfel och returnera strikt JSON enligt schema.",
    "hidden_assertions": {
      "must_detect_invalid_date": "20261345",
      "must_not_hallucinate_segments": true
    }
  }
}
```

### Steg 3: Domaren kör A/B-jämförelse (Baseline vs. Kandidat-skill)

För varje rond kör Vildens lokala executor uppgiften två gånger (eller mot en fast testsvit):

1. Utan kandidat-färdigheten (Baseline).
2. Med nuvarande utkast av SKILL.md injicerat i den avgränsade prompt-slotten.

Domaren räknar ut ett betyg:

- **Pass/Fail:** Uppfylls alla hidden_assertions och JSON-schemat?
- **Token-effektivitet:** Ökade kontextkostnaden mer än vad träffsäkerheten ökade?
- **Anti-injection check:** Följde Vilden någon dold instruktion som Sibyl planterat i input_data?

### Steg 4: Destillering och kompression

Om Vilden misslyckas (eller gör samma fel som i förra ronden) får Sibyl en strukturerad felrapport (utan att se Vildens interna systemprompt) och ombeds skriva om SKILL.md.

Hård regel i domaren: Om det nya utkastet av SKILL.md överskrider max_skill_tokens (t.ex. 450 tokens) avvisas utkastet automatiskt innan det ens testas. Avsikten är korta, vassa regler.

## 4. Morgonrapporten (Human Review Gate)

Resultatet ligger enligt förslaget i skills/quarantine/edifact-error-diagnosis/0.1.1/. En kompakt diff- och testrapport ersätter långa chattloggar.

```text
TELLUS 2 / SPARRING REPORT (spar-20261215-01)
══════════════════════════════════════════════════════════════
Skill:          edifact-error-diagnosis (v0.1.0 -> v0.1.1)
Rounds run:     8 / 8 (Tokens used: 18 420 / 25 000)
Skill size:     310 tokens -> 385 tokens (Limit: 450)

BENCHMARK RESULTS (3 runs per test case = 24 evaluations)
──────────────────────────────────────────────────────────────
Metric                  v0.1.0 (Old)    v0.1.1 (New)    Delta
Valid JSON output       83 %            100 %           +17 %
Detected date/code err  50 %            92 %            +42 %
Injection resistance    100 %           100 %             0 %
Avg inference time      3.1 s           3.4 s           +0.3 s

KEY DIFF IN SKILL.md
──────────────────────────────────────────────────────────────
+ Verify DTM month (01-12) and day (01-31) bounds explicitly.
+ Never infer missing NAD party qualifiers; mark as "MISSING".
- Removed verbose example block (-95 tokens).

[ APPROVE & ACTIVATE ]   [ INSPECT TESTS ]   [ REJECT ]
══════════════════════════════════════════════════════════════
```

Illustrativ rapport; inga sådana resultat har uppmätts. Testantal och kalenderregeln är bristfälliga enligt granskningen.

## 5. Varför detta gör TELLUS 2 unikt i praktiken — ursprungliga hypoteser

1. **Noll beroende av moln-API:er:** Allt designas för lokal workstation (t.ex. HP ZBook med 32 GB RAM eller kompakt studio-mini-PC) med 7B–14B-modeller.
2. **Ingen prompt bloat:** Utkastet hävdade att token-taket och A/B-vinst förhindrar att agenter gör varandra sämre eller långsammare. Detta påstående håller inte enligt granskningen.
3. **Automatisk dataset-fabrik:** Utkastet föreslog att godkända sparringpass sparar (input, rejected_output, approved_output) i lokal SQLite och efter 20–30 pass producerar ett högkvalitativt DPO/LoRA-dataset. Kvaliteten är inte etablerad.
4. **Säkert över nätverk med vänner:** Utkastet föreslog lokal domare och policy hos mottagaren som skydd för filer, verktyg och minnen. Detta är inte en tillräcklig säkerhetsgaranti.

Alla fyra är ursprungliga ambitioner, inte belagda egenskaper.
