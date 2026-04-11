import os
import logging
import asyncio

# Перевірка чи вже є event loop (потрібно для деяких середовищ)
try:
    asyncio.get_running_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

from dotenv import load_dotenv
from database import Database

load_dotenv()

# Налаштування логів (щоб бачити помилки і роботу бота)
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

db = Database()

# --------- СТАНИ ДІАЛОГУ (кроки сценарію) ---------
CONSENT, NAME, CONTACT, DISABILITY, JOB, JOB_TYPE, EXPERIENCE, EXPERIENCE_TEXT, SKILLS, CONDITIONS, PRIORITY, HOURS, FINAL, CHECK_SUBSCRIPTION = range(14)

# Telegram канал для підписки
CHANNEL_USERNAME = "prosvasimi_official"
CHANNEL_LINK = "https://t.me/prosvasimi_official"

# Шлях до PDF файлу
PDF_FILE_PATH = "гайд_Як створити ефективне CV.pdf"


# --------------------------------------------------
# 1. START
# --------------------------------------------------
# Запускається коли користувач пише /start
# Бот вітається і питає чи починати консультацію
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    reply_keyboard = [["Так", "Пізніше"]]

    await update.message.reply_text(
        "Привіт 👋\n\n"
        "Я допоможу знайти роботу, яка підходить саме тобі.\n"
        "Чи потрібна тобі консультація?\n"
        "Почнемо?",
        reply_markup=ReplyKeyboardMarkup(
            reply_keyboard,
            resize_keyboard=True,
            one_time_keyboard=True,
        ),
    )

    return CONSENT


