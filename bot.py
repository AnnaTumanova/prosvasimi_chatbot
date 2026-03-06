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
        f"Hello {user.first_name}! 👋\n\n"
        "I'm here to help you record your work experience.\n"
        "Let's start with your work history.\n\n"
        "What is the name of the company you worked/work at?",
        reply_markup=ReplyKeyboardRemove(),
    )
    return COMPANY


async def company(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["company_name"] = update.message.text
    
    await update.message.reply_text(
        f"Great! You worked at {update.message.text}.\n\n"
        "What was/is your position or job title?"
    )
    return POSITION


async def position(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["position"] = update.message.text
    
    await update.message.reply_text(
        "How many years of experience do you have in this role?\n"
        "(e.g., '2 years', '6 months', '3+ years')"
    )
    return YEARS


async def years(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["years_of_experience"] = update.message.text
    
    await update.message.reply_text(
        "Please describe your main responsibilities and achievements in this role.\n"
        "(You can write a brief summary or detailed description)"
    )
    return RESPONSIBILITIES


async def responsibilities(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["responsibilities"] = update.message.text
    
    reply_keyboard = [["Yes", "No"]]
    await update.message.reply_text(
        "Is this your current job?",
        reply_markup=ReplyKeyboardMarkup(
            reply_keyboard, one_time_keyboard=True, resize_keyboard=True
        ),
    )
    return IS_CURRENT


async def is_current(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    is_current_job = update.message.text.lower() == "yes"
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
    
    reply_keyboard = [["Yes, add more", "No, I'm done"]]
    await update.message.reply_text(
        "✅ Your work experience has been saved!\n\n"
        f"📍 Company: {context.user_data['company_name']}\n"
        f"💼 Position: {context.user_data['position']}\n"
        f"⏱ Experience: {context.user_data['years_of_experience']}\n"
        f"📋 Current job: {'Yes' if is_current_job else 'No'}\n\n"
        "Would you like to add another work experience?",
        reply_markup=ReplyKeyboardMarkup(
            reply_keyboard, one_time_keyboard=True, resize_keyboard=True
        ),
    )
    return ADD_MORE


async def add_more(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if "yes" in update.message.text.lower():
        context.user_data.clear()
        await update.message.reply_text(
            "Let's add another work experience.\n\n"
            "What is the name of the company?",
            reply_markup=ReplyKeyboardRemove(),
        )
        return COMPANY
    else:
        await update.message.reply_text(
            "Thank you for sharing your work experience! 🎉\n\n"
            "You can use /start to add more experiences anytime,\n"
            "or /view to see all your saved experiences.",
            reply_markup=ReplyKeyboardRemove(),
        )
        return ConversationHandler.END


async def view_experiences(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    experiences = db.get_user_experiences(user.id)
    
    if not experiences:
        await update.message.reply_text(
            "You haven't added any work experience yet.\n"
            "Use /start to begin adding your work history."
        )
        return
    
    message = "📋 Your Work Experience:\n\n"
    for i, exp in enumerate(experiences, 1):
        current_badge = " (Current)" if exp["is_current_job"] else ""
        message += (
            f"**{i}. {exp['company_name']}**{current_badge}\n"
            f"   Position: {exp['position']}\n"
            f"   Experience: {exp['years_of_experience']}\n"
            f"   Responsibilities: {exp['responsibilities'][:100]}{'...' if len(exp['responsibilities']) > 100 else ''}\n\n"
        )
    
    await update.message.reply_text(message, parse_mode="Markdown")


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "Operation cancelled. Use /start to begin again.",
        reply_markup=ReplyKeyboardRemove(),
    )
    context.user_data.clear()
    return ConversationHandler.END


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "📖 Available Commands:\n\n"
        "/start - Start adding work experience\n"
        "/view - View all your saved experiences\n"
        "/cancel - Cancel current operation\n"
        "/help - Show this help message"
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
