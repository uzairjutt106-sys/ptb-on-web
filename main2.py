from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
import os


BOT_TOKEN =  "8027538894:AAHM68ckyxHN7QPKCPOLrscn_BTM5j6avCI"
GROUPS_FILE = "groups.txt"
active_chats = set()

# --- Load groups on startup ---
def load_groups():
    if os.path.exists(GROUPS_FILE):
        with open(GROUPS_FILE, "r") as f:   # read mode
            for line in f:
                chat_id = int(line.strip())
                active_chats.add(chat_id)
                print(f"📂 Loaded group: {chat_id}")

# --- Save new group ---
def save_group(chat_id):
    if chat_id not in active_chats:   # prevent duplicates
        with open(GROUPS_FILE, "a") as f:   # append mode
            f.write(str(chat_id) + "\n")
        print(f"💾 Saved new group: {chat_id}")

# Detect messages
async def check_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if chat_id not in active_chats:
        active_chats.add(chat_id)
        save_group(chat_id)

    print(f"📌 Chat ID active: {chat_id}")  

    message = update.message.text
    user = update.message.from_user.first_name  

    await update.message.reply_text("Hello! I am alive 🚀")

    if "http://" in message or "https://" in message or "www." in message:
        await update.message.delete()
        print(f"❌ Deleted a link message from {user}")

# Send reminders
async def send_reminder(context: ContextTypes.DEFAULT_TYPE):
    print("⏰ Reminder job triggered")
    for chat_id in list(active_chats):
        try:
            await context.bot.send_message(chat_id=chat_id, text="⏰ Reminder: Link messages are not allowed!")
            print(f"✅ Reminder sent to {chat_id}")
        except Exception as e:
            print(f"⚠️ Can’t send reminder to {chat_id}: {e}")

def main():
    load_groups()  # ✅ load saved groups at startup

    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_message))

    app.job_queue.run_repeating(send_reminder, interval=60, first=10)  # 60 sec for testing

    print("🤖 Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
