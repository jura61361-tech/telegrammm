# 🇰🇭 Cambodia NSAF Telegram AI Assistant (មូលនិធិជាតិជំនួយសង្គម - ម.ជ.ជ.)

An asynchronous, production-ready Telegram AI Chatbot specialized as the official information assistant for Cambodia's National Social Assistance Fund (**NSAF / មូលនិធិជាតិជំនួយសង្គម** - https://nsaf.gov.kh).

Built with:
- **Python 3.10+**
- **python-telegram-bot** (v20+ async)
- **google-genai** (Google Gemini 2.5 Flash SDK)
- **Dual Execution Modes**:
  1. 💻 **Local Polling Mode** (for quick local development & testing)
  2. ⚡ **Vercel Serverless Webhook Mode** (for 24/7 cloud hosting on Vercel)

---

## 📁 រចនាសម្ព័ន្ធគម្រោង / Project Structure

```
d:\telegram chat bot\
├── .env.example              # គំរូកំណត់ Environment Variables
├── requirements.txt          # បញ្ជី Dependencies
├── vercel.json               # Vercel deployment configuration
├── run.py                    # Local Polling Runner (python run.py)
├── set_webhook.py            # ឧបករណ៍កំណត់/លុប Webhook សម្រាប់ Vercel
├── api/
│   └── index.py              # Vercel Serverless Function (Webhook Handler)
└── src/
    ├── __init__.py
    ├── config.py             # គ្រប់គ្រង Settings & ENV
    ├── nasf_prompt.py        # System Prompt & ចំណេះដឹង NSAF ផ្លូវការ (Khmer/English)
    ├── session_store.py      # រក្សាទុក Chat Session & User API Keys ក្នុង Memory
    ├── gemini_service.py     # Gemini 2.5 Flash Client & Multi-turn Chat logic
    ├── bot.py                # Command & Message Handlers របស់ Telegram
    └── utils.py              # មុខងារជំនួយ (Split long messages < 4000 chars)
```

---

## 🚀 របៀបតម្លើង និងដំណើរការលើកុំព្យូទ័រ (Local Mode)

### ១. ដំឡើង Dependencies
```bash
pip install -r requirements.txt
```

### ២. បង្កើតឯកសារ `.env`
ចម្លងពី `.env.example` បង្កើតជា `.env`:
```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
GEMINI_API_KEY=your_gemini_api_key_here
```
> *ចំណាំ៖ `GEMINI_API_KEY` មិនបង្ខំទេ ប្រសិនបើអ្នកចង់ឱ្យអ្នកប្រើប្រាស់វាយ API Key ផ្ទាល់ខ្លួនតាមរយៈ `/setkey`។*

### ៣. ដំណើរការ Bot
```bash
python run.py
```
ពេលដំណើរការជោគជ័យ អ្នកអាចចូលទៅកាន់ Telegram ហើយវាយ `/start` ដើម្បីសាកល្បង!

---

## ☁️ របៀប Deploy ទៅកាន់ Vercel (Vercel Serverless Mode)

### ១. Push កូដទៅកាន់ GitHub
បង្កើត Git repository ហើយ push កូដទាំងអស់ទៅកាន់ GitHub របស់អ្នក៖
```bash
git init
git add .
git commit -m "Initial commit of NSAF Telegram Bot"
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```

### ២. ភ្ជាប់ជាមួយ Vercel
1. ចូលទៅកាន់ [Vercel Dashboard](https://vercel.com/dashboard)
2. ចុច **Add New...** -> **Project** រួចជ្រើសរើស Repository របស់អ្នក
3. នៅត្រង់ផ្នែក **Environment Variables** សូមបន្ថែម៖
   - `TELEGRAM_BOT_TOKEN` = Bot Token ពី @BotFather
   - `GEMINI_API_KEY` = Gemini API Key ពី Google AI Studio
   - `WEBHOOK_SECRET` = (ស្រេចចិត្ត) លេខកូដសម្ងាត់ការពារ Webhook
4. ចុច **Deploy**។

### ៣. ចុះឈ្មោះ Webhook ទៅ Telegram
បន្ទាប់ពី Vercel build ចប់ អ្នកនឹងទទួលបាន URL ឧទាហរណ៍៖ `https://nsaf-bot.vercel.app`។
ដំណើរការបញ្ជាខាងក្រោមនៅលើ Terminal របស់អ្នកដើម្បីភ្ជាប់ Telegram Webhook ៖
```bash
python set_webhook.py --set https://nsaf-bot.vercel.app
```
ពិនិត្យមើលស្ថានភាព Webhook៖
```bash
python set_webhook.py --info
```

> 💡 **ចំណាំ៖** ប្រសិនបើចង់ប្តូរមក Run Local Polling វិញ សូមលុប Webhook ចេញជាមុនសិន ដោយប្រើ៖
> ```bash
> python set_webhook.py --delete
> ```

---

## 📋 បញ្ជីពាក្យបញ្ជាក្នុង Telegram / Available Commands

| Command | ការពិពណ៌នា (Khmer) | Description (English) |
| :--- | :--- | :--- |
| `/start` | បង្ហាញសារស្វាគមន៍ និងព័ត៌មានអំពី NSAF | Welcome message & NSAF overview |
| `/help` | សេចក្តីណែនាំអំពីការប្រើប្រាស់ និងលេខទូរស័ព្ទទាក់ទង | Usage guide & contact details |
| `/setkey <KEY>` | កំណត់ Gemini API Key ផ្ទាល់ខ្លួន (សារនឹងលុបភ្លាមៗ) | Store user's Gemini key (message auto-deleted) |
| `/clearkey` | លុប Gemini API Key ផ្ទាល់ខ្លួនចេញ | Remove user's stored custom key |
| `/reset` | សម្អាតប្រវត្តិសន្ទនា ដើម្បីសួរប្រធានបទថ្មី | Reset ongoing conversation context |

---

## 🛡️ សុវត្ថិភាព និងការសម្ងាត់ (Privacy & Security)
- ពាក្យបញ្ជា `/setkey <API_KEY>` នឹងព្យាយាមលុប (delete) សាររបស់អ្នកប្រើប្រាស់ចេញពី Telegram Chat ភ្លាមៗ ដើម្បីកុំឱ្យបែកធ្លាយ Key នៅក្នុង Chat History។
- ប្រព័ន្ធចងចាំការសន្ទនា (Multi-turn conversation) តាម Session របស់ User ម្នាក់ៗនៅក្នុង Memory។
- សារវែងជាង 4,000 តួអក្សរ ត្រូវបានបំបែកជាចំណែកៗដោយស្វ័យប្រវត្តិដើម្បីការពារបញ្ហាលើសកំណត់របស់ Telegram (4,096 chars limit)។
- ឆ្លើយតបតែប្រធានបទទាក់ទងនឹង មូលនិធិជាតិជំនួយសង្គម (NSAF), ប័ណ្ណសមធម៌ (IDPoor), កញ្ចប់គ្រួសារ, និងនីតិវិធីសាលាឃុំ/សង្កាត់ប៉ុណ្ណោះ។
