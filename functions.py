import integration, config
from aiogram import types

BASE_URL = config.base_ria_url


async def send_latest_ad(message: types.Message):
    async with integration.RIAClient() as ria:
        ad = await ria.get_latest_ad()

    if not ad:
        await message.answer("❌ Оголошень не знайдено")
        return

    tags = ad.get('tag_uk') or []
    tags_text = ', '.join(tag.get('tag_synonym', 'не вказано') for tag in tags) or "не вказано"

    secondary_utp = ad.get('secondaryUtp') or []
    utp_text = ', '.join(secondary_utp) or "не вказано"

    line = (
        f"📅Дата публікації: {integration.safe_get(ad, 'created_at')}\n\n"

        f"📍Адреса: м.{integration.safe_get(ad, 'city_name_uk')}, "
        f"район {integration.safe_get(ad, 'admin_district_name_uk')}, "
        f"мікрорайон {integration.safe_get(ad, 'district_name_uk')}, "
        f"{integration.safe_get(ad, 'street_name_uk')}, "
        f"буд. {integration.safe_get(ad, 'building_number_for_map')}\n\n"

        f"💰Ціна: {integration.safe_get(ad, 'price')} {integration.safe_get(ad, 'currency_type')}\n\n"

        f"🏢К-сть поверхів: {integration.safe_get(ad, 'floors_count')} ({integration.safe_get(ad, 'floor_info')})\n"
        f"🛏К-сть кімнат: {integration.safe_get(ad, 'rooms_count')}\n"
        f"🧱Тип стін: {integration.safe_get(ad, 'wall_type_uk')}\n\n"

        f"📐Площа:\n"
        f"- загальна: {integration.safe_get(ad, 'total_square_meters')} м²\n"
        f"- житлова: {integration.safe_get(ad, 'living_square_meters')} м²\n"
        f"- кухні: {integration.safe_get(ad, 'kitchen_square_meters')} м²\n\n"

        f"🏷️Додаткові особливості: {tags_text}\n"
        f"✅Переваги: {utp_text}\n\n"

        f"📝ОПИС: {integration.safe_get(ad, 'description_uk')}\n\n"

        f"🌐 Посилання на оголошення: {BASE_URL}{integration.safe_get(ad, 'beautiful_url')}"
    )

    await message.answer(line, disable_web_page_preview=True)

    latitude = ad.get('latitude')
    longitude = ad.get('longitude')
    if latitude and longitude:
        await message.answer_location(latitude=latitude, longitude=longitude)


async def send_avg_price(message: types.Message, state_id, state_name, rooms, date_from, date_to):
    async with integration.RIAClient() as ria:
        data = await ria.get_average_price(state_id, rooms, date_from, date_to)

    if not data:
        await message.answer("❌ Не вдалося отримати дані")
        return

    total = data.get("total", 0)
    mean_price = data.get("arithmeticMean", 0)
    mean_sq_price = data.get("arithmeticMeanSqMetrPrice", 0)
    prices = data.get("prices", [])

    text = (
        f"📊 <b>{state_name} область</b>\n"
        f"<b>СЕРЕДНЯ ЦІНА {rooms}-КІМНАТНИХ КВАРТИР</b>\n\n"
        f"Загальна кількість: <b>{total:,}</b>\n"
        f"Середня ціна: <b>{mean_price:,} грн ({int(mean_price / config.dollar_hrn):,} $)</b>\n"
        f"Середня ціна за м²: <b>{mean_sq_price:,} грн/м² ({int(mean_sq_price / config.dollar_hrn):,} $/м²)</b>\n\n"
        f"<b>Розподіл за цінами:</b>\n"
    )

    if prices:
        min_price = min(prices, key=lambda x: x["value"])
        max_price = max(prices, key=lambda x: x["value"])
        text += (f"💰 Найдешевша пропозиція: {min_price['value']:,} грн "
                 f"({int(min_price['value'] / config.dollar_hrn):,} $) - {min_price['count']} оголошень\n")
        text += (f"💰 Найдорожча пропозиція: {max_price['value']:,} грн "
                 f"({int(max_price['value'] / config.dollar_hrn):,} $) - {max_price['count']} оголошень\n")

        top10 = sorted(prices, key=lambda x: x["count"], reverse=True)[:10]
        text += "\n🏆 Топ-10 діапазонів за кількістю оголошень:\n"
        for p in top10:
            text += f"{p['value']:,} грн ({int(p['value'] / config.dollar_hrn):,} $) - {p['count']} оголошень\n"

    text = text.replace(",", " ")

    await message.answer(text, parse_mode="HTML")

