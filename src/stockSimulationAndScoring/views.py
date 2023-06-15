from django.http import HttpResponse
from django.shortcuts import render
from stockSimulationAndScoring.forms import InputForm
from datetime import datetime
from stockSimulationAndScoring.logic.main import runner
from trydjango.settings import BASE_DIR
import os
import pickle as pick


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
    if input_form.is_valid():
        print('form is valid')
        # we would have used the below command if we were saving a model
        # input_form.save()
        # we do the below command to reset the form
        # input_form=InputForm()
    else:
        # this is not necessarily used because the form itself prints out errors
        print(input_form.errors)

    with open(os.path.join(BASE_DIR,'stockSimulationAndScoring/static/nasdaq_tickers'), "rb") as fp:
        nasdaq_symbols = pick.load(fp)
    context={'form':input_form,'symbols':nasdaq_symbols}
    return render(request, 'input.html', context=context)

def output_view(request, *arg, **kwargs):
    print("the post is")
    print(request.POST)
    start_date = datetime.strptime(request.POST['start_date'], '%Y-%m-%d').date()
    end_date= datetime.strptime(request.POST['current_date'], '%Y-%m-%d').date()
    delta = end_date - start_date
    # symbols=request.POST['symbols']
    simulation=True if 'simulation' in request.POST.keys() else False
    profile = {"output": {"window": int(request.POST['window'])
        ,'interval': request.POST['interval'],'period': delta.days}}
    stats=runner(list_of_symbols=request.POST.getlist('symbols'),profile=profile,simulation=simulation,end_date=end_date,
                 precision=int(request.POST['precision']),return_csv=False,save_plot=True,comment=True)
    print('stats are')
    print(stats)
    # stats=[{'symbol':symbol,'profit':0}for symbol in symbols ]
    context = {'stats':stats}
    return render(request, 'output.html', context=context)







