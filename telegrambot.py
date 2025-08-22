from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Replace with your bot token
BOT_TOKEN = "8427319194:AAGPuAdP63fd5w9Zu9F88JhNiQaRMWXxzVY"

# Define /start command handler
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hello World")

def main():
    # Create the application
    app = Application.builder().token(BOT_TOKEN).build()

    # Add /start handler
    app.add_handler(CommandHandler("start", start))

    # Run the bot
    app.run_polling()

if __name__ == "__main__":
    main()
