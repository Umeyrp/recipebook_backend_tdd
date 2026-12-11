from rest_framework.test import APITestCase
from django.urls import reverse
from rest_framework import status
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from recipes_app.models import Recipe


class RecipeAPITestCaseHappy(APITestCase):
    def setUp(self):
        self.user = User.objects.create(username="test", password="test")
        token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token.key)

        self.recipe = Recipe.objects.create(
            title="test", description="testDesc", author=self.user
        )

    def test_recipe_list(self):
        url = reverse("recipes-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_recipe_post_authorized(self):
        url = reverse("recipes-list")
        data = {"title": "test", "description": "testDesc", "author": self.user.id}
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_recipe_detail(self):
        url = reverse("recipes-detail", kwargs={"pk": self.recipe.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class RecipeAPITestCaseUnhappy(APITestCase):
    def setUp(self):
        self.user = User.objects.create(username="test", password="test")

        self.recipe = Recipe.objects.create(
            title="test", description="testDesc", author=self.user
        )

    def test_recipe_post_unauthorized(self):
        url = reverse("recipes-list")
        data = {"title": "test", "description": "testDesc", "author": self.user.id}
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_recipe_detail_unauthorized(self):
        url = reverse("recipes-detail", kwargs={"pk": self.recipe.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


# !!! Zusatz: Zum testen des N+1 Problems !!!
class RecipeTest(APITestCase):

    def setUp(self):
        self.user = User.objects.create(username="test", password="test")

        self.recipes = []

        for i in range(5):
            recipe = Recipe.objects.create(
                title=f"test{i}", description=f"testDesc{i}", author=self.user
            )
            self.recipes.append(recipe)

    def test_recipe_queries_all(self):
        with self.assertNumQueries(6):
            recipes = list(Recipe.objects.all())

            for recipe in recipes:
                print(recipe.author.username)

    def test_recipe_queries_related(self):
        with self.assertNumQueries(1):
            recipes = list(Recipe.objects.select_related("author"))

            for recipe in recipes:
                print(recipe.author.username)
