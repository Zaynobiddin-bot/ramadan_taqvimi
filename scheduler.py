from apscheduler.schedulers.background import BackgroundScheduler
from ramadan import get_today_times
from users import get_all_users, get_user_city, get_user_lang
from telegram import Bot
from datetime import datetime
import pytz

# =================== Telegram Bot ===================
TOKEN = "8787493994:AAFjZUximTvvCO2lOPrWM6phMXd3auiGadg"
bot = Bot(token=TOKEN)

# =================== Scheduler тайёрлаш ===================
# Хар доим pytz.timezone ишлатамиз
tz_default = pytz.timezone("Asia/Tashkent")
scheduler = BackgroundScheduler(timezone=tz_default)

# =================== Reminder функцияси ===================
def schedule_user_reminders():
    """Ҳар бир фойдаланувчи учун саҳар ва ифтор вақтларини текшириш"""
    users = get_all_users()
    for chat_id in users:
        # chat_id USERS файлида string сифатида сақланган
        chat_id_int = int(chat_id)
        city = get_user_city(chat_id_int) or "Tashkent"
        lang = get_user_lang(chat_id_int) or "kr"
        times = get_today_times(chat_id_int, lang=lang)

        # Шаҳар таймзонини олиш ва now
        tz_name = times.get("tz", "Asia/Tashkent")
        tz = pytz.timezone(tz_name)
        now = datetime.now(tz)

        sah_hour, sah_minute = map(int, times["saharlik"].split(":"))
        ift_hour, ift_minute = map(int, times["iftorlik"].split(":"))

        # Агар ҳозир саҳарлик вақти бўлса хабар юбориш
        if now.hour == sah_hour and now.minute == sah_minute:
            bot.send_message(
                chat_id_int,
                f"🌅 Саҳарлик вақти: {times['saharlik']}\nDuoni ўқишни унутманг!"
            )

        # Агар ҳозир ифторлик вақти бўлса хабар юбориш
        if now.hour == ift_hour and now.minute == ift_minute:
            bot.send_message(
                chat_id_int,
                f"🌙 Ифторлик вақти: {times['iftorlik']}\nDuoni ўқишни унутманг!"
            )

# =================== Scheduler старт ===================
def start_scheduler():
    """Scheduler ни бошлаш ва ҳар минут текширув қўйиш"""
    scheduler.add_job(schedule_user_reminders, "interval", minutes=1)
    scheduler.start()
    print("✅ Scheduler ishga tushdi va har minut tekshiradi")

# =================== Main ===================
if __name__ == "__main__":
    start_scheduler()