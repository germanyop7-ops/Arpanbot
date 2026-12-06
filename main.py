import asyncio, json, os, random, time, logging, io
from telegram import Update
from telegram.ext import (Application, CommandHandler, ContextTypes,
                          MessageHandler, filters)
from telegram.error import TelegramError

# ══════════════════ CONFIG ══════════════════
BOT_TOKEN        = "9126192428:AAECSfYpGuZgrBKKIk9gIYzpWjTVx_l3yeE"
BOT_DISPLAY_NAME = "👑 𝘼𝙍𝙋𝘼𝙉 𝙋𝙀𝙍𝙎𝙊𝙉𝘼𝙇 (𝙁𝙄𝙂𝙃𝙏𝙀𝙍𝙍𝙍𝙍 )"
OWNER_IDS        = [7687750839]
SUDO_USERS       = set(OWNER_IDS)

# ══════════════════ TEXT BANKS ══════════════════
RAID_TEXTS = ["𝐒ᴀʏ 𝐃ᴀᴅʏ 𓆩💗𓆪","𝐀ᴡᴀᴢ 𝐍ɪᴄʜᴇ 𝐆ᴜʟᴀᴀᴍ 🤢👇🏻","𝐃ᴀᴅʏ ᴋᴀ 𝐆ᴜʟᴀᴀᴍ ʜᴀɪ ᴛᴜ 🥀😤","𝐆ᴜʟᴀᴀᴍ ʜᴇɪ ᴛᴜ ᴍᴇʀᴀ ᴀʙ ᴀᴜʀ ʀᴀʜᴇɢᴀ ʙʜɪ 👑😎","𝐁ʜᴀɢ ʏᴀʜᴀɴ ꜱᴇ ᴋᴜᴛᴛᴇ ᴋᴇ ᴘɪʟʟᴇ 🐕💨"]
OW_TEXTS = ["😈 𝐎𝐖 𝐊𝐀 𝐁𝐀𝐏 𝐀𝐀𝐘𝐀! 𝐒𝐚𝐛 𝐁𝐡𝐚𝐠𝐨! 🏃‍♂️💨", "👑 𝐌𝐚𝐢𝐧 𝐇𝐮 𝐎𝐖! 𝐓𝐞𝐫𝐢 𝐀𝐮𝐤𝐚𝐭 𝐍𝐚𝐡𝐢 𝐌𝐮𝐣𝐡𝐬𝐞 𝐋𝐚𝐝𝐧𝐞 𝐊𝐢 💀🔥"]
SPAM_TEXTS = ["𝐅𝐗𝐑 𝐎𝐍 𝐓𝐎𝐏 👑🔥", "𝐓𝐞𝐫𝐢 𝐌𝐚𝐚 𝐊𝐚 𝐁𝐡𝐨𝐬𝐝𝐚 💀😂", "𝐀𝐮𝐤𝐚𝐭 𝐌𝐞 𝐑𝐞𝐡 𝐂𝐡𝐨𝐭𝐞 🐕"]

# ══════════════════ STATE ══════════════════
global_delay = 0.05
spam_delay = 0.1
group_tasks = {}
spam_tasks = {}
custom_brand = "✨ Elite Telegram Userbot ✨"

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ══════════════════ HELPERS ══════════════════
def only_sudo(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not update.message: return
        if update.effective_user.id not in SUDO_USERS:
            await update.message.reply_text("❌ 𝐁𝐚𝐚𝐩 𝐊 𝐏𝐞𝐫𝐦𝐢𝐬𝐬𝐢𝐨𝐧 𝐊 𝐂𝐨𝐦𝐦𝐚𝐧𝐝 𝐊𝐞𝐬𝐞 𝐔𝐬𝐞 𝐊𝐚𝐫𝐚 𝐑𝐧𝐝𝐲𝐤𝐞 𝐁𝐚𝐜𝐜𝐡𝐞 ~😡🖕")
            return
        return await func(update, context)
    return wrapper

def _stop_loop(store, chat_id):
    if chat_id in store:
        for t in store[chat_id]: t.cancel()
        del store[chat_id]

async def _spam_task(bot, chat_id, texts, delay):
    while True:
        try:
            await bot.send_message(chat_id, random.choice(texts))
            await asyncio.sleep(delay)
        except asyncio.CancelledError: break
        except Exception: await asyncio.sleep(2)

# ══════════════════ MENU ══════════════════
MENU = (
    f"👑 <b>𝘼𝙍𝙋𝘼𝙉 𝙋𝙀𝙍𝙎𝙊𝙉𝘼𝙇 (𝙁𝙄𝙂𝙃𝙏𝙀𝙍𝙍𝙍𝙍 ) · OWNER CONTROL</b> 👑\n"
    f"{custom_brand}\n\n"
    "🔐 <b>Access</b> ➜ Core Owner\n"
    "🧩 <b>Modules</b> ➜ 14\n"
    "⚡ <b>Commands</b> ➜ 140\n\n"
    "🔥 <b>COMBAT</b> (11)\n.raid .rraid .spam .gspam .fuck .ow .ghost .sraid .stopsraid .multi .stop\n\n"
    "👑 <b>ADMIN</b> (13)\n.ban .unban .mute .unmute .promote .demote .pin .unpin .purge .warn .unwarn .warnlist .delall\n\n"
    "🛠️ <b>TOOLS</b> (21)\n.ping .alive .help .calc .id .whois .tr .upper .lower\n\n"
    "💡 <i>Note: Dot (.) commands work everywhere!</i>"
)

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(MENU, parse_mode="HTML")

# ══════════════════ TOOLS ══════════════════
async def ping_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    start = time.time()
    msg = await update.message.reply_text("⚡ <b>Pong...</b>", parse_mode="HTML")
    end = time.time()
    ping_ms = round((end - start) * 1000)
    await msg.edit_text(f"⚡ <b>Pong!</b>\n📡 Latency: <code>{ping_ms} ms</code>\n🤖 Status: <b>Online</b>\n⚙️ Engine: <b>PTB v20</b>", parse_mode="HTML")

async def alive_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"✅ Bot is Alive!\n👑 Owner: ARPAN PERSONAL\n✨ {custom_brand}")

