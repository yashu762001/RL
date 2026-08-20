### MDP Value Iteration and Policy Iteration

import numpy as np
from riverswim import RiverSwim

np.set_printoptions(precision=3)

def bellman_backup(state, action, R, T, gamma, V):
    """
    Perform a single Bellman backup.

    Parameters
    ----------
    state: int
    action: int
    R: np.array (num_states, num_actions)
    T: np.array (num_states, num_actions, num_states)
    gamma: float
    V: np.array (num_states)

    Returns
    -------
    backup_val: float
    """
    backup_val = 0.
    backup_val+=R[state][action]
    # if action==0:
    #     if state!=0:
    #         backup_val+=gamma*(T[state][action][state-1]*V[state-1])

    #     elif state==0:
    #         backup_val+=gamma*(T[state][action][state]*V[state])

    # else:
    #     if state!=0 and state!=len(R)-1:
    #         backup_val+=gamma*(T[state][action][state+1]*V[state+1] + T[state][action][state]*V[state] + T[state][action][state-1]*V[state-1])

    #     elif state==0:
    #         backup_val+=gamma*(T[state][action][state]*V[state] + T[state][action][state+1]*V[state+1])

    #     else:
    #         backup_val+=gamma*(T[state][action][state]*V[state] + T[state][action][state-1]*V[state-1])

    backup_val+=gamma*np.dot(T[state][action], V)
    ############################
    # YOUR IMPLEMENTATION HERE #

    ############################

    return backup_val

def policy_evaluation(policy, R, T, gamma, tol=1e-3):
    """
    Compute the value function induced by a given policy for the input MDP
    Parameters
    ----------
    policy: np.array (num_states)
    R: np.array (num_states, num_actions)
    T: np.array (num_states, num_actions, num_states)
    gamma: float
    tol: float

    Returns
    -------
    value_function: np.array (num_states)
    """
    num_states, num_actions = R.shape
    value_function = np.zeros(num_states)
    while(True):
        new_value_func = value_function.copy()
        for state in range(num_states):
            new_value_func[state] = bellman_backup(state, policy[state], R, T, gamma, value_function)

        if max(abs(new_value_func - value_function)) < tol:
            value_function = new_value_func.copy()
            break

        value_function = new_value_func.copy()

    ############################
    # YOUR IMPLEMENTATION HERE #

    ############################
    return value_function


def policy_improvement(policy, R, T, V_policy, gamma):
    """
    Given the value function induced by a given policy, perform policy improvement
    Parameters
    ----------
    policy: np.array (num_states)
    R: np.array (num_states, num_actions)
    T: np.array (num_states, num_actions, num_states)
    V_policy: np.array (num_states)
    gamma: float

    Returns
    -------
    new_policy: np.array (num_states)
    """
    num_states, num_actions = R.shape
    new_policy = np.zeros(num_states, dtype=int)

    for state in range(num_states):
        bellman_backup_left = bellman_backup(state, 0, R, T, gamma, V_policy)
        bellman_backup_right = bellman_backup(state, 1, R, T, gamma, V_policy)

        if bellman_backup_right > bellman_backup_left:
            new_policy[state] = 1

        else:
            new_policy[state] = 0 

    ############################
    # YOUR IMPLEMENTATION HERE #

    ############################
    return new_policy


def policy_iteration(R, T, gamma, tol=1e-3):
    """Runs policy iteration.

    You should call the policy_evaluation() and policy_improvement() methods to
    implement this method.
    Parameters
    ----------
    R: np.array (num_states, num_actions)
    T: np.array (num_states, num_actions, num_states)
    gamma: float
    tol: float

    Returns
    -------
    V_policy: np.array (num_states)
    policy: np.array (num_states)
    """
    num_states, num_actions = R.shape
    V_policy = np.zeros(num_states)
    policy = np.zeros(num_states, dtype=int)

    while(True):
        new_policy = policy_improvement(policy, R, T, V_policy, gamma)
        tmp_policy = policy_evaluation(new_policy, R, T, gamma)

        if max(abs(new_policy - policy)) < tol:
            V_policy = tmp_policy.copy()
            policy = new_policy.copy()
            break

        V_policy = tmp_policy.copy()
        policy = new_policy.copy()


    ############################
    # YOUR IMPLEMENTATION HERE #

    ############################
    return V_policy, policy


def value_iteration(R, T, gamma, tol=1e-3):
    """Runs value iteration.
    Parameters
    ----------
    R: np.array (num_states, num_actions)
    T: np.array (num_states, num_actions, num_states)
    gamma: float
    tol: float

    Returns
    -------
    value_function: np.array (num_states)
    policy: np.array (num_states)
    """
    num_states, num_actions = R.shape
    value_function = np.zeros(num_states)
    policy = np.zeros(num_states, dtype=int)

    while(True):
        new_value_function = value_function.copy()
        new_policy = policy.copy()
        for state in range(num_states):
            bellman_backup_left = bellman_backup(state, 0, R, T, gamma, value_function)
            bellman_backup_right = bellman_backup(state, 1, R, T, gamma, value_function)

            if bellman_backup_left > bellman_backup_right:
                new_value_function[state] = bellman_backup_left
                new_policy[state] = 0

            else:
                new_value_function[state] = bellman_backup_right
                new_policy[state] = 1

        
        if max(abs(new_value_function - value_function)) < tol:
            value_function = new_value_function.copy()
            policy = new_policy.copy()
            break

        value_function = new_value_function.copy()
        policy = new_policy.copy()
    ############################
    # YOUR IMPLEMENTATION HERE #

    ############################
    return value_function, policy


# Edit below to run policy and value iteration on different configurations
# You may change the parameters in the functions below
if __name__ == "__main__":
    SEED = 1234

    RIVER_CURRENT = 'WEAK'
    assert RIVER_CURRENT in ['WEAK', 'MEDIUM', 'STRONG']
    env = RiverSwim(RIVER_CURRENT, SEED)

    R, T = env.get_model()
    discount_factor = 0.99

    print("\n" + "-" * 25 + "\nBeginning Policy Iteration\n" + "-" * 25)

    V_pi, policy_pi = policy_iteration(R, T, gamma=discount_factor, tol=1e-3)
    print(V_pi)
    print([['L', 'R'][a] for a in policy_pi])

    print("\n" + "-" * 25 + "\nBeginning Value Iteration\n" + "-" * 25)

    V_vi, policy_vi = value_iteration(R, T, gamma=discount_factor, tol=1e-3)
    print(V_vi)
    print([['L', 'R'][a] for a in policy_vi])
