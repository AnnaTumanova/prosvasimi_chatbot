# Work Experience Telegram Bot

A Telegram chatbot that collects and stores user work experience information in a SQLite database.

## Features

- Interactive conversation flow to collect work experience
- Stores data in SQLite database
- View all saved work experiences
- Add multiple work experiences
- User-friendly keyboard buttons

## Setup

### 1. Create a Telegram Bot

1. Open Telegram and search for [@BotFather](https://t.me/BotFather)
2. Send `/newbot` command
3. Follow the instructions to create your bot
4. Copy the bot token provided by BotFather

### 2. Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your bot token
TELEGRAM_BOT_TOKEN=your_bot_token_here
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Bot

```bash
python bot.py
```

## Commands

- `/start` - Start adding work experience
- `/view` - View all saved work experiences
- `/cancel` - Cancel current operation
- `/help` - Show help message

## Data Collected

The bot collects the following information for each work experience:

- Company name
- Position/Job title
- Years of experience
- Responsibilities and achievements
- Whether it's the current job

## Database

Data is stored in `work_experience.db` SQLite database with two tables:

- `users` - Stores Telegram user information
- `work_experience` - Stores work experience entries linked to users
