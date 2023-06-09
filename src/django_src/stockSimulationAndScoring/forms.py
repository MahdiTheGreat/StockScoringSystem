from django import forms
from datetime import datetime,timedelta
from pytz import timezone

#if we wanted to save a model to a database we would have used forms.ModelForm
# basically model form is the same as form except
class InputForm(forms.Form):
    symbols=forms.CharField(help_text='input the symbols of stocks seperated by commas')
    start_date=forms.DateField(help_text='input the start date of the simulation in the form of yyyy-MM-dd')
    end_date=forms.DateField(help_text='input the end date of the simulation in the form of yyyy-MM-dd')
    window=forms.IntegerField(help_text='enter the size of the window')
    precision=forms.IntegerField(help_text='enter the number of precision digits eg 4 would make the precision 0.0001')
    choices = (
        ("1min", "1min"),
        ("5min", "5min"),
        ("15min", "15min"),
        ("30min", "30min"),
        ("60min", "60min"),
        ("1day", "1day"),
    )
    interval=forms.ChoiceField(choices=choices)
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
