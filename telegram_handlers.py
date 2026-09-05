"""Telegram command handlers, inline keyboards, and message processing for NSAF Assistant."""

import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ChatAction, ParseMode
from telegram.ext import ContextTypes

from config import MAX_MESSAGE_LENGTH
from gemini import conversation_manager, gemini_service
from knowledge_base import kb
from utils import split_message

logger = logging.getLogger("nsaf_bot.handlers")

# Start Greeting Message
START_TEXT = """🇰🇭 **សូមស្វាគមន៍មកកាន់ប្រព័ន្ធឆ្លើយសំណួរស្វ័យប្រវត្តិ មូលនិធិជាតិជំនួយសង្គម (ម.ជ.ជ. / NSAF)**
Welcome to the official information assistant for Cambodia's National Social Assistance Fund (https://nsaf.gov.kh)!

ខ្ញុំគឺជាជំនួយការ AI ផ្លូវការសម្រាប់ផ្តល់ព័ត៌មាន និងឆ្លើយបំភ្លឺជូនបងប្អូនប្រជាពលរដ្ឋអំពីកម្មវិធីជំនួយសង្គម ដូចជា៖
• **កម្មវិធីជាតិជំនួយសង្គមក្នុងកញ្ចប់គ្រួសារ** (ស្ត្រីមានផ្ទៃពោះ, កុមារ, មនុស្សចាស់, ជនមានពិការភាព, អាហារូបករណ៍)
• **ការចុះឈ្មោះ និងប្រើប្រាស់ប័ណ្ណសមធម៌** (ក្រ១, ក្រ២)
• **ការបើកប្រាក់ឧបត្ថម្ភតាមភ្នាក់ងារ វីង (Wing)**
• **ការបណ្តុះបណ្តាលជំនាញវិជ្ជាជីវៈ និងបច្ចេកទេស (TVET)**

---
📋 **ពាក្យបញ្ជាផ្លូវការ / Official Commands:**
• /menu - បង្ហាញមឺនុយចម្បងអន្តរកម្ម (Interactive Main Menu)
• /programs - បង្ហាញបញ្ជីកម្មវិធីជំនួយសង្គម (Show All Programs)
• /faq - សំណួរដែលសួរញឹកញាប់ (Frequently Asked Questions)
• /contact - ព័ត៌មានទំនាក់ទំនង និងលេខទូរស័ព្ទ (Contact & Hotlines)
• /about - អំពីប្រវត្តិ និងរចនាសម្ព័ន្ធ ម.ជ.ជ. (About NSAF)
• /news - សេចក្តីជូនដំណឹង និងព័ត៌មានថ្មីៗ (News & Announcements)
• /documents - ឯកសារ និងលិខិតបទដ្ឋានគតិយុត្ត (Official Documents)
• /reset - ចាប់ផ្តើមការសន្ទនាឡើងវិញជាថ្មី (Reset Conversation)
• /help - ការណែនាំអំពីការប្រើប្រាស់ (User Guide)

👉 *លោកអ្នកអាចជ្រើសរើសពាក្យបញ្ជា ឬវាយសំណួរជាភាសាខ្មែរ/អង់គ្លេសនៅទីនេះបានភ្លាមៗ!*
"""

