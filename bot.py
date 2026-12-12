import asyncio
import logging
from urllib.parse import quote

import aiohttp

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

from private.config import BOT_TOKEN


# ==========================================
# CONFIGURATION
# ==========================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

if not BOT_TOKEN or BOT_TOKEN == "ТВОЙ_ТОКЕН_ОТ_BOTFATHER":
    raise ValueError("Please add your BotFather token to private/config.py")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# ==========================================
# ARMENIA DESTINATIONS
# ==========================================

PLACES = {
    "garni": {
        "name": "Garni Temple",
        "wiki": "Garni_Temple",
        "lat": 40.1126,
        "lon": 44.7296,
        "emoji": "🏛",
        "description": (
            "Garni Temple is an ancient Greco-Roman-style "
            "temple in Armenia. It stands above the Azat River Gorge."
        )
    },

    "geghard": {
        "name": "Geghard Monastery",
        "wiki": "Geghard",
        "lat": 40.1405,
        "lon": 44.8186,
        "emoji": "⛪",
        "description": (
            "A medieval monastery partly carved into the surrounding "
            "rock formations. It is a UNESCO World Heritage Site."
        )
    },

    "sevan": {
        "name": "Lake Sevan",
        "wiki": "Lake_Sevan",
        "lat": 40.5650,
        "lon": 45.0110,
        "emoji": "🌊",
        "description": (
            "Lake Sevan is one of the largest high-altitude "
            "freshwater lakes in the world. It is famous for its "
            "blue water and mountain scenery."
        )
    },

    "tatev": {
        "name": "Tatev Monastery",
        "wiki": "Tatev_Monastery",
        "lat": 39.3797,
        "lon": 46.2483,
        "emoji": "🏔",
        "description": (
            "A historic Armenian monastery located on a plateau "
            "above the Vorotan Gorge."
        )
    },

    "khor": {
        "name": "Khor Virap",
        "wiki": "Khor_Virap",
        "lat": 39.8786,
        "lon": 44.5769,
        "emoji": "⛪",
        "description": (
            "A famous Armenian monastery with a spectacular "
            "view of Mount Ararat."
        )
    },

    "noravank": {
        "name": "Noravank",
        "wiki": "Noravank",
        "lat": 39.6840,
        "lon": 45.2330,
        "emoji": "🏛",
        "description": (
            "A medieval monastery surrounded by impressive "
            "red cliffs in southern Armenia."
        )
    },

    "dilijan": {
        "name": "Dilijan",
        "wiki": "Dilijan",
        "lat": 40.7407,
        "lon": 44.8630,
        "emoji": "🌲",
        "description": (
            "A beautiful Armenian town surrounded by forests, "
            "mountains and nature."
        )
    },

    "etchmiadzin": {
        "name": "Etchmiadzin Cathedral",
        "wiki": "Etchmiadzin_Cathedral",
        "lat": 40.1614,
        "lon": 44.2910,
        "emoji": "⛪",
        "description": (
            "An important historic Armenian cathedral "
            "and UNESCO World Heritage Site."
        )
    }
}


# ==========================================
# MAP LINKS
# ==========================================

def google_maps_link(lat, lon):
    return (
        "https://www.google.com/maps/search/"
        f"?api=1&query={lat},{lon}"
    )


ARMENIA_MAP = (
    "https://www.openstreetmap.org/#map=7/40.1/44.8"
)


# ==========================================
# MAIN KEYBOARD
# ==========================================

def main_keyboard():

    buttons = []

    for key, place in PLACES.items():

        buttons.append([
            InlineKeyboardButton(
                text=f'{place["emoji"]} {place["name"]}',
                callback_data=f"place_{key}"
            )
        ])

    buttons.append([
        InlineKeyboardButton(
            text="🗺 VIEW ARMENIA MAP",
            url=ARMENIA_MAP
        )
    ])

    buttons.append([
        InlineKeyboardButton(
            text="ℹ️ ABOUT ARMORA",
            callback_data="about"
        )
    ])

    return InlineKeyboardMarkup(
        inline_keyboard=buttons
    )


# ==========================================
# DESTINATION KEYBOARD
# ==========================================

def destination_keyboard(place):

    maps_url = google_maps_link(
        place["lat"],
        place["lon"]
    )

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📍 OPEN GOOGLE MAPS",
                    url=maps_url
                )
            ],
            [
                InlineKeyboardButton(
                    text="🗺 EXPLORE ARMENIA",
                    url=ARMENIA_MAP
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ BACK TO MENU",
                    callback_data="back"
                )
            ]
        ]
    )


# ==========================================
# GET PHOTO FROM WIKIPEDIA
# ==========================================

