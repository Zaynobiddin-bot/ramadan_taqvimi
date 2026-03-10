import json
from pathlib import Path
from telegram import ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ConversationHandler
from geopy.geocoders import Nominatim
from users import update_user, update_user_city, get_user_lang
from menu_helpers import get_main_menu
from scheduler import schedule_user_reminders

# =================== Файл ва Стейтлар ===================
USERS_FILE = Path("users.json")
NAME, SURNAME, GENDER, AGE, PHONE, LOCATION = range(6)

# =================== USERS Функциялар ===================
def load_users():
    if not USERS_FILE.exists():
        return []
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        try:
            users = json.load(f)
            if isinstance(users, dict):
                users = list(users.values())
            return users
        except json.JSONDecodeError:
            return []

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=4)

def register_user(chat_id):
    users = load_users()
    if all(u.get("chat_id") != chat_id for u in users):
        users.append({"chat_id": chat_id})
        save_users(users)
        return True
    return False

def safe_update_user(chat_id, key, value):
    users = load_users()
    for user in users:
        if user.get("chat_id") == chat_id:
            user[key] = value
            break
    else:
        users.append({"chat_id": chat_id, key: value})
    save_users(users)

def safe_update_user_city(chat_id, city):
    users = load_users()
    for user in users:
        if user.get("chat_id") == chat_id:
            user["city"] = city
            break
    else:
        users.append({"chat_id": chat_id, "city": city})
    save_users(users)

# =================== Текстлар ===================
TEXTS = {
    "kr": {
        "ask_name": "👤 Исмингизни киритинг:",
        "ask_surname": "👤 Фамилиянгизни киритинг:",
        "ask_gender": "⚧ Жинсингизни танланг:",
        "male": "👨 Эркак",
        "female": "👩 Аёл",
        "ask_age": "🎂 Ёшингизни киритинг:",
        "age_error": "❗ Илтимос, ёшни рақам билан киритинг:",
        "ask_phone": "📞 Телефон рақамингизни юборинг:",
        "phone_btn": "📞 Телефон рақам юбориш",
        "ask_location": "📌 Илтимос, шаҳарингизни локация орқали юборинг:"
    },
    "lat": {
        "ask_name": "👤 Ismingizni kiriting:",
        "ask_surname": "👤 Familiyangizni kiriting:",
        "ask_gender": "⚧ Jinsingizni tanlang:",
        "male": "👨 Erkak",
        "female": "👩 Ayol",
        "ask_age": "🎂 Yoshingizni kiriting:",
        "age_error": "❗ Iltimos, yoshni raqam bilan kiriting:",
        "ask_phone": "📞 Telefon raqamingizni yuboring:",
        "phone_btn": "📞 Telefon raqam yuborish",
        "ask_location": "📌 Iltimos, shaxaringizni location orqali yuboring:"
    }
}

def get_lang(update):
    lang = get_user_lang(update.effective_chat.id)
    return "lat" if lang == "lat" else "kr"

# =================== REGISTRATION FUNCTIONS ===================
def ask_name(update, context):
    lang = get_lang(update)
    update.message.reply_text(TEXTS[lang]["ask_name"])
    return NAME

def save_name(update, context):
    safe_update_user(update.effective_chat.id, "name", update.message.text)
    lang = get_lang(update)
    update.message.reply_text(TEXTS[lang]["ask_surname"])
    return SURNAME

def save_surname(update, context):
    safe_update_user(update.effective_chat.id, "surname", update.message.text)
    lang = get_lang(update)
    keyboard = [[TEXTS[lang]["male"], TEXTS[lang]["female"]]]
    update.message.reply_text(
        TEXTS[lang]["ask_gender"],
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
    )
    return GENDER

def save_gender(update, context):
    safe_update_user(update.effective_chat.id, "gender", update.message.text)
    lang = get_lang(update)
    update.message.reply_text(TEXTS[lang]["ask_age"])
    return AGE

def save_age(update, context):
    lang = get_lang(update)
    if not update.message.text.isdigit():
        update.message.reply_text(TEXTS[lang]["age_error"])
        return AGE
    safe_update_user(update.effective_chat.id, "age", int(update.message.text))
    keyboard = [[KeyboardButton(TEXTS[lang]["phone_btn"], request_contact=True)]]
    update.message.reply_text(
        TEXTS[lang]["ask_phone"],
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
    )
    return PHONE

def save_phone(update, context):
    chat_id = update.effective_chat.id
    phone = update.message.contact.phone_number
    safe_update_user(chat_id, "phone", phone)
    return ask_location(update, context)

def ask_location(update, context):
    lang = get_lang(update)
    keyboard = [[KeyboardButton("📍 Локация юбориш", request_location=True)]]
    update.message.reply_text(
        TEXTS[lang]["ask_location"],
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
    )
    return LOCATION

def save_location(update, context):
    chat_id = update.effective_chat.id
    user_location = update.message.location
    lat = user_location.latitude
    lon = user_location.longitude

    geolocator = Nominatim(user_agent="ramazon_bot")
    location = geolocator.reverse((lat, lon), language="en")
    city = None
    if location and "address" in location.raw:
        address = location.raw["address"]
        city = address.get("city") or address.get("town") or address.get("village")

    if city:
        safe_update_user_city(chat_id, city)
        schedule_user_reminders(chat_id)
        lang = get_lang(update)
        update.message.reply_text(
            f"✅ Сиз {city} шаҳарини танладингиз." if lang=="kr" else f"✅ Siz {city} shaxarini tanladingiz",
            reply_markup=get_main_menu(lang)
        )
    else:
        lang = get_lang(update)
        update.message.reply_text(
            "❌ Локация аниқланмади. Илтимос, шаҳарингизни қўлда танланг." if lang=="kr" else
            "❌ Location aniqlanmadi. Iltimos, shaxaringizni qo‘lda tanlang.",
            reply_markup=get_main_menu(lang)
        )
    return ConversationHandler.END