# Help Message
HELP_TEXT = """ℹ️ **សេចក្តីណែនាំអំពីការប្រើប្រាស់ជំនួយការ NSAF Bot / User Guide**

🔹 **របៀបសួរសំណួរ (How to Ask):**
លោកអ្នកអាចវាយសួរជាភាសាខ្មែរតាមទម្លាប់ធម្មជាតិបាន ដូចជា៖
• «ខ្ញុំមានផ្ទៃពោះ តើខ្ញុំបានលុយប៉ុន្មាន?»
• «តើកូនអាយុ ១ ឆ្នាំ បានទទួលជំនួយអត់?»
• «តើត្រូវយកឯកសារអ្វីខ្លះទៅបើកប្រាក់នៅ Wing?»
• «មនុស្សចាស់អាយុ ៦០ ឆ្នាំ បានប្រាក់ឧបត្ថម្ភប៉ុន្មាន?»
• «តើត្រូវធ្វើដូចម្តេចទើបបានប័ណ្ណសមធម៌?»

🔹 **ពាក្យបញ្ជាផ្លូវការ (Commands):**
• `/menu` : មឺនុយចម្បងអន្តរកម្ម (Main Menu)
• `/programs` : មើលកម្មវិធីជំនួយសង្គមទាំងអស់តាមរយៈប៊ូតុងចុច
• `/faq` : មើលសំណួរ-ចម្លើយដែលសួរញឹកញាប់
• `/contact` : លេខទូរស័ព្ទទាន់ហេតុការណ៍ (Hotline), អ៊ីម៉ែល, និងទីស្នាក់ការ
• `/about` : សាវតា, ចក្ខុវិស័យ, និងថ្នាក់ដឹកនាំ ម.ជ.ជ.
• `/news` : កាលវិភាគបើកផ្តល់ប្រាក់ និងសេចក្តីជូនដំណឹង
• `/documents` : អនុក្រឹត្យលេខ ៦៨, អនុក្រឹត្យលេខ ២១០ និងលិខិតបទដ្ឋាន
• `/reset` : សម្អាតប្រវត្តិសន្ទនា ដើម្បីសួរប្រធានបទថ្មី
"""

# About NSAF Text
ABOUT_TEXT = """🏛️ **អំពីមូលនិធិជាតិជំនួយសង្គម (ម.ជ.ជ. / NSAF)**

• **ឈ្មោះពេញ៖** មូលនិធិជាតិជំនួយសង្គម (ម.ជ.ជ.) / National Social Assistance Fund (NSAF)
• **កាលបរិច្ឆេទបង្កើត៖** ចាប់ផ្តើមដំណើរការជាផ្លូវការពីថ្ងៃទី១ ខែមករា ឆ្នាំ២០២៣
• **ឋានៈគតិយុត្ត៖** គ្រឹះស្ថានសាធារណៈរដ្ឋបាល បង្កើតឡើងដោយអនុក្រឹត្យលេខ ៦៨ អនក្រ.បក និងអនុក្រឹត្យលេខ ២១០ អនក្រ.បក
• **ស្ថាប័នអាណាព្យាបាល៖**
  - អាណាព្យាបាលបច្ចេកទេស៖ ក្រសួងសង្គមកិច្ច អតីតយុទ្ធជន និងយុវនីតិសម្បទា (MoSVY) (រដ្ឋមន្ត្រី៖ ឯកឧត្តម ជា សុមេធី)
  - អាណាព្យាបាលហិរញ្ញវត្ថុ៖ ក្រសួងសេដ្ឋកិច្ច និងហិរញ្ញវត្ថុ (MEF)
• **សាវតា៖** សមាហរណកម្មស្ថាប័ន ៣ បញ្ចូលគ្នា គឺ បេឡាជាតិរបបសន្តិសុខសង្គមសម្រាប់មន្រ្តីរាជការស៊ីវិល (ប.ជ.ស.), បេឡាជាតិអតីតយុទ្ធជន (ប.ជ.អ.) និងនាយកដ្ឋានសុខុមាលភាពសង្គម។

📌 **ប្រភពផ្លូវការ:**
https://nsaf.gov.kh/about-nsaf/
"""

