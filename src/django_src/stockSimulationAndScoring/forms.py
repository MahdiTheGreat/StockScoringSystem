from django import forms

#if we wanted to save a model to a database we would have used forms.ModelForm
class InputForm(forms.Form):
    stock_names=forms.CharField(help_text='input the name of stocks seperated by commas')
    start_date=forms.DateField(help_text='input the start date of the simulation in the form of yyyy-MM-dd')
    end_date=forms.DateField(help_text='input the end date of the simulation in the form of yyyy-MM-dd')
    choices = (
        ("1min", "1min"),
        ("5min", "5min"),
        ("15min", "15min"),
        ("30min", "30min"),
        ("60min", "60min"),
    )
    period=forms.ChoiceField(choices=choices)
    # period=forms.RadioSelect(choices=("1min","5min","15min","30min","60min")).set_value="1min"
    # class Meta:
    #     fields =['name']
