# F1 Undercut Monte Carlo Simulation

Monte Carlo analysis of a Formula 1 undercut scenario from the 2024 Abu Dhabi Grand Prix.

## Project question

> What if Lando Norris had delayed his pit stop by 0–4 additional laps while Carlos Sainz had already stopped?

The goal is to estimate how often Sainz would have completed a successful undercut — defined as exiting the pit lane ahead of Norris — under different delay scenarios.

## Case selection

The original idea was to use Barcelona 2026, but suitable FastF1 race data was not available at the time of the project.

I therefore selected Abu Dhabi 2024, where the Norris–Sainz pit sequence provides a clean and data-supported undercut case study.

- Race: Abu Dhabi Grand Prix 2024
- Drivers: Lando Norris vs Carlos Sainz
- Real sequence: Sainz pitted first, Norris responded one lap later
- Counterfactual: Norris delays his response by 0–4 additional laps

## Method

The simulation starts from the observed race gap before the pit sequence and models what happens if Norris remains on track for additional laps before stopping.

The model combines:

- FastF1 race timing data
- Norris's observed medium-tyre pace before his stop
- Sainz's observed hard-tyre pace after his stop
- Randomized pit-stop stationary time sampled from Norris/McLaren pit stops earlier in the 2024 season

Each delay scenario is simulated thousands of times using Monte Carlo methods.

## Key modeling decisions

### Norris medium-tyre pace

Norris's medium-tyre stint showed nearly constant pace in the relevant window. A linear degradation trend was tested, but the estimated effect was small and statistically weak. Extrapolating that trend would have produced changes smaller than the natural lap-to-lap variability.

Therefore, additional Norris laps are modeled as:

```text
lap time = mean medium pace + Gaussian noise
```

This avoids introducing a degradation parameter that the data does not clearly support.

### Sainz hard-tyre pace

Sainz's actual observed post-stop laps are used as a fixed benchmark. This is a deliberate simplification: it assumes Sainz's pace would not materially change if Norris stayed out longer. In this race that assumption is reasonable because Sainz's strategy was already set and the analysed pit window is short.

### Pit-stop stationary time

Pit-stop stationary time is modeled using Norris's McLaren stops from Bahrain through Qatar 2024 (n=34, Abu Dhabi excluded to avoid outcome leakage). The data ranged from 2.11s to 4.04s with mean 2.65s and std 0.48s — right-skewed, with most stops in the low 2s and occasional slow outliers.

Stationary time is sampled from **Lognormal(μ=0.962, σ=0.164)**. A Normal fit is statistically comparable at this sample size, but lognormal better captures the hard lower bound and slow-stop tail.

## Results

The simulation suggests Norris's real pit timing was close to optimal. Waiting even two extra laps would have made the undercut a genuine risk; three laps would have made it nearly certain.

| Additional delay | Sainz undercut probability |
|------------------|----------------------------|
| 0 laps           | very low                   |
| 1 lap            | very low                   |
| 2 laps           | ~37%                       |
| 3 laps           | ~96%                       |
| 4 laps           | almost certain             |

Main output: `outputs/success_probability_by_delay.png`

## Repository structure

```text
notebooks/
  01_abu_dhabi_2024_analysis.ipynb
src/
  simulator.py
data/
  day1_model_inputs.json
  norris_medium_clean_laps.csv
  sainz_hard_clean_laps.csv
outputs/
  success_probability_by_delay.png
  undercut_histogram_delay2.png
  undercut_histogram_delay3.png
```

## How to run

Requires Python 3.11 or 3.12 (FastF1 wheel compatibility).

Install dependencies:

```bash
pip install -r requirements.txt
```

Open the notebook:

```bash
jupyter notebook notebooks/01_abu_dhabi_2024_analysis.ipynb
```

## Limitations

This is a focused pit-window simulation, not a full race-strategy engine. The model does not explicitly simulate traffic effects, safety cars, weather, changing track conditions, team decision feedback, or alternative Sainz strategies.

The objective is to isolate a single strategic decision and quantify the uncertainty around the undercut outcome.