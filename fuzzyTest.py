import fuzzylite as fl
import numpy as np
from sklearn.preprocessing import MinMaxScaler


#Declaring and Initializing the Fuzzy Engine
engine = fl.Engine(
	name="Simple buyer"
)

#putting rather high numbers to test
std=6
sensitivity=3
lock_range=False
# min=-sensitivity*std
# max=sensitivity*std
min=-1000
max=1000
#Defining the Input Variables (Fuzzification)

engine.input_variables = [
	fl.InputVariable(
    	name="Cross",
    	description="",
    	enabled=True,
    	minimum=min,
    	maximum=max,
    	lock_range=lock_range,
    	terms=[
        	# fl.Triangle("DARK", 0.000, 0.250, 0.500), #Triangular Membership Function defining “Dark”
			fl.Gaussian("crossed_below",mean=-sensitivity*std,standard_deviation=std),
			fl.Gaussian("not_crossed",mean=0,standard_deviation=std),
            fl.Gaussian("crossed_above",mean=sensitivity*std,standard_deviation=std)
    	]
	)
]

#Defining the Output Variables (Defuzzification)
engine.output_variables = [
	fl.OutputVariable(
    	name="Position",
    	description="",
    	enabled=True,
    	minimum=min,
    	maximum=max,
    	lock_range=lock_range,
    	aggregation=fl.Maximum(),
    	defuzzifier=fl.Centroid(200),
    	lock_previous=False,
    	terms=[
			fl.Gaussian("sell", mean=-sensitivity * std, standard_deviation=std),
			fl.Gaussian("hold", mean=0, standard_deviation=std),
			fl.Gaussian("buy", mean=sensitivity * std, standard_deviation=std)
    	]
	)
]
#Creation of Fuzzy Rule Base
engine.rule_blocks = [
	fl.RuleBlock(
    	name="",
    	description="",
    	enabled=True,
    	conjunction=None,
    	disjunction=None,
    	implication=fl.Minimum(),
    	activation=fl.General(),
    	rules=[
        	fl.Rule.create("if Cross is crossed_below then Position is sell", engine),
        	fl.Rule.create("if Cross is not_crossed then Position is hold", engine),
        	fl.Rule.create("if Cross is crossed_above then Position is buy", engine)
    	]
	)
]

engine.input_variable('Cross').value=40
engine.process()
output=engine.output_variable('Position').value
# temp=(output-min)/(max-min)
print(output)