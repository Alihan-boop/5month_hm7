from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User

class Publisher(models.Model):
	name = models.CharField(max_length=150, unique=True)
	founded_at = models.DateField()

	def __str__(self):
		return self.name

class Game(models.Model):
	title = models.CharField(max_length=200)
	publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE)
	released_at = models.DateField()
	in_stock = models.PositiveIntegerField()
	min_players = models.PositiveSmallIntegerField()
	max_players = models.PositiveSmallIntegerField()

	def clean(self):
		if self.in_stock < 1:
			raise ValidationError({'in_stock': 'in_stock должно быть >= 1'})
		if self.min_players > self.max_players:
			raise ValidationError({'min_players': 'min_players не может быть больше max_players'})

	def __str__(self):
		return self.title

class Rental(models.Model):
	game = models.ForeignKey(Game, on_delete=models.CASCADE)
	customer = models.ForeignKey(User, on_delete=models.CASCADE)
	rented_at = models.DateTimeField(auto_now_add=True)
	due_at = models.DateTimeField(null=True, blank=True)
	returned_at = models.DateTimeField(null=True, blank=True)
