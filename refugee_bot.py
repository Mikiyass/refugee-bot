"""
Refugee Information Telegram Bot
Based on Ethiopia Refugees Proclamation No. 1110/2019
Free to use - No paid APIs required
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# ─── Logging setup ───────────────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ─── Replace with your token from BotFather ──────────────────────────────────
BOT_TOKEN = "8647078740:AAF175TY0Xq1bDQagbk9SGWWxaMO0ty2uIw"

# ─── FAQ Data (English / Amharic / Arabic) ───────────────────────────────────
FAQS = [
    {
        "cat": "Eligibility",
        "en": {
            "q": "Who is considered a refugee?",
            "a": "A person fleeing their country due to well-founded fear of persecution based on race, religion, nationality, social group, or political opinion. Also those fleeing external aggression or events seriously disturbing public order.",
        },
        "am": {
            "q": "ስደተኛ ተብሎ የሚቆጠረው ማን ነው?",
            "a": "ዘር፣ ሃይማኖት፣ ዜግነት ወይም የፖለቲካ አስተሳሰብ ምክንያት ስደት ፈርቶ ሀገሩን የሚለቅ ሰው ነው።",
        },
        "ar": {
            "q": "من يُعتبر لاجئاً؟",
            "a": "الشخص الفارّ من بلده خشية الاضطهاد بسبب العرق أو الدين أو الجنسية أو الانتماء لفئة اجتماعية أو الرأي السياسي.",
        },
    },
    {
        "cat": "Application",
        "en": {
            "q": "How do I apply for refugee status in Ethiopia?",
            "a": "Apply within 30 days of arriving. Go to the nearest ARRA office, branch office, or police station. Fill in the forms and the police will forward your application to ARRA.",
        },
        "am": {
            "q": "ኢትዮጵያ ውስጥ ስደተኛ ሆኜ እንዴት ማመልከት ይቻለኛል?",
            "a": "ኢትዮጵያ ከደረሱ ከ30 ቀናት ውስጥ ቅርብ ቢሮ ወይም ፖሊስ ጣቢያ ሄደው ቅጹን ሞልቱ።",
        },
        "ar": {
            "q": "كيف أتقدم بطلب لوضع اللاجئ في إثيوبيا؟",
            "a": "تقدم بطلبك خلال 30 يوماً من وصولك. توجه إلى أقرب مكتب لـ ARRA أو مركز شرطة وأكمل الاستمارات.",
        },
    },
    {
        "cat": "Rights",
        "en": {
            "q": "Can I be forcibly returned to my country?",
            "a": "No. Ethiopia cannot expel or return you to any country where you face persecution or threats to life (non-refoulement principle). This applies unless you are a serious danger to national security.",
        },
        "am": {
            "q": "ወደ ሀገሬ ፈቃዴ ሳይጠየቅ ሊልኩኝ ይችላሉ?",
            "a": "አይችሉም። ኢትዮጵያ ስደት ወዳለበት ሀገር አስገድዳ ልትመልስዎ አትችልም (ወደ ሀገር አለማስመለስ መርህ)።",
        },
        "ar": {
            "q": "هل يمكن إعادتي قسراً إلى بلدي؟",
            "a": "لا. لا تستطيع إثيوبيا طردك أو إعادتك إلى بلد قد تتعرض فيه للاضطهاد (مبدأ عدم الإعادة القسرية).",
        },
    },
    {
        "cat": "Rights",
        "en": {
            "q": "Do I have the right to work?",
            "a": "Yes. Recognized refugees and asylum-seekers can work in wage employment, agriculture, industry, small business, and commerce under the same conditions as foreign nationals.",
        },
        "am": {
            "q": "የመስራት መብት አለኝ?",
            "a": "አዎ። ዕውቅና ያለ ስደተኛ ወይም ጥገኝነት ጠያቂ ሁሉ ለደሞዝ፣ ለግብርና፣ ለኢንዱስትሪ እና ለንግድ ሊሰራ ይፈቀዳቸዋሉ።",
        },
        "ar": {
            "q": "هل لديّ حق العمل؟",
            "a": "نعم. للاجئين المعترف بهم وطالبي اللجوء الحق في العمل بأجر وفي الزراعة والصناعة والتجارة.",
        },
    },
    {
        "cat": "Rights",
        "en": {
            "q": "Can I access education?",
            "a": "Yes. You get the same access as Ethiopians to primary education. You may also access secondary, higher, and vocational education based on available resources.",
        },
        "am": {
            "q": "ትምህርት ማግኘት ይቻለኛል?",
            "a": "አዎ። ቅድመ መሠረታዊ እና መሠረታዊ ትምህርት ላይ እንደ ኢትዮጵያ ዜጎች ዕድሉ አለ።",
        },
        "ar": {
            "q": "هل يمكنني الوصول إلى التعليم؟",
            "a": "نعم. تحصل على نفس الوصول للمواطنين الإثيوبيين في التعليم الابتدائي. كما يمكنك الوصول للتعليم الثانوي والعالي.",
        },
    },
    {
        "cat": "Rights",
        "en": {
            "q": "Can I access health services?",
            "a": "Yes. Every recognized refugee and asylum-seeker has access to available health services in Ethiopia.",
        },
        "am": {
            "q": "የጤና አገልግሎት ማግኘት ይቻለኛል?",
            "a": "አዎ። ዕውቅና ያለ ስደተኛ ወይም ጥገኝነት ጠያቂ ሁሉ ያሉ የጤና አገልግሎቶችን ሊያገኝ ይፈቀዳቸዋሉ።",
        },
        "ar": {
            "q": "هل يمكنني الوصول إلى الخدمات الصحية؟",
            "a": "نعم. لكل لاجئ معترف به وطالب لجوء الوصول إلى الخدمات الصحية المتاحة في إثيوبيا.",
        },
    },
    {
        "cat": "Documents",
        "en": {
            "q": "What ID documents will I receive?",
            "a": "The Agency (ARRA) will issue you an identity card. Recognized refugees can also apply for a travel document for travel outside Ethiopia.",
        },
        "am": {
            "q": "ምን ዓይነት መታወቂያ ሰነዶች አገኛለሁ?",
            "a": "ኤጀንሲው (ARRA) መታወቂያ ካርድ ይሰጥዎታል። ዕውቅና ያለ ስደተኛ ለውጭ ጉዞ ሰነድም ሊጠይቅ ይፈቀዳቸዋሉ።",
        },
        "ar": {
            "q": "ما وثائق الهوية التي سأتلقاها؟",
            "a": "ستصدر لك الوكالة (ARRA) بطاقة هوية. يمكن للاجئين المعترف بهم أيضاً التقدم للحصول على وثيقة سفر.",
        },
    },
    {
        "cat": "Application",
        "en": {
            "q": "How long does ARRA take to decide on my application?",
            "a": "The Agency must decide within 6 months of registering your application.",
        },
        "am": {
            "q": "ኤጀንሲው ማመልከቻዬን ለምን ያህል ጊዜ ይወስዳሉ?",
            "a": "ኤጀንሲው ማመልከቻዎን ከ6 ወራት ውስጥ ውሳኔ ሊሰጥ ይፈለጋሉ።",
        },
        "ar": {
            "q": "كم من الوقت تستغرق ARRA لاتخاذ قرار بشأن طلبي؟",
            "a": "يجب على الوكالة إصدار قرارها خلال 6 أشهر من تسجيل طلبك.",
        },
    },
    {
        "cat": "Application",
        "en": {
            "q": "What happens if my application is rejected?",
            "a": "You have 60 days from receiving written notification to appeal to the Appeal Hearing Council in writing.",
        },
        "am": {
            "q": "ማመልከቻዬ ቢቀርብ ምን ይሆናሉ?",
            "a": "ጽሁፍ ውሳኔ ከደረሰዎ ከ60 ቀናት ውስጥ ለይግባኝ ሰሚ ምክር ቤት ይግባኝ ማለት ይችላሉ።",
        },
        "ar": {
            "q": "ماذا يحدث إذا رُفض طلبي؟",
            "a": "لديك 60 يوماً من استلام الإخطار الكتابي للاستئناف كتابياً أمام مجلس سماع الاستئناف.",
        },
    },
    {
        "cat": "Rights",
        "en": {
            "q": "Can I open a bank account?",
            "a": "Yes. You can open a personal bank account, deposit, transfer, or withdraw money using your Agency-issued identification document.",
        },
        "am": {
            "q": "ባንክ አካውንት መክፈት ይቻለኛል?",
            "a": "አዎ። ኤጀንሲው ባቀረበው መታወቂያ ተጠቅሞ ባንክ አካውንት ሊከፍት ይፈቀዳቸዋሉ።",
        },
        "ar": {
            "q": "هل يمكنني فتح حساب مصرفي؟",
            "a": "نعم. يمكنك فتح حساب مصرفي شخصي وإيداع وتحويل وسحب الأموال باستخدام وثيقة الهوية الصادرة عن الوكالة.",
        },
    },
]

# ─── UI Text per language ─────────────────────────────────────────────────────
UI = {
    "en": {
        "welcome": (
            "🌍 *Welcome to the Ethiopia Refugee Info Bot*\n\n"
            "This bot provides information based on Ethiopia's Refugees Proclamation No. 1110/2019.\n\n"
            "Please select your language:"
        ),
        "choose_category": "📋 *Choose a category:*",
        "choose_question": "❓ *Choose a question:*",
        "back_to_categories": "⬅️ Back to Categories",
        "back_to_questions": "⬅️ Back to Questions",
        "main_menu": "🏠 Main Menu",
        "all_questions": "📄 All Questions",
        "help_text": (
            "ℹ️ *How to use this bot:*\n\n"
            "1. Select your language\n"
            "2. Browse categories or all questions\n"
            "3. Tap any question to read the answer\n\n"
            "Type /start to begin again."
        ),
        "cats": {
            "Eligibility": "✅ Eligibility",
            "Application": "📝 Application Process",
            "Rights": "⚖️ Rights & Benefits",
            "Documents": "📄 Documents",
            "Cessation": "🔄 When Status Ends",
            "Integration": "🏘️ Integration",
            "Children": "👶 Children",
            "Women": "👩 Women",
            "Appeal": "🔔 Appeals",
            "UNHCR": "🌐 UNHCR",
            "Confidentiality": "🔒 Confidentiality",
            "GroupRefugees": "👥 Group Refugees",
            "Obligations": "📌 Obligations",
        },
    },
    "am": {
        "welcome": (
            "🌍 *ወደ ኢትዮጵያ ስደተኛ መረጃ ቦቲ እንኳን ደህና መጡ*\n\n"
            "ይህ ቦት ስደተኞች አዋጅ ቁጥር 1110/2019 ላይ ተደርጎ ነው።\n\n"
            "ቋንቋ ይምረጡ:"
        ),
        "choose_category": "📋 *ምድብ ምረጡ:*",
        "choose_question": "❓ *ጥያቄ ምረጡ:*",
        "back_to_categories": "⬅️ ወደ ምድቦች ተመለስ",
        "back_to_questions": "⬅️ ወደ ጥያቄዎች ተመለስ",
        "main_menu": "🏠 ዋናው ምናሌ",
        "all_questions": "📄 ሁሉ ጥያቄዎች",
        "help_text": (
            "ℹ️ *ቦቱን እንዴት ይጠቀሙ:*\n\n"
            "1. ቋንቋ ምረጡ\n"
            "2. ምድቦቹን ወይም ሁሉ ጥያቄዎቹን ያስሱ\n"
            "3. ጥያቄ ጠቅ አድርጉ\n\n"
            "እንደገና ለመጀምር /start ይፃፉ።"
        ),
        "cats": {
            "Eligibility": "✅ ምን አሟሉ",
            "Application": "📝 ማመልከቻ ሒደት",
            "Rights": "⚖️ መብቶችና ጥቅሞች",
            "Documents": "📄 ሰነዶች",
            "Cessation": "🔄 ሁኔታ ሲቋረጥ",
            "Integration": "🏘️ ውህደት",
            "Children": "👶 ልጆች",
            "Women": "👩 ሴቶች",
            "Appeal": "🔔 ይግባኝ",
            "UNHCR": "🌐 UNHCR",
            "Confidentiality": "🔒 ሚስጥርነት",
            "GroupRefugees": "👥 ቡድን ስደተኞች",
            "Obligations": "📌 ግዴታዎች",
        },
    },
    "ar": {
        "welcome": (
            "🌍 *مرحباً بك في بوت معلومات اللاجئين في إثيوبيا*\n\n"
            "يوفر هذا البوت معلومات بناءً على مرسوم اللاجئين الإثيوبي رقم 1110/2019.\n\n"
            "الرجاء اختيار لغتك:"
        ),
        "choose_category": "📋 *اختر فئة:*",
        "choose_question": "❓ *اختر سؤالاً:*",
        "back_to_categories": "⬅️ العودة إلى الفئات",
        "back_to_questions": "⬅️ العودة إلى الأسئلة",
        "main_menu": "🏠 القائمة الرئيسية",
        "all_questions": "📄 جميع الأسئلة",
        "help_text": (
            "ℹ️ *كيفية استخدام هذا البوت:*\n\n"
            "1. اختر لغتك\n"
            "2. تصفح الفئات أو جميع الأسئلة\n"
            "3. اضغط على أي سؤال لقراءة الإجابة\n\n"
            "اكتب /start للبدء من جديد."
        ),
        "cats": {
            "Eligibility": "✅ الأهلية",
            "Application": "📝 عملية الطلب",
            "Rights": "⚖️ الحقوق والمزايا",
            "Documents": "📄 الوثائق",
            "Cessation": "🔄 انتهاء الوضع",
            "Integration": "🏘️ الاندماج",
            "Children": "👶 الأطفال",
            "Women": "👩 النساء",
            "Appeal": "🔔 الاستئنافات",
            "UNHCR": "🌐 المفوضية",
            "Confidentiality": "🔒 السرية",
            "GroupRefugees": "👥 اللاجئون الجماعيون",
            "Obligations": "📌 الالتزامات",
        },
    },
}

# ─── Helper: get unique categories ───────────────────────────────────────────
def get_categories():
    return list(dict.fromkeys(f["cat"] for f in FAQS))

# ─── /start command ───────────────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    keyboard = [
        [
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
            InlineKeyboardButton("🇪🇹 አማርኛ",  callback_data="lang_am"),
            InlineKeyboardButton("🇸🇦 العربية", callback_data="lang_ar"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    msg = (
        "🌍 *Ethiopia Refugee Info Bot*\n\n"
        "Please select your language / ቋንቋ ይምረጡ / اختر لغتك:"
    )
    if update.message:
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=reply_markup)
    else:
        await update.callback_query.edit_message_text(msg, parse_mode="Markdown", reply_markup=reply_markup)

# ─── /help command ────────────────────────────────────────────────────────────
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = context.user_data.get("lang", "en")
    await update.message.reply_text(UI[lang]["help_text"], parse_mode="Markdown")

# ─── Callback query handler ───────────────────────────────────────────────────
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = query.data
    lang = context.user_data.get("lang", "en")

    # Language selection
    if data.startswith("lang_"):
        lang = data[5:]
        context.user_data["lang"] = lang
        await show_main_menu(query, lang)

    # Show categories
    elif data == "show_categories":
        await show_categories(query, lang)

    # Show all questions
    elif data == "show_all":
        await show_questions(query, lang, cat=None)

    # Show questions for a category
    elif data.startswith("cat_"):
        cat = data[4:]
        await show_questions(query, lang, cat=cat)

    # Show a specific question answer
    elif data.startswith("q_"):
        idx = int(data[2:])
        await show_answer(query, lang, idx)

    # Back to main menu
    elif data == "main_menu":
        await show_main_menu(query, lang)

    # Back to categories
    elif data == "back_cats":
        await show_categories(query, lang)

# ─── Show main menu ───────────────────────────────────────────────────────────
async def show_main_menu(query, lang):
    ui = UI[lang]
    keyboard = [
        [InlineKeyboardButton(ui["choose_category"].replace("*", "").replace("📋 ", "📋 "), callback_data="show_categories")],
        [InlineKeyboardButton(ui["all_questions"], callback_data="show_all")],
        [InlineKeyboardButton("🔄 Change Language", callback_data="lang_menu")],
    ]
    # Override the "Change Language" button callback
    keyboard[2] = [InlineKeyboardButton("🔄 Change Language", callback_data="change_lang")]
    await query.edit_message_text(
        ui["welcome"],
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

# ─── Show category buttons ────────────────────────────────────────────────────
async def show_categories(query, lang):
    ui = UI[lang]
    cats = get_categories()
    keyboard = []
    for cat in cats:
        label = ui["cats"].get(cat, cat)
        keyboard.append([InlineKeyboardButton(label, callback_data=f"cat_{cat}")])
    keyboard.append([InlineKeyboardButton(ui["main_menu"], callback_data="main_menu")])
    await query.edit_message_text(
        ui["choose_category"],
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

# ─── Show questions list ───────────────────────────────────────────────────────
async def show_questions(query, lang, cat=None):
    ui = UI[lang]
    filtered = [(i, f) for i, f in enumerate(FAQS) if cat is None or f["cat"] == cat]
    keyboard = []
    for i, faq in filtered:
        q_text = faq[lang]["q"]
        # Truncate long questions for button label
        label = q_text[:55] + "…" if len(q_text) > 55 else q_text
        keyboard.append([InlineKeyboardButton(label, callback_data=f"q_{i}")])
    # Navigation
    nav = []
    if cat:
        nav.append(InlineKeyboardButton(ui["back_to_categories"], callback_data="show_categories"))
    nav.append(InlineKeyboardButton(ui["main_menu"], callback_data="main_menu"))
    keyboard.append(nav)
    await query.edit_message_text(
        ui["choose_question"],
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

# ─── Show answer ───────────────────────────────────────────────────────────────
async def show_answer(query, lang, idx):
    ui = UI[lang]
    faq = FAQS[idx]
    d = faq[lang]
    cat_label = ui["cats"].get(faq["cat"], faq["cat"])
    text = f"*{d['q']}*\n\n{d['a']}\n\n_{cat_label}_"
    keyboard = [
        [InlineKeyboardButton(ui["back_to_questions"], callback_data=f"cat_{faq['cat']}")],
        [InlineKeyboardButton(ui["main_menu"], callback_data="main_menu")],
    ]
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

# ─── Handle Change Language callback ─────────────────────────────────────────
async def change_lang(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await start(update, context)

# ─── Unknown messages ─────────────────────────────────────────────────────────
async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = context.user_data.get("lang", "en")
    msgs = {
        "en": "Type /start to begin or /help for instructions.",
        "am": "/start ይፃፉ ለመጀምር ወይም /help ለእርዳታ።",
        "ar": "اكتب /start للبدء أو /help للمساعدة.",
    }
    await update.message.reply_text(msgs[lang])

# ─── Main ─────────────────────────────────────────────────────────────────────
def main() -> None:
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help",  help_cmd))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown))

    print("✅ Bot is running... Press Ctrl+C to stop.")
    app.run_polling()

if __name__ == "__main__":
    main()
