"""
URL configuration for boardgames project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rental.views import PublisherViewSet, GameViewSet, RentalViewSet

router = DefaultRouter()
router.register(r'publishers', PublisherViewSet, basename='publisher')
router.register(r'games', GameViewSet, basename='game')
router.register(r'rentals', RentalViewSet, basename='rental')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include(router.urls)),
    # Для возврата аренды отдельный маршрут
    path('rentals/<int:pk>/return/', RentalViewSet.as_view({'post': 'return_rental'}), name='rental-return'),
    # Для аренды игры отдельный маршрут
    path('games/<int:pk>/rent/', GameViewSet.as_view({'post': 'rent'}), name='game-rent'),
]