async def get_place_photo(wiki_title):

    url = (
        "https://en.wikipedia.org/api/rest_v1/page/summary/"
        + quote(wiki_title)
    )

    headers = {
        "User-Agent": "ARMORA-TelegramBot/1.0"
    }

    timeout = aiohttp.ClientTimeout(total=20)

    try:

        async with aiohttp.ClientSession(
            timeout=timeout,
            headers=headers
        ) as session:

            async with session.get(url) as response:

                if response.status != 200:
                    logging.warning(
                        "Wikipedia returned status %s",
                        response.status
                    )
                    return None

                data = await response.json()

                image_data = (
                    data.get("originalimage")
                    or data.get("thumbnail")
                )

                if image_data:
                    return image_data.get("source")

    except (aiohttp.ClientError, asyncio.TimeoutError) as error:

        logging.error("Photo download error: %s", error)

    except Exception:

        logging.exception("Unexpected Wikipedia error")

    return None


# ==========================================
# START COMMAND
# ==========================================

@dp.message(CommandStart())
async def start(message: Message):

    welcome_text = """
🇦🇲 WELCOME TO ARMORA!

Discover the beauty of Armenia!

Explore amazing destinations:

🏛 Ancient temples
⛪ Historic monasteries
🏔 Beautiful mountains
🌊 Amazing lakes
🌲 Green forests

Choose a destination below and start exploring!

━━━━━━━━━━━━━━━━━━━━

✨ ARMORA
Discover the hidden beauty of Armenia.
"""

    await message.answer(
        welcome_text,
        reply_markup=main_keyboard()
    )

    # Send a location pin for Yerevan
    await message.answer_location(
        latitude=40.1792,
        longitude=44.4991
    )


# ==========================================
# ABOUT COMMAND
# ==========================================

@dp.callback_query(F.data == "about")
async def about(callback: CallbackQuery):

    await callback.answer()

    about_text = """
🇦🇲 ABOUT ARMORA

ARMORA helps you discover Armenia!

🏙 Capital: Yerevan
🌍 Region: South Caucasus
🗣 Official language: Armenian
🏔 Famous mountain: Mount Ararat
🌊 Famous lake: Lake Sevan

Explore the history, culture and nature
of beautiful Armenia!
"""

    await callback.message.answer(
        about_text,
        reply_markup=main_keyboard()
    )


# ==========================================
# SHOW DESTINATION
# ==========================================

@dp.callback_query(F.data.startswith("place_"))
async def show_place(callback: CallbackQuery):

    key = callback.data.replace("place_", "", 1)

    place = PLACES.get(key)

    if place is None:

        await callback.answer(
            "Destination not found!",
            show_alert=True
        )
        return

    await callback.answer("Loading destination...")

    photo_url = await get_place_photo(
        place["wiki"]
    )

    maps_url = google_maps_link(
        place["lat"],
        place["lon"]
    )

    caption = f"""
🇦🇲 {place["emoji"]} {place["name"]}

━━━━━━━━━━━━━━━━━━━━

📖 ABOUT THIS PLACE

{place["description"]}

━━━━━━━━━━━━━━━━━━━━

📍 LOCATION

Latitude: {place["lat"]}
Longitude: {place["lon"]}

🗺 Google Maps:
{maps_url}

✨ Discover Armenia with ARMORA!
"""

    keyboard = destination_keyboard(place)

    if photo_url:

        try:

            await callback.message.answer_photo(
                photo=photo_url,
                caption=caption,
                reply_markup=keyboard
            )

        except Exception as error:

            logging.warning(
                "Could not send photo: %s",
                error
            )

            await callback.message.answer(
                caption,
                reply_markup=keyboard
            )

    else:

        await callback.message.answer(
            caption,
            reply_markup=keyboard
        )

    # Send Telegram location

    await callback.message.answer_location(
        latitude=place["lat"],
        longitude=place["lon"]
    )


# ==========================================
# BACK TO MAIN MENU
# ==========================================

@dp.callback_query(F.data == "back")
async def back_to_menu(callback: CallbackQuery):

    await callback.answer()

    await callback.message.answer(
        "🇦🇲 Choose another destination:",
        reply_markup=main_keyboard()
    )


# ==========================================
# HELP COMMAND
# ==========================================

@dp.message(Command("help"))
async def help_command(message: Message):

    await message.answer(
        """
🇦🇲 ARMORA HELP

/start - Open the main menu
/help - Show help

Choose any destination to see:

📸 Photos
📖 Description
📍 Coordinates
🗺 Google Maps
"""
    )


# ==========================================
# MAIN
# ==========================================

async def main():

    print("================================")
    print("🇦🇲 ARMORA BOT")
    print("🌍 BOT STARTED")
    print("================================")

    try:

        await dp.start_polling(bot)

    finally:

        await bot.session.close()


# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":
    asyncio.run(main())