# --------------------------------------------------
# 1.5 Чи погоджується користувач почати                      ІМʼЯ КОРИСТУВАЧА 
# --------------------------------------------------
async def consent(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text.lower()

    if "так" in text:
        await update.message.reply_text(
            "Як я можу до тебе звертатися?\n"
            "(імʼя або нік)",
            reply_markup=ReplyKeyboardRemove(),
        )
        return NAME

    else:
        await update.message.reply_text(
            "Добре 🙂 Напиши /start коли будеш готовий."
        )
        return ConversationHandler.END
# --------------------------------------------------
#2 Нейм                  ІМʼЯ КОРИСТУВАЧА 
# --------------------------------------------------

# 🔥 ВСТАВЛЯЄШ СЮДИ
from telegram import KeyboardButton

async def name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["name"] = update.message.text

    contact_keyboard = [
        [KeyboardButton("Telegram")],
        [KeyboardButton("Email")],
        [KeyboardButton("Phone", request_contact=True)],
    ]

    contact_markup = ReplyKeyboardMarkup(
        contact_keyboard,
        one_time_keyboard=True,
        resize_keyboard=True
    )

    await update.message.reply_text(
        "Як з тобою звʼязатися?",
        reply_markup=contact_markup
    )

    return CONTACT

# --------------------------------------------------
#2/3 contact
# --------------------------------------------------

async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:




    # --- якщо натиснув кнопку телефону ---
    if update.message.contact:
        phone = update.message.contact.phone_number
        context.user_data["contact"] = phone

        await update.message.reply_text(f"Збережено телефон: {phone}")
        return  await disability(update, context)

    text = update.message.text

    # --- якщо ми вже ЧЕКАЄМО ввід ---
    if context.user_data.get("contact_type") == "email":
        context.user_data["contact"] = text
        await update.message.reply_text(f"Email збережено: {text}")
        context.user_data.pop("contact_type", None)
        return  await disability(update, context)

    if context.user_data.get("contact_type") == "phone":
        context.user_data["contact"] = text
        await update.message.reply_text(f"Телефон збережено: {text}")
        context.user_data.pop("contact_type", None)
        return  await disability(update, context)

    if context.user_data.get("contact_type") == "telegram_manual":
        context.user_data["contact"] = text
        await update.message.reply_text(f"Збережено Telegram: {text}")
        context.user_data.pop("contact_type", None)
        return  await disability(update, context)

    # --- TELEGRAM ---
    if text == "Telegram":
        username = update.effective_user.username

        if username:
            context.user_data["contact"] = f"@{username}"
            await update.message.reply_text(f"Збережено: @{username}")
            return  await disability(update, context)
        else:
            context.user_data["contact_type"] = "telegram_manual"
            await update.message.reply_text("Введи свій Telegram username:")
            return CONTACT

    # --- EMAIL ---
    elif text == "Email":
        context.user_data["contact_type"] = "email"
        await update.message.reply_text("Напиши свій email:")
        return CONTACT

    # --- PHONE ---
    elif text == "Phone":
        context.user_data["contact_type"] = "phone"
        await update.message.reply_text("Напиши свій номер телефону:")
        return CONTACT

# --------------------------------------------------
# 3. РІВЕНЬ ІНВАЛІДНОСТІ
# --------------------------------------------------
# Зберігає контакт користувача
async def disability(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    context.user_data["disability"] = update.message.text

    reply_keyboard = [["легка", "середня", "значна"]]

    await update.message.reply_text(
        "Яка в тебе інвалідність?",
        reply_markup=ReplyKeyboardMarkup(
            reply_keyboard,
            resize_keyboard=True,
            one_time_keyboard=True,
        ),
    )

    return JOB


# --------------------------------------------------
# 3.5 РОБОТИ
# --------------------------------------------------
async def job(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    context.user_data["job"] = update.message.text

    reply_keyboard = [
        ["Віддалену", "В офісі"],
        ["Часткова зайнятість", "Не знаю — потрібна порада"],
    ]

    await update.message.reply_text(
        "Яку роботу ти шукаєш?",
        reply_markup=ReplyKeyboardMarkup(
            reply_keyboard,
            resize_keyboard=True,
        ),
    )

    return JOB_TYPE


# --------------------------------------------------
# 4. ТИП  РОБОТИ
# --------------------------------------------------
async def job_type(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    context.user_data["job_type"] = update.message.text

    reply_keyboard = [["Так", "Ні", "Дуже невеликий"]]

    await update.message.reply_text(
        "Чи є у тебе досвід роботи?",
        reply_markup=ReplyKeyboardMarkup(
            reply_keyboard,
            resize_keyboard=True,
        ),
    )

    return EXPERIENCE



# --------------------------------------------------
# 5. ЧИ Є ДОСВІД
# --------------------------------------------------
async def experience(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    context.user_data["experience"] = update.message.text

    if "так" in update.message.text.lower():

        await update.message.reply_text(
            "Напиши 1–2 речення, чим ти займався/лась.",
            reply_markup=ReplyKeyboardRemove()
        )

        return EXPERIENCE_TEXT

    else:

        await update.message.reply_text(
            "Що ти вмієш або що тобі вдається найкраще?",
            reply_markup=ReplyKeyboardRemove()
        )

        return SKILLS
# --------------------------------------------------
# 5.5 ОПИС ДОСВІДУ
# --------------------------------------------------
async def experience_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    context.user_data["experience_text"] = update.message.text

    await update.message.reply_text(
        "Що ти вмієш або що тобі вдається найкраще?"
    )

    return SKILLS
# --------------------------------------------------
# 6. НАВИЧКИ
# --------------------------------------------------
async def skills(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    context.user_data["skills"] = update.message.text

    reply_keyboard = [["Так", "Ні", "Хочу пояснити пізніше"]]

    await update.message.reply_text(
        "Чи потрібні тобі особливі умови на роботі?",
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True),
    )

    return CONDITIONS


# --------------------------------------------------
# 7. ОСОБЛИВІ УМОВИ
# --------------------------------------------------
async def conditions(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    context.user_data["conditions"] = update.message.text

    reply_keyboard = [
        ["Спокійна робота"],
        ["Стабільний дохід"],
        ["Робота з дому"],
        ["Навчитися новому"],
    ]

    await update.message.reply_text(
        "Що для тебе важливіше зараз?",
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True),
    )

    return PRIORITY


# --------------------------------------------------
# 8. ПРІОРИТЕТ
# --------------------------------------------------
async def priority(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    context.user_data["priority"] = update.message.text

    reply_keyboard = [["2–4", "4–6"], ["6–8", "Поки не знаю"]]

    await update.message.reply_text(
        "Скільки годин на день ти готовий працювати?",
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True),
    )

    return HOURS


# --------------------------------------------------
# 9. ГОДИНИ РОБОТИ
# --------------------------------------------------
async def hours(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    context.user_data["hours"] = update.message.text

    reply_keyboard = [
        ["Показати варіанти"],
        ["Поговорити з консультантом"],
    ]

    await update.message.reply_text(
        "Добре.\n"
        "Я підберу варіанти, які підходять людям у схожій ситуації.",
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True),
    )

    return FINAL


# --------------------------------------------------
# 10. ФІНАЛ
# --------------------------------------------------
async def final(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    user_id = db.get_or_create_user(
        update.effective_user.id,
        update.effective_user.username
    )

    db.save_profile(user_id, context.user_data)

    await update.message.reply_text(
        "Дякую за відповіді!\n"
        "Ми скоро запропонуємо варіанти роботи.",
        reply_markup=ReplyKeyboardRemove(),
    )

    # Просимо підписатися на канал
    keyboard = [
        [InlineKeyboardButton("📢 Підписатися на канал", url=CHANNEL_LINK)],
        [InlineKeyboardButton("✅ Я підписався/лась", callback_data="check_subscription")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "Щоб отримати корисний гайд «Як створити ефективне CV», "
        "підпишись на наш канал 👇",
        reply_markup=reply_markup
    )

    return CHECK_SUBSCRIPTION


# --------------------------------------------------
# 11. ПЕРЕВІРКА ПІДПИСКИ
# --------------------------------------------------
async def check_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    try:
        # Перевіряємо чи користувач підписаний на канал
        chat_member = await context.bot.get_chat_member(f"@{CHANNEL_USERNAME}", user_id)
        
        if chat_member.status in ["member", "administrator", "creator"]:
            # Користувач підписаний - надсилаємо PDF
            await query.edit_message_text("Дякую за підписку! 🎉\nНадсилаю тобі гайд...")
            
            # Надсилаємо PDF файл
            with open(PDF_FILE_PATH, "rb") as pdf_file:
                await context.bot.send_document(
                    chat_id=user_id,
                    document=pdf_file,
                    filename="Як створити ефективне CV.pdf",
                    caption="📄 Ось твій гайд «Як створити ефективне CV»!\nУспіхів у пошуку роботи! 💪"
                )
            
            return ConversationHandler.END
        else:
            # Користувач не підписаний
            keyboard = [
                [InlineKeyboardButton("📢 Підписатися на канал", url=CHANNEL_LINK)],
                [InlineKeyboardButton("✅ Я підписався/лась", callback_data="check_subscription")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(
                "❌ Ти ще не підписаний/а на канал.\n"
                "Підпишись, щоб отримати гайд 👇",
                reply_markup=reply_markup
            )
            return CHECK_SUBSCRIPTION
            
    except Exception as e:
        logger.error(f"Error checking subscription: {e}")
        # Якщо помилка - все одно надсилаємо PDF
        await query.edit_message_text("Надсилаю тобі гайд...")
        
        try:
            with open(PDF_FILE_PATH, "rb") as pdf_file:
                await context.bot.send_document(
                    chat_id=user_id,
                    document=pdf_file,
                    filename="Як створити ефективне CV.pdf",
                    caption="📄 Ось твій гайд «Як створити ефективне CV»!\nУспіхів у пошуку роботи! 💪"
                )
        except Exception as pdf_error:
            logger.error(f"Error sending PDF: {pdf_error}")
            await context.bot.send_message(
                chat_id=user_id,
                text="На жаль, не вдалося надіслати файл. Зверніться до адміністратора."
            )
        
        return ConversationHandler.END

# --------------------------------------------------
# СКАСУВАННЯ ДІАЛОГУ
# --------------------------------------------------
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    await update.message.reply_text(
        "Операцію скасовано.",
        reply_markup=ReplyKeyboardRemove(),
    )

    return ConversationHandler.END


# --------------------------------------------------
# ГОЛОВНА ФУНКЦІЯ ЗАПУСКУ БОТА
# --------------------------------------------------
def main():

    token = os.getenv("TELEGRAM_BOT_TOKEN")

    application = Application.builder().token(token).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CONSENT: [MessageHandler(filters.TEXT, consent)],
            NAME: [MessageHandler(filters.TEXT, name)],
           CONTACT: [MessageHandler(filters.TEXT | filters.CONTACT, contact)],
            DISABILITY: [MessageHandler(filters.TEXT, disability)],
            JOB: [MessageHandler(filters.TEXT, job_type)],
            JOB_TYPE: [MessageHandler(filters.TEXT, job_type)],
            EXPERIENCE: [MessageHandler(filters.TEXT, experience)],
            EXPERIENCE_TEXT: [MessageHandler(filters.TEXT, experience_text)],
            SKILLS: [MessageHandler(filters.TEXT, skills)],
            CONDITIONS: [MessageHandler(filters.TEXT, conditions)],
            PRIORITY: [MessageHandler(filters.TEXT, priority)],
            HOURS: [MessageHandler(filters.TEXT, hours)],
            FINAL: [MessageHandler(filters.TEXT, final)],
            CHECK_SUBSCRIPTION: [CallbackQueryHandler(check_subscription)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    application.add_handler(conv_handler)

    logger.info("Bot started!")

    application.run_polling()


if __name__ == "__main__":
    main()