from telegram import InlineKeyboardButton, InlineKeyboardMarkup

# ---------------- MAIN MENU ----------------
def get_main_menu(lang="kr"):
    if lang == "kr":
        buttons = [
            [InlineKeyboardButton("Саҳарлик / Saharlik", callback_data="today_sahar"),
             InlineKeyboardButton("Ифторлик / Iftorlik", callback_data="today_iftor")],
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

# ---------------- BACK MENU ----------------
def get_back_menu(lang="kr"):
    if lang == "kr":
        return InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Орқага", callback_data="back")]])
    else:
        return InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Orqaga", callback_data="back")]])

# ---------------- MONTH MENU ----------------
def get_month_menu(lang="kr"):
    # Bu funksiya misol tariqasida, keyin haqiqiy oylik jadval qo'shilishi mumkin
    if lang == "kr":
        buttons = [
            [InlineKeyboardButton("1-кун: Саҳарлик 04:30, Ифторлик 19:00", callback_data="day_1")],
            [InlineKeyboardButton("2-кун: Саҳарлик 04:31, Ифторлик 19:01", callback_data="day_2")],
            [InlineKeyboardButton("⬅️ Орқага", callback_data="back")]
        ]
    else:
        buttons = [
            [InlineKeyboardButton("1-kun: Saharlik 04:30, Iftorlik 19:00", callback_data="day_1")],
            [InlineKeyboardButton("2-kun: Saharlik 04:31, Iftorlik 19:01", callback_data="day_2")],
            [InlineKeyboardButton("⬅️ Orqaga", callback_data="back")]
        ]
    return InlineKeyboardMarkup(buttons)

# ---------------- CALENDAR MENU ----------------
def get_calendar_menu(lang="kr"):
    if lang == "kr":
        buttons = [
            [InlineKeyboardButton("Календарни кўриш", callback_data="calendar_view")],
            [InlineKeyboardButton("⬅️ Орқага", callback_data="back")]
        ]
    else:
        buttons = [
            [InlineKeyboardButton("Ko‘rish calendar", callback_data="calendar_view")],
            [InlineKeyboardButton("⬅️ Orqaga", callback_data="back")]
        ]
    return InlineKeyboardMarkup(buttons)