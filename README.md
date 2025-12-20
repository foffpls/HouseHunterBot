# HouseHunterBot 🤖

Telegram-бот для пошуку та аналізу нерухомості через API RIA.com

## Функціонал

- 🔍 **Пошук останнього оголошення** - знаходить найновіше оголошення про квартиру
- 📊 **Розрахунок середньої ціни** - аналізує ринок нерухомості за обраними параметрами

## Встановлення

1. Клонуйте репозиторій:
```bash
git clone <repository-url>
cd HouseHunterBot
```

2. Створіть віртуальне оточення:
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
# або
source .venv/bin/activate  # Linux/Mac
```

3. Встановіть залежності:
```bash
pip install -r requirements.txt
```

4. Створіть файл `.env` на основі `.env.example`:
```bash
cp .env.example .env
```

5. Заповніть `.env` файл своїми токенами:
```
TELEGRAM_TOKEN=ваш_telegram_токен
RIA_TOKEN=ваш_ria_api_токен
```

## Запуск

```bash
python main.py
```

## Команди бота

- `/start` - початок роботи з ботом
- `/search_latest_ad` - знайти останнє оголошення
- `/print_avg_price` - розрахувати середню ціну за параметрами

## Структура проекту

```
HouseHunterBot/
├── main.py          # Основний файл з обробниками команд
├── integration.py   # Клієнт для роботи з RIA API
├── functions.py     # Функції для форматування та відправки повідомлень
├── config.py        # Конфігурація
├── dictionary.py    # Словник з маппінгом областей
└──  requirements.txt # Залежності проекту
```
