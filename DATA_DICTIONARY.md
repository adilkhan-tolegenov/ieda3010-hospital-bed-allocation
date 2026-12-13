# Data dictionary

IEDA3010 Project B, Group 10. Source: MIMIC-IV Clinical Database Demo v2.2 (PhysioNet, doi:10.13026/dp1f-ex47): 100 de-identified patients, 275 admissions. Only the fields below are used.

## 1. MIMIC-IV fields used

| Table | Field | Type | Meaning in MIMIC-IV | How we use it |
|---|---|---|---|---|
| `hosp/admissions` | `subject_id` | integer | Patient identifier | Patient-level validation split and bootstrap (no patient in both training and test data) |
| | `hadm_id` | integer | Hospital admission identifier | Joins admissions to transfers |
| | `admission_type` | text, 9 values | Type of admission | Patient class: ELECTIVE and SURGICAL SAME DAY ADMISSION = elective (L, 31 admissions); the other 7 types = emergency (E) |
| | `admittime`, `dischtime` | datetime (shifted) | Admission and discharge time | Midnights of each stay; the last midnight before discharge is followed by OUT |
| | `deathtime` | datetime (shifted) | In-hospital death time | Counted as an exit (OUT), since a death frees a bed; 14 deaths in bed wards |
| `hosp/transfers` | `hadm_id`, `subject_id` | integer | Identifiers | Link each care-unit stay to its admission and patient |
| | `careunit` | text, 31 values | Care unit occupied | Grouped into the four bed wards ICU / MED / SURG / SD (26 units); 5 units hold no inpatient bed (ED, ED Observation, PACU, Observation, Discharge Lounge) |
| | `intime`, `outtime` | datetime (shifted) | Start and end of the care-unit stay | The ward a patient occupies at each midnight (`intime` ≤ midnight < `outtime`) |
| `icu/icustays` | `los` | float, days | ICU length of stay | Plausibility check only: mean 3.68 days vs 3.79 days implied by the ICU stay probability |
| `hosp/services` | `curr_service` | text | Clinical service | Only to check the service of the single "Unknown" care unit, which is mapped to MED |

All dates are shifted by a random offset per patient during de-identification. Dates are consistent within one patient but not across patients, so daily arrival counts and weekday patterns of the hospital cannot be observed; the arrival volume comes from Little's law instead.

## 2. Ward grouping (`careunit` → ward)

| Ward | Care units |
|---|---|
| ICU | MICU, SICU, MICU/SICU, CVICU, Trauma SICU, Coronary Care Unit, Neuro SICU |
| MED | Medicine, Neurology, Medicine/Cardiology, Hematology/Oncology, Psychiatry, Cardiology, Unknown |
| SURG | Med/Surg, Cardiac Surgery, Transplant, Vascular, Med/Surg/Trauma, Med/Surg/GYN, Surgery/Trauma |
| SD | Hematology/Oncology Intermediate, Neuro Stepdown, Neuro Intermediate, Cardiology Surgery Intermediate, Medicine/Cardiology Intermediate |
| no bed | Emergency Department, Emergency Department Observation, PACU, Observation, Discharge Lounge |

## 3. Derived variables

| Variable | Definition | Values |
|---|---|---|
| `cls` | Patient class from `admission_type` | Elective (L) / Emergency (E) |
| `ward` | Bed ward of a care-unit stay (table above); empty for no-bed units | ICU, MED, SURG, SD |
| needed ward *k* | First bed ward an admission reaches (first `ward` by `intime`) | 250 admissions; 25 observation-only stays reach none and are not arrivals |
| `midnight` | Each midnight between admission and discharge | 1,821 patient-days in bed wards |
| `ward` at midnight | Ward whose transfer record covers that midnight | ICU, MED, SURG, SD (OTHER or GAP rows are not bed-ward patient-days) |
| `next` | State at the following midnight (prediction target) | ICU, MED, SURG, SD or OUT |
| σ, π, θ | Share of patient-days followed by stay, a move to another ward, or OUT (maximum-likelihood estimates) | Report Table 3 |
| share(k, u) | Share of the 250 arrivals needing ward k with class u | Report Table 2 |

## 4. Model inputs that are not in the data (assumptions, `parameters.xlsx`)

| Input | Value | Varied in scenarios |
|---|---|---|
| Hospital size and target occupancy | 120 beds, 86% | Scale ×4 |
| Beds by ward | 31 / 44 / 38 / 7 (from the expected census at 86%) | ICU ±2 |
| Surge beds per night | 2 / 3 / 2 / 0 | No surge |
| Eligibility | ICU: ICU only; MED: MED, SURG; SURG: SURG, MED; SD: SD, ICU | — |
| Penalty weights | surge 1, deferral 2, off-ward 4, elective transfer 6, overflow 12, emergency transfer 20 | deferral 0.6; overflow 6, 24; emergency transfer 6 |
| Emergency arrivals | Poisson, means from the arrival mix | demand ±20% |
| Elective bookings | 12 a week, spread evenly (report Table 5) | weekdays only; elective share 8%, 16% |
| Reserve policies | Poisson quantiles 50%, 80%, 90%, 95% | — |
| Simulation | 1,000 weeks, seed 2026 | — |
