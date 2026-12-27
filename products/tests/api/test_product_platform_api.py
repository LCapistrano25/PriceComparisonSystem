from datetime import datetime, timezone as dt_timezone
from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from products.models import PriceHistory, Product, ProductPlatform


class TestProductPlatformAPI(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(username="admin", password="senha-de-teste")
        self.client.force_authenticate(self.user)
        self.product = Product.objects.create(name="Notebook", description="Notebook de teste")
        self.payload = {
            "product": self.product.id,
            "platform": "AMAZON",
            "url": "https://www.amazon.com.br/produto",
        }

    def test_cadastra_link_sem_preco(self):
        response = self.client.post("/products/platforms/", self.payload)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIsNone(response.data["current_price"])
        self.assertIsNone(response.data["last_checked_at"])
        self.assertEqual(PriceHistory.objects.count(), 0)

    def test_preco_nao_pode_ser_definido_pela_api(self):
        response = self.client.post("/products/platforms/", {**self.payload, "current_price": "1.00"})

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIsNone(response.data["current_price"])

    def test_primeira_coleta_gera_historico(self):
        self.client.post("/products/platforms/", self.payload)
        item = ProductPlatform.objects.get()
        item.current_price = Decimal("199.90")
        item.last_checked_at = datetime(2026, 1, 1, tzinfo=dt_timezone.utc)
        item.save()

        self.assertEqual(PriceHistory.objects.get().price, Decimal("199.90"))

    def test_preenche_criado_por_e_atualizado_por(self):
        response = self.client.post("/products/", {"name": "Mouse", "description": "Sem fio"})
        product = Product.objects.get(pk=response.data["id"])
        self.assertEqual(product.created_by, self.user)

        self.client.patch(f"/products/{product.id}/", {"name": "Mouse óptico"})
        product.refresh_from_db()
        self.assertEqual(product.updated_by, self.user)
