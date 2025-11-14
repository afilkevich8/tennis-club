from django.db import models
from django.utils import timezone


class Member(models.Model):
    firstname = models.CharField(max_length=255)
    lastname = models.CharField(max_length=255)
    phone = models.IntegerField(null=True)
    league = models.ForeignKey('League', on_delete=models.CASCADE, null=False, default=1)
    city = models.CharField(max_length=255, null=False, default="Brest")
    email = models.CharField(max_length=255, null=False, default="afilkevich8@gmail.com")
    joined_date = models.DateTimeField(null=False, default=timezone.now)


class League(models.Model):
    name = models.CharField(max_length=100)
    created_date = models.DateTimeField(null=False, default=timezone.now)
