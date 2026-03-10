import requests
import json
import logging
from datetime import datetime, timedelta
from astral import LocationInfo
from astral.sun import sun
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, Bot
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, MessageHandler, Filters, ConversationHandler, CallbackContext
from config import TOKEN, RAMADAN_TIMES_BY_CITY, DUOLAR, USERS_FILE
from users import get_user_lang, set_user_lang, update_user_city, get_user_city, get_user_location, get_all_users, save_users
from apscheduler.schedulers.background import BackgroundScheduler
import pytz
from ramadan import get_today_times

# ================= LOGGING =================
USER_DATA = {}  # ҳозирги сессия учун
try:
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        USERS = json.load(f)
except:
    USERS = {}

LANG, NAME, SURNAME, GENDER, AGE, PHONE, LOCATION = range(7)
bot_instance = Bot(token=TOKEN)
# ================= MENU =================
def get_main_menu(lang="kr"):
    if lang == "kr":
        buttons = [
            [InlineKeyboardButton("Саҳарлик ", callback_data="today_sahar"),
             InlineKeyboardButton("Ифторлик ", callback_data="today_iftor")],
            [InlineKeyboardButton("🙏 Саҳарлик дуоси", callback_data="sahar_duo"),
             InlineKeyboardButton("🙏 Ифторлик дуоси", callback_data="iftor_duo")],
            [InlineKeyboardButton("📅 Бугун", callback_data="today"),
             InlineKeyboardButton("📆 Бир ойлик", callback_data="month")],
            [InlineKeyboardButton("📖 Рамазон календар", callback_data="calendar")],
            [InlineKeyboardButton("⬅️ Орқага", callback_data="back")]
        ]
    else:
        buttons = [
            [InlineKeyboardButton("Saharlik", callback_data="today_sahar"),
             InlineKeyboardButton("Iftorlik", callback_data="today_iftor")],
            [InlineKeyboardButton("🙏 Saharlik duosi", callback_data="sahar_duo"),
             InlineKeyboardButton("🙏 Iftorlik duosi", callback_data="iftor_duo")],
            [InlineKeyboardButton("📅 Bugun", callback_data="today"),
             InlineKeyboardButton("📆 Bir oylik", callback_data="month")],
            [InlineKeyboardButton("📖 Ramazon calendar", callback_data="calendar")],
            [InlineKeyboardButton("⬅️ Orqaga", callback_data="back")]
        ]
    return InlineKeyboardMarkup(buttons)

def get_back_menu(lang="kr"):
    if lang == "kr":
        buttons = [[InlineKeyboardButton("⬅️ Орқага", callback_data="back")]]
    else:
        buttons = [[InlineKeyboardButton("⬅️ Orqaga", callback_data="back")]]
    return InlineKeyboardMarkup(buttons)

def get_prayer_times_by_location(lat, lon):
    try:
        url = f"http://api.aladhan.com/v1/timings?latitude={lat}&longitude={lon}&method=2"
        r = requests.get(url, timeout=10)
        data = r.json()
        if data.get("code") == 200:
            timings = data["data"]["timings"]
            return {"saharlik": timings.get("Fajr"), "iftorlik": timings.get("Maghrib")}
    except:
        pass
    return {"saharlik": "—", "iftorlik": "—"}

def get_month_prayer_times(lat, lon):
    city = LocationInfo(latitude=lat, longitude=lon)
    today = datetime.now(pytz.timezone("Asia/Tashkent"))
    times_list = []

    for day_offset in range(30):
        date = today + timedelta(days=day_offset)
        s = sun(city.observer, date=date, tzinfo=pytz.timezone("Asia/Tashkent"))
        saharlik = s['dawn'].strftime("%H:%M")
        iftorlik = s['sunset'].strftime("%H:%M")
        times_list.append({
            "date": date.strftime("%Y-%m-%d"),
            "saharlik": saharlik,
            "iftorlik": iftorlik
        })
    return times_list

def get_city_from_location(lat, lon):
    """
    Локациядан шаҳарни олиш (Reverse Geocoding)
    """
    try:
        url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}&zoom=10&addressdetails=1"
        r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        data = r.json()
        city = data.get("address", {}).get("city") \
               or data.get("address", {}).get("town") \
               or data.get("address", {}).get("village")
        if not city:
            city = "Tashkent"
        return city
    except:
        return "Tashkent"

def get_today_times_by_location(lat, lon):
    city = get_city_from_location(lat, lon)
    times_list = RAMADAN_TIMES_BY_CITY.get(city, RAMADAN_TIMES_BY_CITY["Tashkent"])
    today_index = datetime.now().day - 1
    times = times_list[today_index]
    return {"saharlik": times["saharlik"], "iftorlik": times["iftorlik"]}

