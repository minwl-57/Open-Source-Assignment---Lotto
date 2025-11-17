from django.db import models

class WinningNumber(models.Model):
    draw_number = models.IntegerField(unique=True)
    number1 = models.IntegerField(null=True, blank=True) 
    number2 = models.IntegerField(null=True, blank=True)
    number3 = models.IntegerField(null=True, blank=True)
    number4 = models.IntegerField(null=True, blank=True)
    number5 = models.IntegerField(null=True, blank=True)
    number6 = models.IntegerField(null=True, blank=True)
    bonus_number = models.IntegerField(null=True, blank=True)
    draw_date = models.DateTimeField('date drawn') 

class LottoTicket(models.Model):

    buyer_name = models.CharField(max_length=50) 

    pin = models.CharField(max_length=4) 

    draw = models.IntegerField() 

    number1 = models.IntegerField()
    number2 = models.IntegerField()
    number3 = models.IntegerField()
    number4 = models.IntegerField()
    number5 = models.IntegerField()
    number6 = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)