# Contact Text
CONTACT_TEXT = """📞 **ព័ត៌មានទំនាក់ទំនងផ្លូវការ មូលនិធិជាតិជំនួយសង្គម (NSAF)**

• **ខ្សែទូរស័ព្ទទាន់ហេតុការណ៍ (Hotlines)៖**
  ☎️ **០៩២ ២១៩ ៨៨៨** (092 219 888)
  ☎️ **០១៥ ២១៩ ៨៨៨** (015 219 888)
  ☎️ **១៤១៩** (1419)
• **អាសយដ្ឋានអ៊ីម៉ែល៖** info@nsaf.gov.kh
• **គេហទំព័រផ្លូវការ៖** [https://nsaf.gov.kh](https://nsaf.gov.kh)
• **បណ្តាញសង្គម៖**
  - Facebook: [NSAF - មូលនិធិជាតិជំនួយសង្គម](https://www.facebook.com/nsafcambodia)
  - Telegram: [https://t.me/nsafcambodia](https://t.me/nsafcambodia)
• **ទីស្នាក់ការកណ្តាល៖** ក្រសួងសង្គមកិច្ច អតីតយុទ្ធជន និងយុវនីតិសម្បទា អគារលេខ៧៨៨ មហាវិថីព្រះមុន្នីវង្ស សង្កាត់បឹងត្របែក ខណ្ឌចំការមន រាជធានីភ្នំពេញ។
• **ទីតាំងផ្តល់សេវាផ្ទាល់៖** សាលាឃុំ/សង្កាត់ នៃលំនៅឋានរបស់លោកអ្នក។
"""


MAIN_MENU_TEXT = """📋 **មឺនុយចម្បង - មូលនិធិជាតិជំនួយសង្គម (ម.ជ.ជ. / NSAF)**
*Main Interactive Menu*

សូមជ្រើសរើសជម្រើសខាងក្រោម ដើម្បីស្វែងយល់ព័ត៌មានលម្អិត ឬចុចប៊ូតុង **Menu** នៅខាងឆ្វេងប្រអប់សារ៖
*(Please select an option below or use the blue **Menu** button)*"""


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Construct inline keyboard for /menu (Main Menu)."""
    keyboard = [
        [
            InlineKeyboardButton("👨‍👩‍👧‍👦 កម្មវិធីជំនួយសង្គម", callback_data="menu_programs"),
            InlineKeyboardButton("❓ សំណួរញឹកញាប់ (FAQ)", callback_data="menu_faq"),
        ],
        [
            InlineKeyboardButton("📞 ទំនាក់ទំនង & Hotline", callback_data="menu_contact"),
            InlineKeyboardButton("📢 ព័ត៌មានថ្មីៗ", callback_data="menu_news"),
        ],
        [
            InlineKeyboardButton("📚 ឯកសារបទដ្ឋានគតិយុត្ត", callback_data="menu_docs"),
            InlineKeyboardButton("🏛️ អំពី ម.ជ.ជ. (NSAF)", callback_data="menu_about"),
        ],
        [
            InlineKeyboardButton("ℹ️ របៀបប្រើប្រាស់ (Help)", callback_data="menu_help"),
            InlineKeyboardButton("🔄 សម្អាតការសន្ទនា (Reset)", callback_data="menu_reset"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_programs_keyboard() -> InlineKeyboardMarkup:
    """Construct inline keyboard for /programs."""
    keyboard = [
        [
            InlineKeyboardButton("👨‍👩‍👧‍👦 កញ្ចប់គ្រួសារ", callback_data="prog_family"),
            InlineKeyboardButton("🤰 ស្ត្រីមានផ្ទៃពោះ", callback_data="prog_pregnant"),
        ],
        [
            InlineKeyboardButton("👶 កុមារក្រោម ២ឆ្នាំ", callback_data="prog_children"),
            InlineKeyboardButton("🎓 អាហារូបករណ៍សិស្ស", callback_data="prog_scholarship"),
        ],
        [
            InlineKeyboardButton("♿ ជនមានពិការភាព", callback_data="prog_disability"),
            InlineKeyboardButton("👴 ជនចាស់ជរា (៦០+)", callback_data="prog_elderly"),
        ],
        [
            InlineKeyboardButton("💳 ប័ណ្ណសមធម៌ (IDPoor)", callback_data="prog_equity"),
            InlineKeyboardButton("🛠️ ជំនាញវិជ្ជាជីវៈ (TVET)", callback_data="prog_tvet"),
        ],
        [
            InlineKeyboardButton("📞 ទំនាក់ទំនង NSAF", callback_data="prog_contact"),
            InlineKeyboardButton("🔙 មឺនុយចម្បង", callback_data="main_menu"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_faq_keyboard() -> InlineKeyboardMarkup:
    """Construct inline keyboard for /faq."""
    keyboard = [
        [InlineKeyboardButton("💵 របៀបបើកប្រាក់នៅ Wing?", callback_data="faq_wing")],
        [InlineKeyboardButton("📩 បាត់កូដសម្ងាត់ ឬមិនបានសារ SMS?", callback_data="faq_sms")],
        [InlineKeyboardButton("⏳ តើមានរយៈពេលប៉ុន្មានថ្ងៃក្នុងការបើកប្រាក់?", callback_data="faq_deadline")],
        [InlineKeyboardButton("📝 របៀបស្នើសុំធ្វើប័ណ្ណសមធម៌?", callback_data="prog_equity")],
        [InlineKeyboardButton("🔙 ត្រឡប់ទៅមឺនុយចម្បង (Main Menu)", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


# Command Handlers
async def menu_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /menu command."""
    if update.message:
        await update.message.reply_text(
            MAIN_MENU_TEXT,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=get_main_menu_keyboard(),
        )


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /start command."""
    if update.message:
        await update.message.reply_text(
            START_TEXT,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True,
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /help command."""
    if update.message:
        await update.message.reply_text(
            HELP_TEXT,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True,
        )


