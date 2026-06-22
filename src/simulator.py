import json
from pathlib import Path

import numpy as np
import pandas as pd


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def load_inputs():                  # Load Day 1 model inputs and Sainz benchmark laps
    
    with open(DATA_DIR / "day1_model_inputs.json", "r") as f:
        model_inputs = json.load(f)

    sainz_laps = pd.read_csv(DATA_DIR / "sainz_hard_clean_laps.csv")

    return model_inputs, sainz_laps


def sample_norris_lap_time(rng, model_inputs):      # draws random norris laptime
        
    return rng.normal(
        loc=model_inputs["nor_medium_mean"],
        scale=model_inputs["nor_medium_std"],
    )


def sample_norris_stationary_stop(rng):          # Sample Norris stationary pit-stop time from the lognormal

    return max(1.85, rng.lognormal(mean=np.log(2.616), sigma=0.164))     # there's a physical limit to how fast a pit stop can be, so we floor it at 1.85s


def summarize(values):

    values = np.asarray(values)

    return {
        "percent_undercut_success": float(np.mean(values < 0)),
        "mean": float(np.mean(values)),
        "p2_5": float(np.percentile(values, 2.5)),
        "p97_5": float(np.percentile(values, 97.5)),
    }


def sample_norris_laps(rng, model_inputs, n_laps):         # Simulate n extra Norris medium laps
    
    return rng.normal(
        loc=model_inputs["nor_medium_mean"],
        scale=model_inputs["nor_medium_std"],
        size=n_laps
    )

def simulate_delay_scenario(
    rng,
    model_inputs,
    sainz_laps,
    initial_gap,
    delay_laps,
    norris_in_lap=91.567,
    norris_out_lap=107.513):
    
    """
    Simulate Norris delaying his pit stop by delay_laps.

    norris_out_lap is Norris's real out-lap time, which includes his
    actual stationary pit time. We remove that (model_inputs["nor_real_stationary"])
    to get track-only time, then add a freshly sampled stationary time
    each trial — so stop duration is randomized, not the rest of the lap.

    initial_gap = Sainz time - Norris time, end of lap 24 (Sainz's in-lap
    is 25). Computed once from real timing data, passed in as a constant.
    Positive final_gap = Sainz behind Norris. Negative = Sainz ahead.
    """

    if delay_laps < 0 or delay_laps > 4:           #   we can't assume Norris's laaptime distribution will stay flat for too long!
        raise ValueError("delay_laps must be between 0 and 4, so Norris's in-lap stays within lap 30.")


    norris_extra_laps = sample_norris_laps(rng, model_inputs, n_laps=delay_laps)
    sampled_stationary = sample_norris_stationary_stop(rng)

    simulated_out_lap = (
        norris_out_lap - model_inputs["nor_real_stationary"] + sampled_stationary
    )

    norris_total = model_inputs["nor_25th_lap"] + norris_extra_laps.sum() + norris_in_lap + simulated_out_lap

    first_lap = sainz_laps["LapNumber"].min()
    last_lap_needed = first_lap + delay_laps 
    mask = sainz_laps["LapNumber"] <= last_lap_needed
    sainz_benchmark_laps = sainz_laps[mask]["LapTimeSeconds"].to_numpy()

    sainz_total = sainz_benchmark_laps.sum() + model_inputs["sai_in_lap"] + model_inputs["sai_out_lap"]

    final_gap = initial_gap + sainz_total - norris_total

    return {
        "delay_laps": delay_laps,
        "norris_extra_time": float(norris_extra_laps.sum()),
        "sampled_stationary": float(sampled_stationary),
        "norris_pit_event_time": float(norris_in_lap + simulated_out_lap),
        "sainz_benchmark_time": float(sainz_total),
        "final_gap": float(final_gap),
        "sainz_ahead": final_gap < 0,
    }

def run_monte_carlo(
    model_inputs,
    sainz_laps,
    initial_gap,
    delay_laps,
    n_simulations=10_000,
    seed=42):
    
    rng = np.random.default_rng(seed)

    results = [
        simulate_delay_scenario(
            rng=rng,
            model_inputs=model_inputs,
            sainz_laps=sainz_laps,
            initial_gap=initial_gap,
            delay_laps=delay_laps,
        )
        for _ in range(n_simulations)
    ]

    return pd.DataFrame(results)