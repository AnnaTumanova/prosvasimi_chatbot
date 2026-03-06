import os
import logging
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)
from dotenv import load_dotenv
from database import Database

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

db = Database()

COMPANY, POSITION, YEARS, RESPONSIBILITIES, IS_CURRENT, ADD_MORE = range(6)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user = update.effective_user
    db.get_or_create_user(
        telegram_id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
    )
    
    await update.message.reply_text(
        f"Привіт, {user.first_name}! 👋\n\n"
        "Я допоможу тобі записати твій досвід роботи.\n"
        "Давай почнемо з твоєї історії роботи.\n\n"
        "Як називається компанія, в якій ти працював/працюєш?!!",
        reply_markup=ReplyKeyboardRemove(),
    )
    return COMPANY


async def company(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["company_name"] = update.message.text
    
    await update.message.reply_text(
        f"Чудово! Ти працював у {update.message.text}.\n\n"
        "Яка була/є твоя посада?"
    )
    return POSITION


async def position(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["position"] = update.message.text
    
    await update.message.reply_text(
        "Скільки років досвіду ти маєш на цій посаді?\n"
        "(наприклад, '2 роки', '6 місяців', '3+ роки')"
    )
    return YEARS


async def years(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["years_of_experience"] = update.message.text
    
    await update.message.reply_text(
        "Опиши свої основні обов'язки та досягнення на цій посаді.\n"
        "(Можеш написати короткий опис або детальний)"
    )
    return RESPONSIBILITIES


async def responsibilities(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["responsibilities"] = update.message.text
    
    reply_keyboard = [["Так", "Ні"]]
    await update.message.reply_text(
        "Це твоя поточна робота?",
        reply_markup=ReplyKeyboardMarkup(
            reply_keyboard, one_time_keyboard=True, resize_keyboard=True
        ),
    )
    return IS_CURRENT


async def is_current(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    is_current_job = update.message.text.lower() in ["так", "yes"]
    context.user_data["is_current_job"] = is_current_job
    
    user = update.effective_user
    user_id = db.get_or_create_user(telegram_id=user.id)
    
    db.save_work_experience(
        user_id=user_id,
        company_name=context.user_data["company_name"],
        position=context.user_data["position"],
        years_of_experience=context.user_data["years_of_experience"],
        responsibilities=context.user_data["responsibilities"],
        is_current_job=is_current_job,
    )
    
    reply_keyboard = [["Так, додати ще", "Ні, завершити"]]
    await update.message.reply_text(
        "✅ Твій досвід роботи збережено!\n\n"
        f"📍 Компанія: {context.user_data['company_name']}\n"
        f"💼 Посада: {context.user_data['position']}\n"
        f"⏱ Досвід: {context.user_data['years_of_experience']}\n"
        f"📋 Поточна робота: {'Так' if is_current_job else 'Ні'}\n\n"
        "Бажаєш додати ще один досвід роботи?",
        reply_markup=ReplyKeyboardMarkup(
            reply_keyboard, one_time_keyboard=True, resize_keyboard=True
        ),
    )
    return ADD_MORE


async def add_more(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if "так" in update.message.text.lower() or "yes" in update.message.text.lower():
        context.user_data.clear()
        await update.message.reply_text(
            "Давай додамо ще один досвід роботи.\n\n"
            "Як називається компанія?",
            reply_markup=ReplyKeyboardRemove(),
        )
        return COMPANY
    else:
        await update.message.reply_text(
            "Дякую, що поділився своїм досвідом роботи! 🎉\n\n"
            "Ти можеш використати /start щоб додати більше досвіду,\n"
            "або /view щоб переглянути всі збережені записи.",
            reply_markup=ReplyKeyboardRemove(),
        )
        return ConversationHandler.END


async def view_experiences(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    experiences = db.get_user_experiences(user.id)
    
    if not experiences:
        await update.message.reply_text(
            "Ти ще не додав жодного досвіду роботи.\n"
            "Використай /start щоб почати додавати історію роботи."
        )
        return
    
    message = "📋 Твій досвід роботи:\n\n"
    for i, exp in enumerate(experiences, 1):
        current_badge = " (Поточна)" if exp["is_current_job"] else ""
        message += (
            f"**{i}. {exp['company_name']}**{current_badge}\n"
            f"   Посада: {exp['position']}\n"
            f"   Досвід: {exp['years_of_experience']}\n"
            f"   Обов'язки: {exp['responsibilities'][:100]}{'...' if len(exp['responsibilities']) > 100 else ''}\n\n"
        )
    
    await update.message.reply_text(message, parse_mode="Markdown")


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "Операцію скасовано. Використай /start щоб почати знову.",
        reply_markup=ReplyKeyboardRemove(),
    )
    context.user_data.clear()
    return ConversationHandler.END


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "📖 Доступні команди:\n\n"
        "/start - Почати додавати досвід роботи\n"
        "/view - Переглянути всі збережені записи\n"
        "/cancel - Скасувати поточну операцію\n"
        "/help - Показати це повідомлення"
    )


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN not found in environment variables")
    
    application = Application.builder().token(token).build()
    
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            COMPANY: [MessageHandler(filters.TEXT & ~filters.COMMAND, company)],
            POSITION: [MessageHandler(filters.TEXT & ~filters.COMMAND, position)],
            YEARS: [MessageHandler(filters.TEXT & ~filters.COMMAND, years)],
            RESPONSIBILITIES: [MessageHandler(filters.TEXT & ~filters.COMMAND, responsibilities)],
            IS_CURRENT: [MessageHandler(filters.TEXT & ~filters.COMMAND, is_current)],
            ADD_MORE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_more)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    
    application.add_handler(conv_handler)
    application.add_handler(CommandHandler("view", view_experiences))
    application.add_handler(CommandHandler("help", help_command))
    
    logger.info("Bot started!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
