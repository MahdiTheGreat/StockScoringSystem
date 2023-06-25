from django import forms
from datetime import datetime,timedelta
from pytz import timezone
import pickle as pick
from djangoConfigs.settings import BASE_DIR
import os


#if we wanted to save a model to a database we would have used forms.ModelForm
# basically model form is the same as form except
class InputForm(forms.Form):

    # symbols=forms.CharField(help_text='input the symbols of Nasdaq stocks seperated by commas')
    #
    # with open(os.path.join(BASE_DIR,'stockSimulationAndScoring/static/nasdaq_tickers'), "rb") as fp:
    #     nasdaq_symbols = pick.load(fp)
    #
    # symbol_choices=((symbol,symbol) for symbol in nasdaq_symbols)
    #
    # symbols_select=forms.MultipleChoiceField(
    #     choices=symbol_choices,
    #     initial=0,
    #     widget = forms.SelectMultiple(),
    #     required=False,
    #     label='symbols_select',
    #     help_text="or select symbols here"
    # )

    simulation=forms.BooleanField(required=False)

    start_date=forms.DateField(help_text='input the start date of the simulation in the form of yyyy-MM-dd')

    current_date=forms.DateField(help_text='input the current date in the form of yyyy-MM-dd')

    window=forms.IntegerField(help_text='enter the size of the window')

    interval_choices = (
        ("1min", "1min"),
        ("5min", "5min"),
        ("15min", "15min"),
        ("30min", "30min"),
        ("60min", "60min"),
        ("1day", "1day"),
    )

    interval=forms.ChoiceField(choices=interval_choices,help_text="select the interval or the rate of sampling")

    precision=forms.IntegerField(help_text='enter the degree of precision eg 4 would make the precision 0.0001')

    def validation_checker(self):
        start_date = datetime.strptime(self.cleaned_data.get("start_date"), '%Y-%m-%d').date()
        end_date = datetime.strptime(self.cleaned_data.get("end_date"), '%Y-%m-%d').date()
        delta = end_date - start_date
        if delta <= timedelta(days=0) or delta.days<=self.cleaned_data.get("window"):
            raise forms.ValidationError('inputted date is not valid')

    def clean_start_date(self):
        self.validation_checker()

    def clean_end_date(self):
        end_date = datetime.strptime(self.cleaned_data.get("end_date"), '%Y-%m-%d').date()
        delta = datetime.now(timezone('America/New_York')).date()-end_date
        if delta <= timedelta(days=0):
            raise forms.ValidationError('the end date must be in the past')
        self.validation_checker()

    def clean_window(self):
        if self.cleaned_data.get("window")<=0:
            raise forms.ValidationError('window must be greater than zero')
        self.validation_checker()

    def clean_precision(self):
        if self.cleaned_data.get("precision")<=0:
            raise forms.ValidationError('precision must be greater than zero')

    # period=forms.RadioSelect(choices=("1min","5min","15min","30min","60min")).set_value="1min"
    # class Meta:
    #     fields =['name']
