from django.http import HttpResponse
from django.shortcuts import render
from stockSimulationAndScoring.forms import InputForm
from copy import deepcopy
import datetime



# Create your views here.
# basically handles web pages

class Stock():
 #we save the charts to static files directory
 def __init__(self,name='test',max_drawback=0,avg_profit=0,rate=0,profit_factor=0,avg_pl_percent=0,profits=0,
              chart_src='static/sar.png'):
     self.name = name
     self.max_drawback = max_drawback
     self.avg_profit = avg_profit
     self.rate = rate
     self.profit_factor = profit_factor
     self.avg_pl_percent = avg_pl_percent
     self.profits = profits
     self.chart_src=chart_src

def home_view(request, *arg, **kwargs):
    # this is just used for testing
    # return HttpResponse("<h1>hello!</h1>")
    return render(request, 'home.html', {})

def input_form_view(request):
    input_form=InputForm(request.POST or None)
    context={'form':input_form}
    return render(request, 'input.html', context=context)

def output_view(request, *arg, **kwargs):
    print("the post is")
    print(request.POST)
    # if input_form.is_valid():
    # we would have used the below command if we were saving a model
    # input_form.save()
    print('form received')
    stock_names=request.POST['stock_names'].split(',')
    print("stock names are")
    print(stock_names)
    start_date = datetime.datetime.strptime(request.POST['start_date'], '%Y-%m-%d').date()
    end_date= datetime.datetime.strptime(request.POST['start_date'], '%Y-%m-%d').date()
    period=request.POST['period']
    stocks=[]
    for stock_name in stock_names:
        stocks.append(Stock(name=stock_name))
    #we right the below command to reset the form
    # input_form=InputForm()
    context = {'Stocks':stocks}
    # context={'stock_names':['none','bad','pep','cost','qqq']}
    return render(request, 'output.html', context=context)