def get_month_schedule(chat_id, lang="kr"):
    """
    Foydalanuvчининг шахарини олиб, 30 кунлик тақвимни қайтаради
    """
    city = USERS.get(chat_id, {}).get("city", "Tashkent")
    times_list = RAMADAN_TIMES_BY_CITY.get(city, RAMADAN_TIMES_BY_CITY["Tashkent"])

    text = ""
    for i, day in enumerate(times_list[:30], start=1):
        sah = day.get("saharlik", "—")
        ift = day.get("iftorlik", "—")
        if lang == "kr":
            text += f"{i}-кун: Саҳарлик {sah}, Ифторлик {ift}\n"
        else:
            text += f"{i}-kun: Saharlik {sah}, Iftorlik {ift}\n"
    return text


def get_month_schedule_by_location(lat, lon, lang="kr"):
    """
    Lokatsiyaga qarab bir oylik saharlik va iftorlik vaqtlarini olish
    """
    city = get_city_from_location(lat, lon)
    times_list = RAMADAN_TIMES_BY_CITY.get(city, RAMADAN_TIMES_BY_CITY["Tashkent"])

    text = ""
    for i, day in enumerate(times_list[:30], start=1):
        sah = day.get("saharlik", "—")
        ift = day.get("iftorlik", "—")
        if lang == "kr":
            text += f"{i}-кун: Саҳарлик {sah}, Ифторлик {ift}\n"
        else:
            text += f"{i}-kun: Saharlik {sah}, Iftorlik {ift}\n"
    return text

# ================= START =================
def start(update: Update, context: CallbackContext):
    chat_id = str(update.effective_chat.id)
    user_data = USERS.get(chat_id, {})

    lang = user_data.get("lang")
    location = user_data.get("location")

    if lang and location:
        # Hamma ma'lumot bor → menu
        update.message.reply_text(
            "Asosiy menyu 👇" if lang=="lat" else "Бош меню 👇",
            reply_markup=get_main_menu(lang)
        )
        return ConversationHandler.END
    elif not lang:
        # Tilni so‘rash
        keyboard = [
            [InlineKeyboardButton("🇺🇿 Lotin", callback_data="lang_lat"),
             InlineKeyboardButton("🇺🇿 Кирилл", callback_data="lang_kr")]
        ]
        update.message.reply_text(
            "Tilni tanlang / Выберите язык:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return LANG
    else:
        # Til bor, location yo‘q → location so‘rash
        update.message.reply_text(
            "Iltimos, lоkatsiyangizni yuboring:" if lang=="lat"
            else "Илтимос, локациянгизни юборинг:"
        )
        return LOCATION

# ================= LANGUAGE =================
def language_handler(update: Update, context: CallbackContext):
    query = update.callback_query
    query.answer()
    chat_id = str(query.from_user.id)

    # Tilni aniqlash
    lang = "lat" if query.data == "lang_lat" else "kr"

    # USER_DATA va USERS ga saqlash
    if chat_id not in USER_DATA:
        USER_DATA[chat_id] = {}
    USER_DATA[chat_id]["lang"] = lang
    USERS[chat_id] = USER_DATA[chat_id]

    # Tanlangan til haqida xabar
    msg = "Siz Lotin tilini tanladingiz ✅" if lang == "lat" else "Сиз Кирилл тилини танладингиз ✅"
    query.edit_message_text(msg)

    # Keyin location so‘rash
    query.message.reply_text(
        "Iltimos, lоkatsiyangizni yuboring:" if lang == "lat"
        else "Илтимос, локациянгизни юборинг:"
    )
    return LOCATION

def location_handler(update, context):
    chat_id = str(update.message.chat.id)
    user_location = update.message.location

    # Локацияни сақлаш
    set_user_location(chat_id, user_location.latitude, user_location.longitude)

    # Асосий менюни чиқариш
    lang = get_user_lang(chat_id)
    update.message.reply_text(
        "Asosiy menyu 👇" if lang=="lat" else "Бош меню 👇",
        reply_markup=get_main_menu(lang)
    )

    return ConversationHandler.END

# ================= REGISTRATION =================
def save_name(update: Update, context: CallbackContext):
    chat_id = str(update.message.chat.id)
    USER_DATA[chat_id]["name"] = update.message.text
    update.message.reply_text(
        "Familiyangizni kiriting:" if USER_DATA[chat_id]["lang"] == "lat" else "Фамилиянгизни киритинг:")
    return SURNAME


def save_surname(update: Update, context: CallbackContext):
    chat_id = str(update.message.chat.id)
    USER_DATA[chat_id]["surname"] = update.message.text
    lang = USER_DATA[chat_id]["lang"]
    keyboard = [["Erkak"], ["Ayol"]] if lang == "lat" else [["Эркак"], ["Аёл"]]
    update.message.reply_text("Jinsingizni tanlang:" if lang == "lat" else "Жинсингизни танланг:",
                              reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True))
    return GENDER


