from django.http import HttpResponse
from django.shortcuts import render
from forms import InputForm
from datetime import datetime
from src.main import simulator



# Create your views here.
# basically handles web pages

# we can use vars to convert stats object into dict for context
class Symbol():
 #we save the charts to static files directory
 def __init__(self,name='test',max_drawback=0,avg_profit=0,rate=0,profit_factor=0,avg_pl_percent=0,profits=0,
              chart_src='sar.png',comment='Buy'):
     self.name = name
     self.max_drawback = max_drawback
     self.avg_profit = avg_profit
     self.rate = rate
     self.profit_factor = profit_factor
     self.avg_pl_percent = avg_pl_percent
     self.profits = profits
     # we do the below command because url uses forward slash
     self.chart_src=chart_src
     self.comment=comment

def home_view(request, *arg, **kwargs):
    # this is just used for testing
    # return HttpResponse("<h1>hello!</h1>")
    return render(request, 'home.html', {})

def input_form_view(request):
    # the reason we initialize input form with request is because we actually want to feed data into the form and
    # use built in form validation of django. if we didn't initialize it with anything, it would just render
    # html form without any validation
    # django has the benefit of security as well as if a user changes the html form in a way that some inputs are
    # not required, or changes the type of input, django still doesn't allow the form data to pass.
    # the reason none is used is when there is no data, we want to render an empty form
    input_form=InputForm(request.POST or None)
    print('input form is ')

    if input_form.is_valid():
        print('form is valid')
        # we would have used the below command if we were saving a model
        # input_form.save()
        # we do the below command to reset the form
        input_form=InputForm()
    else:
        # this is not necessarily used because the form itself prints out errors
        print(input_form.errors)
    context={'form':input_form}
    return render(request, 'input.html', context=context)

def output_view(request, *arg, **kwargs):
    print("the post is")
    print(request.POST)
    symbols=request.POST['symbols'].split(',')
    symbols=list(set(map(lambda x:x.strip(),symbols)))
    start_date = datetime.strptime(request.POST['start_date'], '%Y-%m-%d').date()
    end_date= datetime.strptime(request.POST['start_date'], '%Y-%m-%d').date()
    delta = end_date - start_date
    interval=request.POST['interval']
    precision=request.POST['precision']
    window = request.POST['window']
    # stats=simulator(list_of_symbols=stock_names,profile={"output_view": {"window":window,'interval':interval,
    #                                                                      'period':delta.days}},
    #                 end_date=end_date,precision=precision)
    # print(stats)

    symbols_list=[]
    for symbol in symbols:
        symbols_list.append(symbol(name=symbol))
    #we right the below command to reset the form
    # input_form=InputForm()
    context = {'Symbols':symbols_list}
    # context={'stock_names':['none','bad','pep','cost','qqq']}
    return render(request, 'output.html', context=context)