async def programs_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /programs command."""
    if update.message:
        await update.message.reply_text(
            "🇰🇭 **កម្មវិធីជាតិជំនួយសង្គម ម.ជ.ជ. (NSAF Programs)**\n\n"
            "សូមជ្រើសរើសកម្មវិធីដែលលោកអ្នកចង់ស្វែងយល់បន្ថែម៖",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=get_programs_keyboard(),
        )


async def faq_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /faq command."""
    if update.message:
        await update.message.reply_text(
            "❓ **សំណួរដែលសួរញឹកញាប់ (NSAF FAQs)**\n\n"
            "សូមចុចលើប្រធានបទសំណួរខាងក្រោម ដើម្បីពិនិត្យចម្លើយផ្លូវការ៖",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=get_faq_keyboard(),
        )


async def contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /contact command."""
    if update.message:
        await update.message.reply_text(
            CONTACT_TEXT,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True,
        )


async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /about command."""
    if update.message:
        await update.message.reply_text(
            ABOUT_TEXT,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True,
        )


async def news_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /news command."""
    if not update.message:
        return
    news_items = kb.get_by_category("announcements")
    if news_items:
        item = news_items[0]
        text = (
            f"📢 **{item.get('title')}**\n\n"
            f"{item.get('answer')}\n\n"
            f"📌 **ប្រភពផ្លូវការ:**\n[{item.get('source_title')}]({item.get('source_url')})"
        )
    else:
        text = "📢 **សេចក្តីជូនដំណឹង ម.ជ.ជ.៖** ការបើកផ្តល់ប្រាក់ឧបត្ថម្ភកញ្ចប់គ្រួសារត្រូវបានដំណើរការចាប់ពីថ្ងៃទី២៥ នៃខែនីមួយៗតទៅ។"

    await update.message.reply_text(
        text,
        parse_mode=ParseMode.MARKDOWN,
        disable_web_page_preview=True,
    )


async def documents_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /documents command."""
    if not update.message:
        return
    doc_items = kb.get_by_category("documents")
    parts = ["📚 **ឯកសារ និងលិខិតបទដ្ឋានគតិយុត្ត ម.ជ.ជ. (Official Documents)**\n"]
    for d in doc_items:
        parts.append(f"• **{d.get('title')}**\n  {d.get('answer')}\n  🔗 [តំណភ្ជាប់ឯកសារផ្លូវការ]({d.get('source_url')})\n")
    parts.append("📌 គេហទំព័រច្បាប់ពេញលេញ៖ https://nsaf.gov.kh/")

    await update.message.reply_text(
        "\n".join(parts),
        parse_mode=ParseMode.MARKDOWN,
        disable_web_page_preview=True,
    )