def save_gender(update: Update, context: CallbackContext):
    chat_id = str(update.message.chat.id)
    text = update.message.text
    USER_DATA[chat_id]["gender"] = "male" if text in ["Erkak", "Эркак"] else "female"
    lang = USER_DATA[chat_id]["lang"]
    update.message.reply_text("Yoshingizni kiriting:" if lang == "lat" else "Ёшингизни киритинг:")
    return AGE


def save_age(update: Update, context: CallbackContext):
    chat_id = str(update.message.chat.id)
    USER_DATA[chat_id]["age"] = update.message.text
    lang = USER_DATA[chat_id]["lang"]
    contact_button = KeyboardButton("📞 Telefon raqamni yuborish" if lang == "lat" else "📞 Телефон рақамни юбориш",
                                    request_contact=True)
    update.message.reply_text("Telefon raqamingizni yuboring:" if lang == "lat" else "Телефон рақамингизни юборинг:",
                              reply_markup=ReplyKeyboardMarkup([[contact_button]], resize_keyboard=True,
                                                               one_time_keyboard=True))
    return PHONE


def save_phone(update: Update, context: CallbackContext):
    chat_id = str(update.message.chat.id)
    USER_DATA[chat_id]["phone"] = update.message.contact.phone_number
    lang = USER_DATA[chat_id]["lang"]
    location_button = KeyboardButton("Joylashuvingizni yuboring" if lang == "lat" else "Жойлашувингизни юборинг",
                                     request_location=True)
    update.message.reply_text("Joylashuvingizni yuboring" if lang == "lat" else "Жойлашувингизни юборинг",
                              reply_markup=ReplyKeyboardMarkup([[location_button]], resize_keyboard=True,
                                                               one_time_keyboard=True))
    return LOCATION


def save_location(update: Update, context: CallbackContext):
    chat_id = str(update.message.chat.id)
    loc = update.message.location

    if chat_id not in USER_DATA:
        USER_DATA[chat_id] = {}

    # 📍 Локация сақлаш
    USER_DATA[chat_id]["location"] = (loc.latitude, loc.longitude)

    # 🏙 Шаҳарни аниқлаш ва сақлаш
    city = get_city_from_location(loc.latitude, loc.longitude)
    USER_DATA[chat_id]["city"] = city

    lang = USER_DATA[chat_id].get("lang", "kr")

    USERS[chat_id] = USER_DATA[chat_id]
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(USERS, f, ensure_ascii=False, indent=2)

    # ✅ Main menu
    update.message.reply_text(
        "Asosiy menyu 👇" if lang == "lat" else "Бош меню 👇",
        reply_markup=get_main_menu(lang)
    )

    return ConversationHandler.END                                                                                    
# ================= BUTTON HANDLER =================
def button_handler(update: Update, context: CallbackContext):
    query = update.callback_query
    query.answer()

    chat_id = str(query.from_user.id)
    user = USERS.get(chat_id, {})
    lang = user.get("lang", "kr")
    city = user.get("city", "Tashkent")

    # 🔹 Шаҳар бўйича вақтлар
    times_list = RAMADAN_TIMES_BY_CITY.get(city, RAMADAN_TIMES_BY_CITY["Tashkent"])
    today_index = datetime.now().day - 1
    today_times = times_list[today_index]

    sahar = today_times.get("saharlik", "—")
    iftor = today_times.get("iftorlik", "—")

    # ================= BUTTON LOGIC =================

    if query.data == "today_sahar":
        text = f"🌙 Саҳарлик: {sahar}" if lang == "kr" else f"🌙 Saharlik: {sahar}"
        query.edit_message_text(text, reply_markup=get_back_menu(lang))

    elif query.data == "today_iftor":
        text = f"🌇 Ифторлик: {iftor}" if lang == "kr" else f"🌇 Iftorlik: {iftor}"
        query.edit_message_text(text, reply_markup=get_back_menu(lang))

    elif query.data == "today":
        text = (
            f"🌙 Саҳарлик: {sahar}\n🌇 Ифторлик: {iftor}"
            if lang == "kr"
            else f"🌙 Saharlik: {sahar}\n🌇 Iftorlik: {iftor}"
        )
        query.edit_message_text(text, reply_markup=get_back_menu(lang))

    elif query.data == "sahar_duo":
        text = DUOLAR["kr"]["sahar"] if lang == "kr" else DUOLAR["lat"]["sahar"]
        query.edit_message_text(text, reply_markup=get_back_menu(lang))

    elif query.data == "iftor_duo":
        text = DUOLAR["kr"]["iftor"] if lang == "kr" else DUOLAR["lat"]["iftor"]
        query.edit_message_text(text, reply_markup=get_back_menu(lang))

    elif query.data == "month":
        text = ""
        for i, day in enumerate(times_list[:30], 1):
            sah = day.get("saharlik", "—")
            ift = day.get("iftorlik", "—")
            if lang == "kr":
                text += f"{i}-кун: Саҳарлик {sah}, Ифторлик {ift}\n"
            else:
                text += f"{i}-kun: Saharlik {sah}, Iftorlik {ift}\n"

        query.edit_message_text(text, reply_markup=get_back_menu(lang))

    elif query.data == "calendar":
        text = "📖 Рамазон календар" if lang == "kr" else "📖 Ramazon calendar"
        query.edit_message_text(text, reply_markup=get_back_menu(lang))

    elif query.data == "back":
        text = "Бош меню 👇" if lang == "kr" else "Asosiy menyu 👇"
        query.edit_message_text(text, reply_markup=get_main_menu(lang))

