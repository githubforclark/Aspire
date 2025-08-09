from django.conf.urls import include
from django.urls import re_path as url
from . import views

app_name = 'Users'

urlpatterns = [
    url(r'personcenter/', views.personcenter,name='personcenter'),
    # url(r'getuserticket/', views.getuserticket,name='getuserticket'),
    # url(r'gtticketnuminfo/', views.gtticketnuminfo,name='gtticketnuminfo'),
    # url(r'ApplyTickets/', views.ApplyTickets,name='ApplyTickets'),

    url(r'register/', views.register_api, name='register_api'),
    url(r'login/', views.login_api, name='login_api'),

]