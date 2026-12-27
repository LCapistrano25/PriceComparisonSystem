from datetime import datetime
from decimal import Decimal
from unittest.mock import patch

from django.test import SimpleTestCase

from scrapers.dto.exception import ExceptionModel
from scrapers.dto.price_collected import PriceCollected


class TestConsultDate(SimpleTestCase):
    def _assert_date_per_instance(self, module, create):
        with patch(f"{module}.datetime") as mocked:
            mocked.now.side_effect = [datetime(2026, 1, 1, 8), datetime(2026, 1, 2, 9)]
            self.assertEqual(create().consult_date, "01/01/2026 08:00:00")
            self.assertEqual(create().consult_date, "02/01/2026 09:00:00")

    def test_preco_coletado_usa_a_data_da_coleta(self):
        self._assert_date_per_instance(
            "scrapers.dto.price_collected",
            lambda: PriceCollected(platform="Amazon", price=Decimal("10.00")),
        )

    def test_erro_usa_a_data_da_coleta(self):
        self._assert_date_per_instance("scrapers.dto.exception", lambda: ExceptionModel(error="falha"))
