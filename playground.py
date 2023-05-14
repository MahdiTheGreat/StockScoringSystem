

def exception_test(input):
    if input==None:raise Exception("input is none")


input=None
try:
    exception_test(input)
except Exception as e:
    print(e)



