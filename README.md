# Active Cooling for Ground State Preparation

Many problems in physics and computing come down to finding a system's **ground state**, the state where the system has its lowest energy; preparing the ground state is hard in general, even for quantum computers.

**Active cooling:** It works similarly to a refrigerator, or heat bath in general: a few extra qubits, the "fridge," repeatedly pull energy out of the system until it settles into its lowest-energy state. The fridge is simple, with a non-complex ground state we can easily reset to. We simulated it on a the 1-dimensional cyclic Ising model to evaluate its efficiency and see the effect of its parameters on performance.

**Jason Yao**, mentored by Dr. Thomas Cohen at the University of Maryland (June 2025 to January 2026). The method builds on [Ball and Cohen (2023)](https://doi.org/10.1016/j.nuclphysa.2023.122708).

> **Note:** This repository is a cleaned-up version of the original 2025 code and data.

## How active cooling works

![The four steps of a cooling cycle](figures/active_cooling_diagram.png)

Measuring and resetting the fridge is what removes the energy for good. Each cycle can only take out a limited amount, so the process repeats, here up to 1,000 times.

### Key terms

| Term                       | Meaning                                                                                                                                   |
| -------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| **System**                 | What we want to cool: a ring of 4 quantum spins, which act like tiny magnets.                                                             |
| **Fridge**                 | 1 to 4 extra qubits that absorb energy and are reset every cycle.                                                                         |
| **Ground state**           | The system's lowest-energy state, and the goal.                                                                                           |
| **Ising model**            | A standard model of magnetism. Neighboring spins prefer to align (strength $J$), and an outside field pulls on every spin (strength $b$). |
| **Classical model**        | The field points along the same axis as the spins' alignment (z).                                                                         |
| **Transverse-field model** | The field points sideways (x or y), so it competes with the alignment. This is the harder, more quantum case.                             |
| **Success**                | The system has at least a 95% probability of being in its ground state.                                                                   |

## Results

**How to read the plots:** we ran 10,000 trials for each setup, each starting from a random state. Every line shows the **fraction of trials not yet cooled** after a given number of cycles. **Lines that drop faster are better**, and a line that levels off means some trials got stuck.

### 1. How big does the fridge need to be?

![Failure rate for each fridge size in the classical model](figures/classical_fridge_size.png)

_Dashed lines are exponential fits._

- **1 qubit isn't enough.** About 80% of trials failed.
- **2 and 3 qubits perform almost the same.** They nearly always work, typically within about 120 cycles.
- **4 qubits, as large as the system, is far faster.** Half of the trials finished within 16 cycles, and failures dropped faster than the exponential fit.

Stronger alignment between neighbors ($J$) makes cooling slower, because the system can settle with every spin pointing the wrong way:

![Failure rate for different values of J](figures/classical_neighbor_strength.png)

### 2. Does it work on harder models?

With a sideways field along **y**, cooling still works, but it's slower and depends more on the fridge size:

![Failure rate for each fridge size with a y-field](figures/yfield_fridge_size.png)

With a field along **x**, something different happens. On the left, only about half of the trials reach the ground state, however large the fridge is. On the right, we also accept the second-lowest energy level, and nearly every trial with 2 or more fridge qubits succeeds:

![Failure rate for each fridge size with an x-field](figures/xfield_fridge_size.png)

### 3. Why does it get stuck, and can it be fixed?

The x-field model has a symmetry that splits its states into two groups. The ground state is in one, and the second-lowest level is in the other. The original way of connecting the fridge **can't move the system between groups**, so a trial that ends up in the wrong group can only cool to the second-lowest level. Random starting states split about evenly, which gives the 50% limit.

Connecting the fridge through a different operator breaks that restriction, and nearly every trial then reaches the ground state:

![Failure rate for three ways of coupling the fridge](figures/coupling_fix.png)

So the limit came from how the fridge was connected, not from active cooling itself. We tested this with 2,000 trials per line, for one set of energies and a 4-qubit fridge.

## What's in this repository

**The two notebooks**

- **[`1_cooling_simulation.ipynb`](1_cooling_simulation.ipynb): how does it work?** Builds the model, follows a single run, checks the simulation against the saved data, and explains the x-field result.
- **[`2_results.ipynb`](2_results.ipynb): how well does it work?** Makes the figures and a summary table from the saved trials.

**Other files**

- [`cooling.py`](cooling.py): the simulation code used by both notebooks
- [`data/cycles.csv`](data/cycles.csv): cycles needed by every trial. Each column is a setup, and 1000 means the trial hit the limit
- [`data/setups.csv`](data/setups.csv): the settings for each setup, and how confident we are in them
- [`requirements.txt`](requirements.txt): the Python packages you need

## Run it

Download or clone this repository, then run these in its folder:

```bash
pip install -r requirements.txt
jupyter notebook
```

Both notebooks run in under a minute.

## Limitations

- **Small systems.** Everything here uses 4 system spins, because simulating more gets expensive quickly on a regular computer.
- **Simulation only.** There's no hardware noise, and we check success using the exact ground state, which wouldn't be known in a real problem.
- **Some settings are missing.** The original runs didn't record their settings. We recovered matching ones for 12 of the 19 setups, close ones for 4, and none for 3. The saved results themselves are unaffected.
- **Fridge sizes may not be fully comparable.** The recovered settings suggest that some fridge sizes used different energies or evolution times, so not all of the differences come from size alone.
- **The two x-field targets differ slightly.** The ground state target needs a 95% probability. The two-level target needs an overlap of 0.95 with one level, which is a probability of about 90%.

## Reference

Ball, C., & Cohen, T. D. (2023). Boltzmann distributions on a quantum computer via active cooling. _Nuclear Physics A_, 1038. https://doi.org/10.1016/j.nuclphysa.2023.122708
