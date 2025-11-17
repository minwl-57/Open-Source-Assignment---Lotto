from django.urls import path
from . import views 

app_name = 'lotto'
urlpatterns = [
    path('', views.index, name='index'), 
    path('purchase/', views.purchase, name='purchase'),
    path('check/', views.check, name='check'),
    path('results/', views.results, name='results'),
    path('confirm/<int:ticket_id>/', views.confirm, name='confirm'),
    path('draw/', views.draw, name='draw'),
    path('report/', views.sales_report, name='sales_report'),  
    path('winners/', views.winner_report, name='winner_report'),
]