"""Документація по API: https://docs-developers.ria.com/en/dim_ria"""
"""Кабінет розробника: https://developers.ria.com/account/statistic/"""

import config
import aiohttp
from typing import Dict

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

    async def get_latest_ad(self) -> Dict:
        params = {
            "api_key": self.api_key,
            "category": 1,
            "realty_type": 2,
            "operation": 1,
            "city_id": 1,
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
            print(f"RIA API error: {e}")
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
            print(f"HTTP помилка: {e.status} - {e.message}")
        except aiohttp.ClientError as e:
            print(f"Помилка під час запиту: {e}")
        except Exception as e:
            print(f"Невідома помилка: {e}")
        return None
