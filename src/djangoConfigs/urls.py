"""djangoConfigs URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/2.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from stockSimulationAndScoring.views import home_view,output_view,input_form_view


urlpatterns = [
    path('home/',home_view,name='home_view'),
    path('output/',output_view,name='output_view'),
    path('admin/', admin.site.urls),
    path('input/', input_form_view,name='input_form_view'),
]