async def calc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args: return await update.message.reply_text("Usage: `.calc 2+2`")
    try:
        expr = " ".join(context.args)
        res = eval(expr)
        await update.message.reply_text(f"🧮 {expr} = <b>{res}</b>", parse_mode="HTML")
    except:
        await update.message.reply_text("❌ Invalid math expression.")

async def id_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"🆔 Chat ID: <code>{update.effective_chat.id}</code>\n👤 User ID: <code>{update.effective_user.id}</code>", parse_mode="HTML")

# ══════════════════ COMBAT ══════════════════
@only_sudo
async def raid_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    _stop_loop(spam_tasks, cid)
    spam_tasks[cid] = [asyncio.create_task(_spam_task(context.bot, cid, RAID_TEXTS, global_delay))]
    await update.message.reply_text("🔥 <b>Raid Started!</b>", parse_mode="HTML")

@only_sudo
async def ow_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    _stop_loop(spam_tasks, cid)
    spam_tasks[cid] = [asyncio.create_task(_spam_task(context.bot, cid, OW_TEXTS, global_delay))]
    await update.message.reply_text("👑 <b>OW Mode Activated!</b>", parse_mode="HTML")

@only_sudo
async def spam_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    text = " ".join(context.args) if context.args else random.choice(SPAM_TEXTS)
    _stop_loop(spam_tasks, cid)
    spam_tasks[cid] = [asyncio.create_task(_spam_task(context.bot, cid, [text], spam_delay))]
    await update.message.reply_text("💥 <b>Spam Started!</b>", parse_mode="HTML")

@only_sudo
async def stop_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    _stop_loop(spam_tasks, cid)
    _stop_loop(group_tasks, cid)
    await update.message.reply_text("🛑 <b>All Actions Stopped.</b>", parse_mode="HTML")

# ══════════════════ ADMIN ══════════════════
@only_sudo
async def ban_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message: return await update.message.reply_text("⚠️ Reply to a user to ban.")
    try:
        await context.bot.ban_chat_member(update.effective_chat.id, update.message.reply_to_message.from_user.id)
        await update.message.reply_text("🔨 User Banned!")
    except: await update.message.reply_text("❌ Failed to ban (Check bot admin rights).")

@only_sudo
async def mute_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message: return await update.message.reply_text("⚠️ Reply to a user to mute.")
    try:
        await context.bot.restrict_chat_member(
            update.effective_chat.id, 
            update.message.reply_to_message.from_user.id, 
            permissions={"can_send_messages": False}
        )
        await update.message.reply_text("🔇 User Muted!")
    except: await update.message.reply_text("❌ Failed to mute.")

# ══════════════════ DOT COMMAND HANDLER ══════════════════
async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_chat: return
    text = update.message.text or ""

    # Handle Dot (.) Commands
    if text.startswith("."):
        cmd_parts = text[1:].split()
        if not cmd_parts: return
        cmd = cmd_parts[0].lower()
        
        # Check Sudo
        if update.effective_user.id not in SUDO_USERS: return

        if cmd in ["raid", "rraid", "sraid"]: await raid_cmd(update, context)
        elif cmd in ["spam", "gspam"]: await spam_cmd(update, context)
        elif cmd == "ow": await ow_cmd(update, context)
        elif cmd in ["stop", "stopow", "stopfuck", "stopsraid"]: await stop_cmd(update, context)
        elif cmd == "ping": await ping_cmd(update, context)
        elif cmd == "alive": await alive_cmd(update, context)
        elif cmd == "id": await id_cmd(update, context)
        elif cmd == "calc": await calc_cmd(update, context)
        elif cmd == "ban": await ban_cmd(update, context)
        elif cmd == "mute": await mute_cmd(update, context)
        elif cmd == "help": await start_cmd(update, context)
        elif cmd in ["play", "vplay", "skip"]: 
            await update.message.reply_text("🎵 Music commands require PyTgCalls VC setup. Currently disabled for stability.")

# ══════════════════ MAIN RUNNER ══════════════════
def main():
    logger.info("🚀 Starting Arpan Personal Bot...")
    app = Application.builder().token(BOT_TOKEN).build()

    # Slash Commands
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("help", start_cmd))
    app.add_handler(CommandHandler("ping", ping_cmd))
    app.add_handler(CommandHandler("alive", alive_cmd))
    app.add_handler(CommandHandler("raid", raid_cmd))
    app.add_handler(CommandHandler("spam", spam_cmd))
    app.add_handler(CommandHandler("stop", stop_cmd))
    
    # Catch-all for Dot commands
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))

    # Set Bot Name and Notify Owner
    async def startup():
        try:
            await app.bot.set_my_name(name=BOT_DISPLAY_NAME)
            await app.bot.send_message(chat_id=OWNER_IDS[0], text="✅ <b>ARPAN PERSONAL BOT is Online!</b>\n\nSend /help or .help to see menu.", parse_mode="HTML")
        except: pass
    
    asyncio.get_event_loop().create_task(startup())
    
    logger.info("✅ Bot is polling...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
