"""Документація по API: https://docs-developers.ria.com/en/dim_ria"""
"""Кабінет розробника: https://developers.ria.com/account/statistic/"""

import config
import aiohttp
import logging
from typing import Dict

logger = logging.getLogger(__name__)

RIA_API_KEY = config.ria_token
RIA_SEARCH_URL = config.api_ria_url
RIA_AVG_URL = config.avg_ria_url


def safe_get(ad: dict, key: str, default="не вказано"):
    """Безпечний доступ до ключів словника"""
    value = ad.get(key)
    if value in (None, '', [], {}):
        return default
    return value


class RIAClient:
    def __init__(self, api_key: str = RIA_API_KEY, base_url: str = RIA_SEARCH_URL):
        self.api_key = api_key
        self.base_url = base_url
        self.session = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15))
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def get_latest_ad(self, city_id: int = None) -> Dict:
        """
        Отримує останнє оголошення про квартиру
        
        Args:
            city_id: ID міста (за замовчуванням використовується з config)
        """
        if city_id is None:
            city_id = config.default_city_id
            
        params = {
            "api_key": self.api_key,
            "category": 1,
            "realty_type": 2,
            "operation": 1,
            "city_id": city_id,
            "limit": 1,
            "sort": "created_at",
        }

        try:
            async with self.session.get(self.base_url, params=params) as resp:
                resp.raise_for_status()
                data = await resp.json()

            items = data.get("items")
            if not items:
                return {}

            ad_id = items[0]

            async with self.session.get(
                    f"https://developers.ria.com/dom/info/{ad_id}",
                    params={"api_key": self.api_key}
            ) as resp:
                resp.raise_for_status()
                return await resp.json()

        except aiohttp.ClientError as e:
            logger.error(f"RIA API error in get_latest_ad: {e}", exc_info=True)
            return {}

    async def get_average_price(self, state_id: int, rooms_count: int, date_from: str, date_to: str):
        params = {
            "api_key": self.api_key,
            "category": 1,
            "sub_category": 2,
            "operation": 1,
            "state_id": state_id,
            "rooms_count": rooms_count,
            "date_from": date_from,
            "date_to": date_to
        }

        try:
            async with self.session.get(RIA_AVG_URL, params=params) as resp:
                resp.raise_for_status()
                data = await resp.json()
                return data
        except aiohttp.ClientResponseError as e:
            logger.error(f"HTTP помилка в get_average_price: {e.status} - {e.message}")
        except aiohttp.ClientError as e:
            logger.error(f"Помилка під час запиту get_average_price: {e}", exc_info=True)
        except Exception as e:
            logger.error(f"Невідома помилка в get_average_price: {e}", exc_info=True)
        return None
