# from django.shortcuts import render
from rest_framework import viewsets, status, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.generics import get_object_or_404
from django.db import transaction
from django.utils import timezone
from django.contrib.auth.models import User
from .models import Publisher, Game, Rental
from .serializers import PublisherSerializer, GameSerializer, RentalSerializer

class PublisherViewSet(viewsets.ReadOnlyModelViewSet):
	queryset = Publisher.objects.all()
	serializer_class = PublisherSerializer

class GameViewSet(viewsets.ModelViewSet):
	queryset = Game.objects.all()
	serializer_class = GameSerializer

	def get_queryset(self):
		qs = super().get_queryset()
		publisher = self.request.query_params.get('publisher')
		title = self.request.query_params.get('title')
		ordering = self.request.query_params.get('ordering')
		if publisher:
			qs = qs.filter(publisher_id=publisher)
		if title:
			qs = qs.filter(title__icontains=title)
		if ordering:
			allowed = ['released_at', '-released_at', 'in_stock', '-in_stock']
			if ordering in allowed:
				qs = qs.order_by(ordering)
		return qs

	@action(detail=True, methods=['post'])
	@transaction.atomic
	def rent(self, request, pk=None):
		game = self.get_object()
		user_id = request.data.get('user_id')
		due_at = request.data.get('due_at')
		if game.in_stock < 1:
			return Response({'detail': 'Нет экземпляров в наличии.'}, status=400)
		user = get_object_or_404(User, pk=user_id)
		rental = Rental(game=game, customer=user, due_at=due_at)
		rental.save()
		game.in_stock -= 1
		game.save()
		return Response(RentalSerializer(rental).data, status=201)

class RentalViewSet(viewsets.ReadOnlyModelViewSet):
	queryset = Rental.objects.all()
	serializer_class = RentalSerializer

	def get_queryset(self):
		qs = super().get_queryset()
		customer = self.request.query_params.get('customer')
		game = self.request.query_params.get('game')
		active = self.request.query_params.get('active')
		if customer:
			qs = qs.filter(customer_id=customer)
		if game:
			qs = qs.filter(game_id=game)
		if active == 'true':
			qs = qs.filter(returned_at__isnull=True)
		elif active == 'false':
			qs = qs.filter(returned_at__isnull=False)
		return qs

	@action(detail=True, methods=['post'])
	@transaction.atomic
	def return_rental(self, request, pk=None):
		rental = self.get_object()
		if rental.returned_at is not None:
			return Response({'detail': 'Аренда уже возвращена.'}, status=400)
		rental.returned_at = timezone.now()
		rental.save()
		game = rental.game
		game.in_stock += 1
		game.save()
		return Response(RentalSerializer(rental).data)

# Create your views here.
