import matplotlib.pyplot as plt
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl


def half_gaussian_membership(value, current_mean, current_std, right_sided):
    return list(
        map(lambda x: 1 if (x >= current_mean and right_sided) or (
                x <= current_mean and not right_sided) else fuzz.gaussmf(x, current_mean,
                                                                         current_std), value))


def scale(value, old_min, old_max):
    return (value - old_min) / (old_max - old_min)


# Generate universe variables
std = 0.5
mean = 0
sensitivity = 3
minimum = -std * sensitivity
maximum = std * sensitivity
smallest_position = 0.001
# in reality cross amount has an infinite range but computationally that's not possible
# we would create separate domains but than we would have to use different steps and that would have been confusing
X = np.arange(minimum, maximum, smallest_position)
# New Antecedent/Consequent objects hold universe variables and membership
# functions
# when defining fuzzy variables we define the defuzzification method which by default is centroid
cross = ctrl.Antecedent(X, 'cross')
signal = ctrl.Consequent(X, 'signal')
# Custom membership functions can be built interactively with a familiar,
# Pythonic API
cross['crossed_above'] = half_gaussian_membership(cross.universe, mean + sensitivity * std, std, True)
cross['not_crossed'] = fuzz.gaussmf(cross.universe, mean, std)
cross['crossed_below'] = half_gaussian_membership(cross.universe, mean - sensitivity * std, std, False)
# cross.view()
signal['long'] = half_gaussian_membership(cross.universe, mean + sensitivity * std, std, True)
signal['hold'] = fuzz.gaussmf(cross.universe, mean, std)
signal['short'] = half_gaussian_membership(cross.universe, mean - sensitivity * std, std, False)
# signal.view()
rule1 = ctrl.Rule(cross['crossed_above'], signal['long'])
rule2 = ctrl.Rule(cross['not_crossed'], signal['hold'])
rule3 = ctrl.Rule(cross['crossed_below'], signal['short'])
# rule1.view()
signal_ctrl = ctrl.ControlSystem([rule1, rule2, rule3])
signal_sim = ctrl.ControlSystemSimulation(signal_ctrl, clip_to_bounds=True)
# Pass inputs to the ControlSystem using Antecedent labels with Pythonic API
# Note: if you like passing many inputs all at once, use .inputs(dict_of_data)
signal_sim.input['cross'] = minimum
signal_sim.compute()
output_min = signal_sim.output['signal']
signal_sim.input['cross'] = maximum
signal_sim.compute()
output_max = signal_sim.output['signal']

signal_sim.input['cross'] = 50
signal_sim.compute()
print(scale(signal_sim.output['signal'], output_min, output_max))
signal.view(sim=signal_sim)