async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handler for /reset command."""
    if not update.message:
        return
    user_id = update.effective_user.id
    conversation_manager.reset(user_id)
    await update.message.reply_text(
        "🔄 **បានសម្អាតប្រវត្តិសន្ទនារបស់អ្នករួចរាល់ហើយ!**\n"
        "*(Your conversation memory has been cleared. You can start a fresh topic!)*",
        parse_mode=ParseMode.MARKDOWN,
    )


# Callback Query Handler for Inline Keyboard Buttons
async def button_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle button clicks from /programs and /faq inline keyboards."""
    query = update.callback_query
    if not query:
        return

    await query.answer()
    data = query.data

    category_map = {
        "prog_family": ("family_package", "👨‍👩‍👧‍👦 កម្មវិធីកញ្ចប់គ្រួសារ"),
        "prog_pregnant": ("pregnancy_children", "🤰 ការឧបត្ថម្ភស្ត្រីមានផ្ទៃពោះ"),
        "prog_children": ("pregnancy_children", "👶 ការឧបត្ថម្ភកុមារក្រោម ២ឆ្នាំ"),
        "prog_scholarship": ("scholarship", "🎓 អាហារូបករណ៍សិស្សក្រីក្រ"),
        "prog_disability": ("disability", "♿ ជំនួយជនមានពិការភាព"),
        "prog_elderly": ("elderly", "👴 ជំនួយជនចាស់ជរា (៦០+)"),
        "prog_equity": ("equity_card", "💳 ព័ត៌មានប័ណ្ណសមធម៌ (IDPoor)"),
        "prog_tvet": ("vocational_training", "🛠️ បណ្តុះបណ្តាលវិជ្ជាជីវៈ (TVET)"),
        "prog_contact": ("contact", "📞 ទំនាក់ទំនង NSAF"),
        "faq_wing": ("faq", "💵 របៀបបើកប្រាក់នៅ Wing"),
        "faq_sms": ("faq", "📩 ករណីបាត់កូដ SMS"),
        "faq_deadline": ("faq", "⏳ សុពលភាពនៃការបើកប្រាក់"),
    }

    if data == "main_menu":
        await query.message.reply_text(
            MAIN_MENU_TEXT,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=get_main_menu_keyboard(),
        )
        return

    if data == "menu_programs":
        await query.message.reply_text(
            "🇰🇭 **កម្មវិធីជាតិជំនួយសង្គម ម.ជ.ជ. (NSAF Programs)**\n\n"
            "សូមជ្រើសរើសកម្មវិធីដែលលោកអ្នកចង់ស្វែងយល់បន្ថែម៖",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=get_programs_keyboard(),
        )
        return

    if data == "menu_faq":
        await query.message.reply_text(
            "❓ **សំណួរដែលសួរញឹកញាប់ (NSAF FAQs)**\n\n"
            "សូមចុចលើប្រធានបទសំណួរខាងក្រោម ដើម្បីពិនិត្យចម្លើយផ្លូវការ៖",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=get_faq_keyboard(),
        )
        return

    if data == "menu_contact":
        await query.message.reply_text(
            CONTACT_TEXT,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True,
        )
        return

    if data == "menu_news":
        news_items = kb.get_by_category("announcements")
        if news_items:
            item = news_items[0]
            text = (
                f"📢 **{item.get('title')}**\n\n"
                f"{item.get('answer')}\n\n"
                f"📌 **ប្រភពផ្លូវការ:**\n[{item.get('source_title')}]({item.get('source_url')})"
            )
        else:
            text = "📢 **សេចក្តីជូនដំណឹង ម.ជ.ជ.៖** ការបើកផ្តល់ប្រាក់ឧបត្ថម្ភកញ្ចប់គ្រួសារត្រូវបានដំណើរការចាប់ពីថ្ងៃទី២៥ នៃខែនីមួយៗតទៅ។"
        await query.message.reply_text(
            text,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True,
        )
        return

    if data == "menu_docs":
        doc_items = kb.get_by_category("documents")
        parts = ["📚 **ឯកសារ និងលិខិតបទដ្ឋានគតិយុត្ត ម.ជ.ជ. (Official Documents)**\n"]
        for d in doc_items:
            parts.append(f"• **{d.get('title')}**\n  {d.get('answer')}\n  🔗 [តំណភ្ជាប់ឯកសារផ្លូវការ]({d.get('source_url')})\n")
        parts.append("📌 គេហទំព័រច្បាប់ពេញលេញ៖ https://nsaf.gov.kh/")
        await query.message.reply_text(
            "\n".join(parts),
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True,
        )
        return

    if data == "menu_about":
        await query.message.reply_text(
            ABOUT_TEXT,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True,
        )
        return

    if data == "menu_help":
        await query.message.reply_text(
            HELP_TEXT,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True,
        )
        return

    if data == "menu_reset":
        user_id = update.effective_user.id
        conversation_manager.reset(user_id)
        await query.message.reply_text(
            "🔄 **បានសម្អាតប្រវត្តិសន្ទនារបស់អ្នករួចរាល់ហើយ!**\n"
            "*(Your conversation memory has been cleared. You can start a fresh topic!)*",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    if data in category_map:
        cat_key, title = category_map[data]
        items = kb.get_by_category(cat_key)
        if items:
            item = items[0]
            reply_text = (
                f"📋 **{title}**\n\n"
                f"**សំណួរ៖** {item.get('question')}\n\n"
                f"**ចម្លើយផ្លូវការ៖**\n{item.get('answer')}\n\n"
                f"📌 **ប្រភពផ្លូវការ:**\n[{item.get('source_title')}]({item.get('source_url')})"
            )
        else:
            reply_text = f"ព័ត៌មានអំពី {title}៖ សូមចូលមើលនៅ https://nsaf.gov.kh"

        await query.message.reply_text(
            reply_text,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True,
        )


# Message Handler for Text Questions
async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Process natural language questions from citizens using RAG."""
    if not update.message or not update.message.text:
        return

    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    user_query = update.message.text.strip()

    # Send typing status
    try:
        await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)
    except Exception as exc:
        logger.debug(f"Could not send typing status: {exc}")

    # Generate answer via Gemini RAG
    answer = await gemini_service.generate_answer(user_id=user_id, user_query=user_query)

    # Split long messages if > 4,000 characters
    chunks = split_message(answer, max_length=MAX_MESSAGE_LENGTH)
    for chunk in chunks:
        try:
            await update.message.reply_text(
                chunk,
                parse_mode=ParseMode.MARKDOWN,
                disable_web_page_preview=True,
            )
        except Exception as md_err:
            logger.warning(f"Markdown render failed, falling back to plain text: {md_err}")
            await update.message.reply_text(
                chunk,
                parse_mode=None,
                disable_web_page_preview=True,
            )


# Global Error Handler
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log uncaught errors and notify user politely."""
    logger.error(f"Uncaught exception handling update: {context.error}", exc_info=context.error)
    if isinstance(update, Update) and update.effective_message:
        try:
            await update.effective_message.reply_text(
                "⚠️ **សូមអភ័យទោស មានបញ្ហាបច្ចេកទេសមួយបានកើតឡើង។**\n"
                "សូមសាកល្បងសួរម្តងទៀត ឬប្រើ `/reset` ដើម្បីចាប់ផ្តើមជាថ្មី។\n"
                "*(An unexpected error occurred. Please try again or use /reset)*",
                parse_mode=ParseMode.MARKDOWN,
            )
        except Exception:
            pass
