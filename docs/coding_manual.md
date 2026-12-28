# Coding Manual (Supplementary Note 1)

Dataset: `data/programs.csv` — 53 hydrogen-aviation undertakings, 1988–2026.
Companion to: Yıldız, M. & Öztürk, O. *The hydrogen aviation ambition and implementation gap* (manuscript under submission).

## 1. Inclusion criteria

An undertaking enters the dataset if all three hold:
1. **Public organizational commitment** to hydrogen propulsion hardware or a direct enabler (tank, powertrain, engine fuel system) — a concept rendering alone does not qualify;
2. **Identifiable announcement date** (year precision or better);
3. **Traceable status** through mid-2026 from citable sources.

**Exclusions:** pure component suppliers without their own programme (magniX, Honeywell, Intelligent Energy); hydrogen UAS below the light-aircraft class (H3 Dynamics, Doosan DMI, small tactical UAS); airport/infrastructure MoUs without hardware scope (Incheon alliance, Hydrogen Hub at Airports network).

## 2. Fields

| Field | Definition |
|---|---|
| `announce_year` | Year of the first public organizational commitment (not first concept mention) |
| `orig_target_year` | First publicly stated dated target |
| `target_desc` / `target_type` | Content and class of that target: `EIS`, `certification`, `first_flight`, `flight_test`, `demonstration`, `ground_test`, `research`, `study`, `programme` |
| `current_target_year` | Latest publicly stated target for the same content (mid-2026) |
| `status` | Terminal/current status, §3 |
| `slip_years` | `current_target_year − orig_target_year` (only where both exist for the same target content) |
| `funds_musd` | Publicly disclosed cumulative funding, US$ million (missing = undisclosed) |
| `funding_model` | `VC` (venture/equity-financed), `OEM` (internal corporate), `state` (public grant/programme), `mixed` |
| `propulsion` | `combustion`, `fuel_cell`, `hybrid`, `na` (non-propulsion project); multi-label with `\|` |
| `fuel_state` | `LH2`, `GH2`, `na`; multi-label with `\|`. "LH₂-touching" in the paper = label contains `LH2` |
| `scale_class` | `subMW` (<1 MW), `MW` (1–3 MW), `multiMW` (>3 MW or airliner-class); combustion engines classed by shaft-power equivalent |
| `key_source` | Primary source(s); full URLs in the source table |

## 3. Status categories

| Status | Definition |
|---|---|
| `terminated` | Formal closure of the programme/grant by its sponsor |
| `bankrupt` | Insolvency/liquidation of the sponsoring company |
| `suspended` | Announced pause without formal closure |
| `stalled` | No observable activity toward the announced goal for ≥12 months (coded from primary records) |
| `shelved` | Deprioritized in the sponsor's official planning (e.g., option deferred beyond planning horizon) |
| `abandoned_concept` | Concept withdrawn/recorded defunct without formal announcement |
| `cancelled_element` | A defined element of a larger live programme cancelled |
| `superseded` | Study/roadmap overtaken by events; no follow-on |
| `descoped` | Dated target retained but content reduced (e.g., TRL target cut, test deleted) |
| `delayed` / `delayed_descoped` | Target moved; with/without scope reduction |
| `pivoted` | Original technical thesis abandoned for a different one |
| `completed_no_followup` | Completed as defined; no successor programme |
| `completed_late` | Completed after target |
| `demonstrator_only` / `research_only` / `study_closed` / `active` | Self-explanatory |

**Outcome groupings used in the paper:** *Discontinued* = {terminated, bankrupt, suspended, stalled, shelved, abandoned_concept, cancelled_element, superseded}. *Adverse* = Discontinued ∪ {descoped, delayed_descoped, pivoted}.

## 4. Source hierarchy and verification

1. Programme documents and grant records (Clean Aviation Work Programmes, CORDIS, regulator publications)
2. Corporate statements (press releases, investor communications)
3. Trade press (FlightGlobal, Aviation Week, AIN, GreenAir News; Xinhua/SCMP for China) — used mainly to date corporate events

Sourcing depth differs between the twelve discontinuations. Six (Universal Hydrogen, APUS, Project Fresson, TROPHY, fLHYing Tank, Phantom Eye) are documented by at least two separate publications, FASTER-H2 by two documents of its funding body, and Tu-155 and Tu-156 by secondary historical accounts. Three stalled programmes (Sirius Jet, ZeroAvia Q400, Lingque-H) are inferred from the absence of reported activity.

A verification pass in December 2026 recoded six records formerly counted as discontinued: Embraer Energia, D328 H2 demonstrator, HERA H2 use-case and RISE H2 element (now `delayed`); FlyZero and Hydrogen Capability Network (now `completed_no_followup`). No undertaking currently carries the codes `shelved`, `abandoned_concept`, `cancelled_element` or `superseded`; the definitions are kept for completeness.

Chinese announcement dates carry ±1-year uncertainty flags; none enters the slip-rate projection pool.

## 5. Slip-rate metric

r = (current target − original target) / (mid-2026 − announcement year); for completed reference programmes the denominator runs to actual completion. Programmes whose target was abandoned rather than revised carry no finite r and are excluded from the projection pool (conservative). Aircraft-level rates (target_type ∈ {EIS, certification, first_flight}) and demonstration-level rates are pooled separately.

## 6. Reference cohorts (`data/reference_cohorts.csv`)

Conventional airliners (12, launches 2000–2013), eVTOL/electric aviation (7), first-of-a-kind nuclear (3), coded under the same metric from public timelines. `external_shock = 1` flags programmes whose slip is dominated by an identifiable exogenous event (post-MAX certification regime: 777X, MAX 7/10; sanctions: MC-21); these are excluded from the primary comparison and included in sensitivity variant S6.
