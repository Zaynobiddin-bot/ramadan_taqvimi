from geopy.geocoders import Nominatim
from telegram import KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import ConversationHandler
from users import update_user_city, get_user_lang
from menu_helpers import get_main_menu, get_city_menu
from scheduler import schedule_user_reminders
from config import CITIES  # сенинг луғатинг

LOCATION = 0  # ConversationHandler учун state

def save_location(update, context):
    chat_id = update.effective_chat.id
    user_location = update.message.location
    lat = user_location.latitude
    lon = user_location.longitude

    geolocator = Nominatim(user_agent="ramazon_bot")
    try:
        location = geolocator.reverse((lat, lon), language="en")
    except:
        location = None

    city = None
    if location and "address" in location.raw:
        address = location.raw["address"]
        city_name = address.get("city") or address.get("town") or address.get("village")
        # CITIES луғатида борлигини текшириш
        for key, val in CITIES.items():
            if city_name and city_name.lower() in [val["kr"].lower(), val["lat"].lower(), key.lower()]:
                city = key
                break

    if city:
        update_user_city(chat_id, city)
        schedule_user_reminders(chat_id)
        update.message.reply_text(
            f"✅ Сиз {CITIES[city]['kr']} шаҳарини танладингиз." if get_user_lang(chat_id) == "kr"
            else f"✅ Siz {CITIES[city]['lat']} shaxarini tanladingiz",
            reply_markup=get_main_menu(get_user_lang(chat_id))
        )
    else:
        update.message.reply_text(
            "❌ Локация аниқланмади. Илтимос, шаҳарингизни қўлда танланг.",
            reply_markup=get_city_menu(get_user_lang(chat_id))
        )

    return ConversationHandler.END