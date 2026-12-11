from rest_framework import viewsets, generics, permissions
from recipes_app.models import Recipe
from .serializers import RecipeSerializer


class RecipeViewSet(viewsets.ModelViewSet):
    queryset = Recipe.objects.select_related("author")
    serializer_class = RecipeSerializer
