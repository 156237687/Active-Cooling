"""
Active cooling of a 1-dimensional cyclic 4-spin Ising model

Qubits are ordered fridge first, then system
"""
import numpy as np
import qutip as qt

N_SYSTEM = 4
MAX_CYCLES = 1000

# Which system spins each fridge qubit couples to, used for different sizes
COUPLING_ONE = {0: [0, 1, 2, 3]}
COUPLING_DEFAULT = {0: [0, 1, 2], 1: [1, 2, 3], 2: [2, 3, 0], 3: [3, 0, 1]}
COUPLING_THREE_ALT = {0: [0, 1, 2], 1: [1, 2, 3], 2: [2, 3, 0]}

# Pauli matrices
PAULI = {'x': qt.sigmax(), 'y': qt.sigmay(), 'z': qt.sigmaz()}


def pauli_product(n_qubits, paulis):
    """
    Tensor product with the given Paulis, e.g. {0: 'z', 1: 'z'}, and identity elsewhere
    """
    return qt.tensor([PAULI[paulis[i]] if i in paulis else qt.qeye(2) for i in range(n_qubits)])


def system_hamiltonian(field = 'z', J = 0.5, b = 1.0):
    """
    Ising model (cyclic): neighbors interact along z, with an external field along `field` (x, y, or z), specificied by the parameter
    
    Field in the z-direction, and the above J and b values are default
    """
    neighbors = sum(pauli_product(N_SYSTEM, {i: 'z', (i + 1) % N_SYSTEM: 'z'}) for i in range(N_SYSTEM))
    external = sum(pauli_product(N_SYSTEM, {i: field}) for i in range(N_SYSTEM))
    return -J * neighbors - b * external


def fridge_hamiltonian(h):
    """
    Fridge qubits, each simple and non-interacting, exciting qubit i costs 2 * h[i] energy
    """
    return -sum(h[i] * pauli_product(len(h), {i: 'z'}) for i in range(len(h)))


def coupling_hamiltonian(g, coupling):
    """
    Coupling to let energy flow between system and fridge, with g[i] as the strength for fridge qubit i

    Coupling is in the x-direction for all trials but the last in 1_Cooling_Sim.ipynb
    """
    n = len(g) + N_SYSTEM
    return sum(g[i] * pauli_product(n, {i: 'x', n - 1 - j: 'x'}) for i in range(len(g)) for j in coupling[i])


def total_hamiltonian(g, h, field = 'z', J = 0.5, b = 1.0, coupling = None):
    """
    H_tot = H_sys + H_fridge + H_coup

    Field in the z-direction, and the above J and b values are default
    """
    n_fridge = len(g)
    if coupling is None:
        coupling = COUPLING_ONE if n_fridge == 1 else COUPLING_DEFAULT # in case I forget to specify the coupling
    fridge_identity = qt.tensor([qt.qeye(2)] * n_fridge)
    system_identity = qt.tensor([qt.qeye(2)] * N_SYSTEM)
    return (qt.tensor(fridge_identity, system_hamiltonian(field, J, b)) + qt.tensor(fridge_hamiltonian(h), system_identity) + coupling_hamiltonian(g, coupling))


def cycle_operators(H, time):
    """
    One operator per fridge measurement outcome.

    Every cycle starts with the fridge in its ground state, so a whole cycle (evolve, measure
    the fridge, reset) can be reduced to a set of operators acting on the system alone.
    """
    energies, states = np.linalg.eigh(H.full())
    U = (states * np.exp(-1j * energies * time)) @ states.conj().T
    dim = 2 ** N_SYSTEM
    return U[:, :dim].reshape(-1, dim, dim)


def random_states(n, rng):
    """
    Generates random system states, normalized
    """
    dim = 2 ** N_SYSTEM
    psi = rng.normal(size=(dim, n)) + 1j * rng.normal(size=(dim, n))
    return psi / np.linalg.norm(psi, axis=0)


def cool_one_cycle(operators, psi, rng):
    """
    One cycle of the active cooling scheme; returns the new states and the measured outcomes
    """
    candidates = np.tensordot(operators, psi, axes=1)            # (outcome, system, trial)
    probabilities = (np.abs(candidates) ** 2).sum(axis=1)
    cumulative = probabilities.cumsum(axis=0)
    outcome = (rng.random(psi.shape[1]) * cumulative[-1] > cumulative).sum(axis=0)
    outcome = outcome.clip(max=len(operators) - 1)
    psi = candidates[outcome, :, np.arange(psi.shape[1])].T
    return psi / np.linalg.norm(psi, axis=0), outcome


def reached_target(overlaps, target):
    """ 
    overlaps holds |<energy level | state>|, lowest level first.
    """
    if target == 'ground':                 # at least 95% probability of the ground state
        return overlaps[0] ** 2 >= 0.95
    if target == 'lowest two':             # overlap (not probability) of 0.95 with either level
        return overlaps[:2].max(axis=0) >= 0.95
    raise ValueError(target)


def run_trials(n_trials, g, h, time, field = 'z', J = 0.5, b = 1.0, coupling = None, target = 'ground', max_cycles = MAX_CYCLES, seed = None):
    """
    Runs the trial multiple times starting from a random state each time, and returns the number of cycles each trial took

    A value of max_cycles means the trial reached the limit, counted as failure

    Field in the z-direction, and the above J and b values are default, target, max_cycles, seed are also default
    """
    rng = np.random.default_rng(seed)
    operators = cycle_operators(total_hamiltonian(g, h, field, J, b, coupling), time)
    _, levels = np.linalg.eigh(system_hamiltonian(field, J, b).full())
    psi = random_states(n_trials, rng)
    cycles = np.full(n_trials, max_cycles)
    running = np.arange(n_trials)
    for cycle in range(1, max_cycles + 1):
        psi, _ = cool_one_cycle(operators, psi, rng)
        done = reached_target(np.abs(levels.conj().T @ psi), target)
        cycles[running[done]] = cycle
        psi, running = psi[:, ~done], running[~done]
        if len(running) == 0:
            break
    return cycles


def failure_rate(cycles, max_cycles=MAX_CYCLES):
    """
    Fraction of trials still not cooled after 0, 1, ..., max_cycles - 1 cycles
    """
    cycles = np.sort(np.asarray(cycles))
    return 1 - np.searchsorted(cycles, np.arange(max_cycles), side = 'right') / len(cycles)
