
class Value_not_in_range(Exception):
    def __init__(self,below_range):
        super(Value_not_in_range, self).__init__("value is not in range")
        self.below_range=below_range

def exception_test(input):
    if input==None:raise Value_not_in_range(below_range=False)


input=None
try:
    exception_test(input)
except Value_not_in_range as e:
    print(e.args[0])
    pass



