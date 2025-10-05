from rest_framework import serializers
from django.db import transaction
from django.utils import timezone
from django.contrib.auth.models import User
from .models import Publisher, Game, Rental

class PublisherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publisher
        fields = '__all__'

class GameSerializer(serializers.ModelSerializer):
    class Meta:
        model = Game
        fields = '__all__'

    def validate(self, data):
        min_players = data.get('min_players', getattr(self.instance, 'min_players', None))
        max_players = data.get('max_players', getattr(self.instance, 'max_players', None))
        in_stock = data.get('in_stock', getattr(self.instance, 'in_stock', None))
        if min_players is not None and max_players is not None and min_players > max_players:
            raise serializers.ValidationError({'min_players': 'min_players не может быть больше max_players'})
        if in_stock is not None and in_stock < 1:
            raise serializers.ValidationError({'in_stock': 'in_stock должно быть >= 1'})
        return data

class RentalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rental
        fields = '__all__'
        read_only_fields = ('rented_at', 'returned_at')
