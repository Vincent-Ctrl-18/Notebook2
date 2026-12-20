"""Numerical checks for the MDP, bandit, policy and TD examples in lecture 10."""

from collections import defaultdict

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal


def epsilon_greedy(count, best, epsilon):
    probabilities = np.full(count, epsilon / count)
    probabilities[best] += 1 - epsilon
    return probabilities


def softmax(values, temperature):
    weights = np.exp(np.asarray(values) / temperature)
    return weights / weights.sum()


def new_mean(old, count, reward):
    return (old * count + reward) / (count + 1)


def discounted(rewards, gamma):
    return np.dot(rewards, gamma ** np.arange(len(rewards)))


def td(old, reward, future, gamma, alpha):
    target = reward + gamma * future
    error = target - old
    return target, error, old + alpha * error


# Example 10.1: p.16 environmental probabilities and rewards.
transitions = [
    [(0.5, -1), (0.5, 1)], [(0.4, -1), (0.6, -100)],
    [(0.6, 1), (0.4, 1)], [(0.6, -1), (0.4, 1)],
    [(0.6, -1), (0.4, -100)], [(0.6, 1), (0.4, -1)],
    [(1, -100)], [(1, -100)],
]
for edges in transitions:
    assert_allclose(sum(probability for probability, _ in edges), 1)
assert_allclose([sum(p * r for p, r in edges) for edges in transitions[:2]], [0, -60.4])

# Example 10.2 and Q2: arm probabilities and a sample-mean update.
assert_allclose(epsilon_greedy(3, 0, 0.3), [0.8, 0.1, 0.1])
assert_allclose(softmax([1, 0, 0], 1), [0.576116885, 0.211941558, 0.211941558])
assert_allclose(new_mean(1, 2, 4), 2)
assert_allclose(epsilon_greedy(4, 0, 0.2), [0.85, 0.05, 0.05, 0.05])
assert_allclose(softmax([3, 3, 3, 3], 0.9), np.full(4, 0.25))

# Example 10.3 and Q3: the course's T-step mean and discounted sum.
assert_allclose([np.mean([2, -1, 4]), discounted([2, -1, 4], 0.5)], [5 / 3, 2.5])
assert_allclose([np.mean([-2, 6]), discounted([-2, 6], 0.8)], [2, 2.8])


def evaluate_deterministic(policy, rewards, transition, gamma):
    states = np.arange(len(policy))
    value = np.linalg.solve(np.eye(len(policy)) - gamma * transition[states, policy],
                            rewards[states, policy])
    action_value = rewards + gamma * (transition @ value)
    return value, action_value


# Example 10.4: stop / continue, states A, B and terminal.
rewards = np.array([[2, 0], [0, 3], [0, 0]])
transition = np.eye(3)[np.array([[2, 1], [2, 1], [2, 2]])]
policy = np.array([0, 0, 0])
policy_trace = [
    ([2, 0, 0], [[2, 0], [0, 3], [0, 0]], [0, 1, 0]),
    ([2, 6, 0], [[2, 3], [0, 6], [0, 0]], [1, 1, 0]),
    ([3, 6, 0], [[2, 3], [0, 6], [0, 0]], [1, 1, 0]),
]
for expected_value, expected_q, expected_next in policy_trace:
    value, action_value = evaluate_deterministic(policy, rewards, transition, 0.5)
    assert_allclose(value, expected_value)
    assert_allclose(action_value, expected_q)
    improvement = action_value.argmax(axis=1)
    assert_array_equal(improvement, expected_next)
    stable = np.array_equal(policy, improvement)
    policy = improvement
assert stable
one_step = rewards.max(axis=1)
assert_allclose(one_step, [2, 3, 0])
two_step = (rewards + transition @ one_step) / 2
assert_allclose(two_step[0], [1, 1.5])
assert two_step[0].argmax() != rewards[0].argmax()

# Q4–Q5: both levels of expectation and two policy iterations.
q_a = np.dot([0.25, 0.75], np.array([2, 0]) + 0.5 * np.array([4, 2]))
assert_allclose(q_a, 1.75)
assert_allclose(np.dot([0.4, 0.6], [q_a, 3]), 2.5)
assert np.argmax([q_a, 3]) == 1
rewards = np.array([[3, 2], [0, 0]])
transition = np.eye(2)[np.array([[1, 0], [1, 1]])]
for policy, expected_value, expected_q in [(np.array([0, 0]), 3, [3, 3.5]),
                                           (np.array([1, 0]), 4, [3, 4])]:
    value, action_value = evaluate_deterministic(policy, rewards, transition, 0.5)
    assert_allclose(value[0], expected_value)
    assert_allclose(action_value[0], expected_q)
    assert action_value[0].argmax() == 1

