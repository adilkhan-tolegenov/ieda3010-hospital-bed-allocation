# The ICU Will See You Now: Reserving Beds for Emergencies in a 120-Bed Hospital

IEDA3010 Prescriptive Analytics, HKUST, Fall 2026. Project B, Group 10: Kamila Galeyeva, Adilkhan Tolegenov, Yubeen Chang, Bedrich Williams, Felice Vincent.

This repository holds the code, inputs and outputs behind our report. Three Google Colab notebooks run in order:

| Notebook | What it does | Main outputs |
|---|---|---|
| `01_data.ipynb` | Predicts patient flow from the MIMIC-IV Clinical Database Demo v2.2: patient classes, ward grouping, arrival mix, daily stay / move / exit probabilities, bed-days per patient, Little's law. Checks all 42 data-based values in `parameters.xlsx`. | `outputs/01_data_outputs.xlsx`, `outputs/01_patient_days.csv` |
| `02_model.ipynb` | Builds and solves the seven-day mixed-integer program for the reserve policies P50, P80, P90 and P95 (PuLP + CBC) and re-checks every constraint of every plan (40 checks). | `outputs/02_plans.xlsx`, `outputs/02_decisions.csv`, CBC logs |
| `03_simulation.ipynb` | Replays each plan on 1,000 random weeks, compares it with a no-plan baseline, runs 16 what-if scenarios and computes regret. Step 10 repeats the demand and length-of-stay scenarios from their own starting census. | `outputs/03_results.xlsx`, `outputs/03_results_census_check.xlsx`, `outputs/03_base_case_weeks.csv` |

`parameters.xlsx` is the one input workbook shared by the three notebooks: the values estimated from the data and the assumptions (beds, surge limits, eligibility, penalty weights, booking schedule, policies, seed).

## How to reproduce

### Google Colab (how we ran it)
1. Download the MIMIC-IV Clinical Database Demo v2.2 from PhysioNet: <https://physionet.org/content/mimic-iv-demo/2.2/> ("Download the ZIP file"). It is open access and de-identified. Keep the file name `mimic-iv-clinical-database-demo-2.2.zip`.
   SHA-256 of the file we used: `97301a03820e8f41af211cf3462ddc19aefe75bbed05f11753859affaafeb8ec`
2. In Google Drive, create a folder `ProjectB` and put the zip and `parameters.xlsx` in it.
3. Open each notebook in Colab, in the order 01, 02, 03, and choose *Runtime → Run all*. Allow Drive access when asked. Results are written to `ProjectB/outputs/`.

### Locally
```bash
pip install -r requirements.txt
# put mimic-iv-clinical-database-demo-2.2.zip in this folder, then:
jupyter nbconvert --to notebook --execute --inplace 01_data.ipynb
jupyter nbconvert --to notebook --execute --inplace 02_model.ipynb
jupyter nbconvert --to notebook --execute --inplace 03_simulation.ipynb
```
Outside Colab the notebooks use the current folder as the project folder. Notebook 03 takes a few minutes (80,000 simulated weeks).

Random draws use the seed 2026 (set in `parameters.xlsx`), so every run gives the same numbers. We re-ran all three notebooks from scratch on 13 December 2026 and every output table matched the saved outputs exactly.

## Expected results (check a re-run against these)

| Quantity | Value | Where |
|---|---|---|
| Admissions / reaching a bed ward | 275 / 250 | 01, Steps 1–3 |
| Bed-ward patient-days | 1,821 | 01, Step 4 |
| ICU stay probability | 0.736 | 01, Step 4 |
| Bed-days per new patient | 7.37 | 01, Step 6 |
| New patients per day Λ | 14 | 01, Step 7 |
| Workbook checks | 42 of 42 pass | 01, Step 8 |
| Model size | 343 variables (315 integer), 140 constraints | 02, Step 3 |
| Planned penalty P50 / P80 / P90 / P95 | 4.68 / 4.68 / 17.81 / 24.81 | 02, Step 5 |
| Solution checks | 40 of 40 pass | 02, Step 7 |
| Average weekly cost B0 / P50 / P80 / P90 / P95 | 80.96 / 77.72 / 73.27 / 72.32 / 71.99 | 03, Step 3 |
| 95% CI of weekly cost P90 − P95 | −0.61 to 1.27 | 03, Step 5 |
| Emergencies without a bed per week, B0 / P90 / P95 | 4.43 / 2.53 / 1.82 | 03, Step 3 |
| Average regret B0 / P50 / P80 / P90 / P95 | 21.61 / 12.15 / 5.05 / 2.54 / 2.83 | 03, Step 8 |
| Average regret, census check (P90 / P95) | 1.73 / 2.63 | 03, Step 10 |

## Repository layout
```
01_data.ipynb, 02_model.ipynb, 03_simulation.ipynb   the three notebooks, with their saved outputs
parameters.xlsx                                       input workbook
outputs/                                              every file the notebooks write
report_figures/make_fig_tradeoff.py                   draws report Figure 4 from outputs/03_results.xlsx
DATA_DICTIONARY.md                                    the MIMIC-IV fields we use and the variables we derive
requirements.txt                                      Python packages
```

## Data
MIMIC-IV Clinical Database Demo v2.2: A. Johnson, L. Bulgarelli, T. Pollard, S. Horng, L. A. Celi and R. Mark, PhysioNet, 2023, doi:10.13026/dp1f-ex47. The demo is not stored in this repository; download it from PhysioNet as above. Only this public, de-identified demo was used.

## Software
Python 3, pandas, NumPy, SciPy, openpyxl, matplotlib, PuLP 2.9.0 with the bundled CBC 2.10.3 solver.
