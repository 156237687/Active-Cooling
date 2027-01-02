# Active Cooling for Ground State Preparation

Many problems in physics and computing come down to finding a system's ground state, the state where the system has its lowest energy; preparing the ground state is hard in general (QMA-complete), even for quantum computers.

**Active cooling:** The algorithm relaxes a system in energy works to a refrigerator, or heat bath in general: a few extra qubits, the "fridge," repeatedly pull energy out of the system until it settles into its lowest-energy state. The fridge is simple, with a non-complex ground state we can easily reset to. We simulated it on a the 1-dimensional cyclic Ising model to evaluate its efficiency and see the effect of its parameters on performance.

**Jason Yao**, mentored by Dr. Thomas Cohen at the University of Maryland (June 2025 to January 2026). The method builds on [Ball and Cohen (2023)](https://doi.org/10.1016/j.nuclphysa.2023.122708).

> **Note:** This repository is a cleaned-up version of the original 2025 code, data, and report.

## How Active Cooling Works

![The four steps of a cooling cycle](figures/active_cooling_diagram.png)

*Diagram taken from [Ball and Cohen (2023)](https://doi.org/10.1016/j.nuclphysa.2023.122708)*

First, we couple the system with the low-energy fridge, allowing energy to flow from the system to the fridge. Then, we decouple the two to measure and reset the fridge to its simple ground state, removing excess energy for good from the overall system-fridge environment. Each cycle can only decrease the energy by a limited amount, so we iterate the cycle.

### Key terms

| Term                       | Meaning                                                                                                                                   |
| -------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| **System**                 | The thing we want to cool: our toy system will be a ring of 4 quantum spins (the Ising model).                                                             |
| **Fridge**                 | 1 to 4 ancillary qubits that are independent and non-interacting; they intake energy from the system and are reset by us every cycle.              |
| **Ground state**           | A system's lowest-energy state, the goal.                                                                                           |
| **Ising model**            | A model of magnetism, where neighboring spins prefer to align in the same direction (nearest-neighbor interactions, strength $J$), while an external magnetic field also pulls on every spin (with strength $b$). |
| **Classical model**        | The external field points along the same direction as the spins' alignment (thus both z in our case).                                                                         |
| **Transverse-field model** | The external field points sideways (x or y), competing with the alignment of the spins (this is the more complex case).                            |
| **Success**                | We define it to be when the system has at least a 95% probability of being observed in its ground state.                                                                   |

## Results

We ran 10,000 trials for each setup, each starting from a random state. Every line shows the fraction of trials not yet cooled (aka failure rate) after a given number of cycles (x-axis). Lines that decay faster thus indicate more rapid convergence to the ground state, and a line that levels off means some trials got stuck and could not reach the ground state after some amount of trials.

### 1. How Does Fridge Size Impact Performance?

![Failure rate for each fridge size in the classical model](figures/classical_fridge_size.png)

(Dashed lines are exponential fits.)

- **1 qubit is insufficient**: About 80% of trials failed, and could not reach the ground state within 1000 cycles of the algorithm.
- **2 and 3 qubits perform about the same**: They nearly always work, typically within about 120 cycles, and follow tightly with their exponential fits.
- **A fridge size of 4 qubits, as large as the system, is very efficient**: Half of the trials finished within just 16 cycles, and the failure rate dropped even faster than the exponential fit.

We now investigate, still with the classical Ising model, how varying the parameters (nearest-neighbor interactions and field strength) affect the algorithm's efficiency. Stronger nearest-neighbor interactions ($J$) makes cooling slower, because the system can settle with every spin pointing the wrong way, which will be more and more similar in energy to the ground state as $J$ increases more relative to $b$. From there, it takes $4J-2b$ energy to flip one spin to the desired alignment (as per the classical Ising model):

![Failure rate for different values of J](figures/classical_coupling_strength.png)

### 2. Transverse-Field Ising Model

With the transverse field along the **y** direction, the cooling scheme still works, but we observe that it's slower and more dependent on the fridge size:

![Failure rate for each fridge size with a y-field](figures/yfield_fridge_size.png)

With the transverse field along the  **x** direction, we observe something interesting. On the left, we see that only about half of the trials reach the ground state, regardless of fridge size. On the right, we also accept the second-lowest energy level as a success, and observe that nearly every trial with 2 or more fridge qubits succeeds, with very good efficiency:

![Failure rate for each fridge size with an x-field](figures/xfield_fridge_size.png)

### 3. Why Does it Get Stuck?

The x-field model has a symmetry with the system + fridge + coupling Hamiltonian that splits its states into two groups. The ground state is in one, and the second-lowest level is in the other. The original way of coupling the system and fridge can't move the system between groups (we say that the total Hamiltonian, as described above, commutes with a certain parity operator), so a state that starts in one can't end up in the other. About 50% land in either one (we use random initial states), so about half of the trials can only ever cool to the second-lowest energy level, forever stuck in the wrong parity. :(

Coupling the fridge with a different operator, however breaks that restriction (by breaking the conserved symmetry/parity), and we recover that nearly every trial can now reach the true ground state with sufficient fridge size:

![Failure rate for three ways of coupling the fridge](figures/coupling_fix.png)

We observe that the 50% limit came from an issue with the fridge coupling scheme, and conclude that the coupling must be taken into consideration when running the algorithm.

## Repo Contents

**Notebooks**

- [`src/1_Cooling_Sim.ipynb`](src/1_Cooling_Sim.ipynb): Builds the model, shows a single run as a demonstration, and explains the x-field result.
- [`src/2_Results.ipynb`](src/2_Results.ipynb): Makes the figures and a summary table from compiled, saved trials.

**Other files**

- [`report/Active_Cooling_Paper.pdf`](report/Active_Cooling_Paper.pdf): written report on the research
- [`src/cooling.py`](src/cooling.py): the simulation code used by both notebooks, with function definitions
- [`requirements.txt`](requirements.txt): required Python packages
- [`data/cycles.csv`](data/cycles.csv): cycles needed by every trial, with each column as a separate setup. This is saved data from my running different setups, plotted, which was used in [`report/Active_Cooling_Paper.pdf`](report/Active_Cooling_Paper.pdf)
- [`data/setups.csv`](data/setups.csv): the settings for each setup I used for the data.

**NOTE**: I am not 100% certain on all of the parameters being the exact same as the ones used for the data in this repo, but they should be pretty similar; you may even find better results yourself if you play around and tweak some of the parameters!

## How to Run

Download or clone this repository, then run these in its folder:

```bash
pip install -r requirements.txt
jupyter notebook
```

## Future Directions

- **Small systems:** Everything we test here is with 4 system spins, because simulating larger significant gets expensive quickly (grows exponentially) on a classical computer.
- **Simulation only:** There's no hardware noise, and we check success using the exact ground state, which wouldn't be necessarily known in a real problem, and neither would be possible on an actual quantum computer.

## Reference

Ball, C., & Cohen, T. D. (2023). Boltzmann distributions on a quantum computer via active cooling. _Nuclear Physics A_, 1038. https://doi.org/10.1016/j.nuclphysa.2023.122708