def is_ramadan():
    """
    Ҳозирги сана Рамазон ойидами ёки йўқ текширади
    """
    today = datetime.now(pytz.timezone("Asia/Tashkent"))

    # 🔹 Рамазон бошланиш ва тугаш санасини киритинг
    ramadan_start = datetime(2026, 2, 18, tzinfo=pytz.timezone("Asia/Tashkent"))
    ramadan_end = datetime(2026, 3, 19, tzinfo=pytz.timezone("Asia/Tashkent"))

    return ramadan_start.date() <= today.date() <= ramadan_end.date()

def is_ramadan():
    """
    Aladhan API орқали ҳозирги кун ҳижрий ойини текширади
    """
    try:
        today = datetime.now(pytz.timezone("Asia/Tashkent"))
        date_str = today.strftime("%d-%m-%Y")

        url = f"http://api.aladhan.com/v1/gToH?date={date_str}"
        response = requests.get(url, timeout=10)
        data = response.json()

        if data.get("code") == 200:
            hijri_month = data["data"]["hijri"]["month"]["number"]
            return hijri_month == 9   # 9-ой = Рамазон

    except:
        pass

    return False

def send_prayer_notifications():
    # ❌ Агар Рамазон бўлмаса — чиқиб кетади
    if not is_ramadan():
        return

    for chat_id, user in USERS.items():
        loc = user.get("location")
        lang = user.get("lang", "kr")

        if not loc:
            continue

        lat, lon = loc
        times = get_prayer_times_by_location(lat, lon)

        now = datetime.now(pytz.timezone("Asia/Tashkent"))

        sahar_time = times["saharlik"]
        iftor_time = times["iftorlik"]

        if sahar_time:
            sahar_dt = datetime.strptime(sahar_time, "%H:%M").replace(
                year=now.year, month=now.month, day=now.day,
                tzinfo=pytz.timezone("Asia/Tashkent")
            ) - timedelta(minutes=10)

            if now.strftime("%H:%M") == sahar_dt.strftime("%H:%M"):
                text = "🌙 Саҳарликка 10 дақиқа қолди!" if lang=="kr" else "🌙 Saharlikka 10 daqiqa qoldi!"
                bot_instance.send_message(chat_id=int(chat_id), text=text)

        if iftor_time:
            iftor_dt = datetime.strptime(iftor_time, "%H:%M").replace(
                year=now.year, month=now.month, day=now.day,
                tzinfo=pytz.timezone("Asia/Tashkent")
            ) - timedelta(minutes=10)

            if now.strftime("%H:%M") == iftor_dt.strftime("%H:%M"):
                text = "🌇 Ифторликка 10 дақиқа қолди!" if lang=="kr" else "🌇 Iftorlikka 10 daqiqa qoldi!"
                bot_instance.send_message(chat_id=int(chat_id), text=text)


# ================= MAIN =================
def main():
    updater = Updater(TOKEN)
    dp = updater.dispatcher

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            LANG: [CallbackQueryHandler(language_handler, pattern="^lang_")],
            NAME: [MessageHandler(Filters.text & ~Filters.command, save_name)],
            SURNAME: [MessageHandler(Filters.text & ~Filters.command, save_surname)],
            GENDER: [MessageHandler(Filters.text & ~Filters.command, save_gender)],
            AGE: [MessageHandler(Filters.text & ~Filters.command, save_age)],
            PHONE: [MessageHandler(Filters.contact, save_phone)],
            LOCATION: [MessageHandler(Filters.location, save_location)],
        },
        fallbacks=[]
    )

    dp.add_handler(conv_handler)


    dp.add_handler(CallbackQueryHandler(button_handler))

    scheduler = BackgroundScheduler(timezone="Asia/Tashkent")
    scheduler.add_job(send_prayer_notifications, "interval", minutes=1)
    scheduler.start()


    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()