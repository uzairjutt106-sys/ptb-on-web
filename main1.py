from flask import Flask
from threading import Thread
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
import os

BOT_TOKEN = "8027538894:AAHM68ckyxHN7QPKCPOLrscn_BTM5j6avCI"
Groups_file = "group.txt"
active_chats = set()
reminder_job = None   # keep global reference

# --- Flask App ---
app_flask = Flask(__name__)

@app_flask.route("/")
def home():
    return "Flask + Telegram bot running!"

# --- Load groups ---
def load_group():
    if os.path.exists(Groups_file):
        with open(Groups_file, "r") as f:
            for line in f:
                chat_id = int(line.strip())
                active_chats.add(chat_id)
                print(f"📂 Loaded group: {chat_id}")

# --- Save group ---
def save_group(chat_id):
    if chat_id not in active_chats:
        with open(Groups_file, "a") as f:   # append mode
            f.write(str(chat_id) + "\n")
        active_chats.add(chat_id)
        print(f"💾 Saved group: {chat_id}")

# --- Bot Handlers ---
async def check_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    print(f"📌 Chat ID = {chat_id}")

    if chat_id not in active_chats:
        save_group(chat_id)

    await update.message.reply_text("👋 Hello! PTB is running.")

    message = update.message.text
    user = update.message.from_user.first_name
    
    if "http://" in message or "https://" in message or "www." in message:
        await update.message.delete()
        print(f"Deleted a link from {user}")

async def send_reminder(context: ContextTypes.DEFAULT_TYPE): 
    print(" Reminder start")
    for chat_id in list(active_chats):
        try: 
            await context.bot.send_message(chat_id=chat_id, text="Link messages are not allowed!")
            print(f" Reminder sent to {chat_id}")
        except Exception as e:    
            print(f" Can’t send reminder to {chat_id}: {e}")

# --- Command to stop reminders ---
async def stop_reminder(update: Update, context: ContextTypes.DEFAULT_TYPE):

    job = getattr(context.application, "reminder_job", None)
    if job:
        job.schedule_removal()
        context.application.reminder_job = None
        await update.message.reply_text("⏹ Reminder stopped!")
        print("Reminder job stopped.")
    else:
        await update.message.reply_text("No active reminder job found.")

# --- Run Flask ---
def run_flask():
    app_flask.run(host="0.0.0.0", port=5000)

# --- Run Bot ---
def run_bot():
    global reminder_job
    load_group()  # load saved groups

    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_message))
    app.add_handler(CommandHandler("stopreminder", stop_reminder))

    # Start reminder job
    reminder_job = app.job_queue.run_repeating(send_reminder, interval=60, first=10)
    print("🤖 Bot is running...")
    app.run_polling()

# --- Main ---
if __name__ == "__main__":
    Thread(target=run_flask).start()  
    run_bot()                         