# Example 10.5 and Q6–Q7: course MC suffix averages and importance ratios.
trajectories = [([("S", "a"), ("U", "b")], [2, -1]), ([("S", "a"), ("U", "c")], [-2, 4])]
returns = defaultdict(list)
for visits, rewards in trajectories:
    for t, pair in enumerate(visits):
        returns[pair].append(np.mean(rewards[t:]))
assert_allclose(returns["S", "a"], [0.5, 1])
assert_allclose([np.mean(samples) for samples in returns.values()], [0.75, -1, 4])
ratio = 1 / 0.8
assert_allclose(ratio, 1.25)
assert_allclose(np.mean(np.array([-2, 4]) * [1, ratio]), 1.5)
r = [1, 2, 6]
assert_allclose([np.mean(r[i:]) for i in range(len(r))], [3, 4, 6])
assert_allclose(new_mean(2, 3, 3), 2.25)
assert_allclose(np.array([1, 0]) / [0.6, 0.4], [5 / 3, 0])

# Example 10.6 and Q8–Q9: same transitions, different update targets.
action_values = [4, 1]
assert_allclose(td(2, 1, action_values[1], 0.8, 0.5), [1.8, -0.2, 1.9])
assert_allclose(td(2, 1, max(action_values), 0.8, 0.5), [4.2, 2.2, 3.1])
assert_allclose(td(5, 2, 0, 0.95, 0.2), [2, -3, 4.4])
assert_allclose(td(0, 0, 2, 0.9, 0.5), [1.8, 1.8, 0.9])
assert_allclose(td(0, 0, 5, 0.9, 0.5), [4.5, 4.5, 2.25])

# Example 10.7 and Q10: linear state and action features.
x = np.array([2, -1])
one_hot_second = np.eye(3)[1]
features = np.concatenate([x, one_hot_second])
assert_array_equal(features, [2, -1, 0, 1, 0])
assert_allclose(np.dot([0.5, 2], x), -1)
assert_allclose(np.dot([0.5, 2, 0.1, 0.4, -0.2], features), -0.6)
assert len(np.concatenate([np.zeros(4), np.eye(3)[0]])) == 7



def check_reader_examples():
    immediate = np.array([sum(p*r for p,r in row) for row in transitions]).reshape(4, 2)
    assert_allclose(immediate, [[0, -60.4], [1., -.2], [-40.6, .2], [-100., -100.]])
    policy = np.array([.8, .2])
    joint = [policy[k]*p for k, row in enumerate(transitions[:2]) for p, _ in row]
    assert_allclose(joint, [.4,.4,.08,.12])
    assert_allclose([joint[0]+joint[2], immediate[0] @ policy], [.48,-12.08])
    best = immediate.max(axis=1)
    assert_allclose(best, [0.,1.,.2,-100.])
    def backup(continuation):
        return np.array([sum(p*(r+continuation[state])/2 for (p,r),state in zip(row,states))
                         for row,states in zip(transitions[:2], ((0,1),(0,3)))])
    assert_allclose(backup(best), [.25, -60.2])
    terminal = best.copy()
    terminal[-1] = 0.
    assert_allclose(backup(terminal), [.25, -30.2])
    assert_allclose((backup(terminal)-backup(best))[1], 30.)
    for actual, greedy in ((1,4), (4,4), (0,0)):
        for gamma in np.arange(10)/10:
            for alpha in np.arange(11)/10:
                a = td(2,1,actual,gamma,alpha)[2]
                q = td(2,1,greedy,gamma,alpha)[2]
                assert_allclose(q-a, alpha*gamma*(greedy-actual), atol=1e-12)
    params = np.array([.5, 2.])
    test_x = np.array([2., -1.])
    gradient = (params @ test_x - 1.) * test_x
    updated = params - .1*gradient
    assert_allclose(gradient, [-4.,2.])
    assert_allclose(updated, [.9,1.8])
    assert_allclose([updated @ test_x,params[0],updated[0]], [0.,.5,.9])


def check_chapter_variants():
    r = np.array([2., -1., 4.])
    assert r[1:].mean() == 1.5 and (r[0]+2*r[1:].mean())/3 == r.mean() == 5/3
    assert discounted(r[1:], .5) == 1 and discounted(r, .5) == r[0]+.5*discounted(r[1:], .5) == 2.5
    rewards = np.array([sum(p*v for p, v in edges) for edges in transitions[2:6]]).reshape(2, 2)
    assert_allclose(rewards, [[1, -.2], [-40.6, .2]])
    assert_allclose(rewards.mean(axis=0), [-19.8, 0], atol=1e-14)
    assert_allclose(rewards.max(axis=1).mean()-rewards.mean(axis=0).max(), .6)
    assert_allclose(np.array([8, 2]) * np.array([1, 0])/np.array([.8, .2]), [10, 0])


check_chapter_variants()
check_reader_examples()
print("Lecture 10: MDP transitions, bandit, Bellman, policy iteration, MC, TD, and features passed.")
