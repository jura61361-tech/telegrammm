# 🇰🇭 Cambodia NSAF Telegram AI Assistant (មូលនិធិជាតិជំនួយសង្គម - ម.ជ.ជ.)

A production-ready, RAG-powered Telegram AI Chatbot specialized as the official information assistant for Cambodia's National Social Assistance Fund (**NSAF / មូលនិធិជាតិជំនួយសង្គម** - https://nsaf.gov.kh).

---

## 🏗️ ស្ថាបត្យកម្ម RAG (Retrieval-Augmented Generation Architecture)

ប្រព័ន្ធនេះមិនបញ្ចូលទិន្នន័យទាំងអស់ចូលទៅក្នុង System Prompt ដោយផ្ទាល់នោះទេ ប៉ុន្តែប្រើប្រាស់បច្ចេកវិទ្យា **RAG Layer** ដើម្បីទាញយកតែព័ត៌មានដែលពាក់ព័ន្ធនឹងសំណួររបស់អ្នកប្រើប្រាស់ពី **Knowledge Base (JSON)** មកផ្គួបជាមួយ **Gemini AI**៖

```
           🇰🇭 CITIZEN (ប្រជាពលរដ្ឋ)
                     │
                     ▼
              📱 TELEGRAM BOT
                     │
                     ▼
         🐍 PYTHON BACKEND (bot.py)
                     │
                     ▼
            🔎 NSAF RETRIEVER (search.py)
                     │
       ┌─────────────┴─────────────┐
       ▼                           ▼
📚 15 KNOWLEDGE JSONS       🌐 OFFICIAL SOURCE
(knowledge/*.json)          (https://nsaf.gov.kh)
       │                           │
       └─────────────┬─────────────┘
                     ▼
              🧠 GEMINI 2.5 / FLASH
              (Context + Safety Rules)
                     │
                     ▼
          💬 KHMER / ENGLISH ANSWER
          (With Official Citations 📌)
                     │
                     ▼
              📱 CITIZEN TELEGRAM
```

---

## 📁 រចនាសម្ព័ន្ធគម្រោង (Project Structure)

```
d:\telegram chat bot\
├── bot.py                     # Main Application Builder & Handlers Registry
├── config.py                  # Environment & Settings Configuration
├── gemini.py                  # Gemini RAG Engine & User Memory Manager
├── telegram_handlers.py       # Commands, Inline Keyboard Callbacks & Messages
├── knowledge_base.py          # Knowledge Base Loader (15 JSON files)
├── search.py                  # Language Detector & Topic Retriever
├── utils.py                   # Message chunking (< 4000 chars safety margin)
├── run.py                     # Local Long-Polling Runner (python run.py)
├── set_webhook.py             # CLI Tool to set/delete Webhook for Vercel
├── api/
│   └── index.py               # Vercel Serverless Function (Webhook & Health Check)
├── vercel.json                # Vercel deployment configuration
├── knowledge/                 # មូលដ្ឋានទិន្នន័យផ្លូវការ ១៥ ឯកសារ
│   ├── about_nsaf.json        # សាវតា ចក្ខុវិស័យ និងថ្នាក់ដឹកនាំ
│   ├── family_package.json    # ក្របខណ្ឌកញ្ចប់គ្រួសារ និងការឧបត្ថម្ភគោល
│   ├── pregnancy_children.json # ស្ត្រីមានផ្ទៃពោះ និងកុមារក្រោម ២ឆ្នាំ
│   ├── vocational_training.json # កម្មវិធី TVET (ឥតគិតថ្លៃ + ២៨០,០០០៛/ខែ)
│   ├── disability.json        # ជំនួយជនមានពិការភាព (២៨,០០០៛/ខែ)
│   ├── elderly.json           # ជំនួយជនចាស់ជរា ៦០+ (២៨,០០០៛/ខែ)
│   ├── scholarship.json       # អាហារូបករណ៍សិស្សក្រីក្រ (បឋម-វិទ្យាល័យ)
│   ├── hiv_aids.json          # ជំនួយអ្នកផ្ទុកមេរោគអេដស៍ (២៨,០០០៛/ខែ)
│   ├── equity_card.json       # ព័ត៌មានប័ណ្ណសមធម៌ (ក្រ១, ក្រ២) និងការស្នើសុំ
│   ├── social_security.json   # របបសន្តិសុខសង្គមមន្ត្រីរាជការ និងយុទ្ធជន
│   ├── emergency_assistance.json # ជំនួយទឹកជំនន់ និងសម្ពាធអតិផរណា
│   ├── faq.json               # សំណួរ-ចម្លើយញឹកញាប់ និងការបើកប្រាក់នៅ Wing
│   ├── announcements.json     # កាលវិភាគបើកផ្តល់ប្រាក់ប្រចាំខែ (ថ្ងៃទី២៥)
│   ├── documents.json         # អនុក្រឹត្យលេខ ៦៨, អនុក្រឹត្យលេខ ២១០
│   └── contact.json           # ខ្សែទូរស័ព្ទទាន់ហេតុការណ៍ និងអាសយដ្ឋាន
├── tests/                     # Automated Test Suites
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 📋 ពាក្យបញ្ជា និងប៊ូតុងចុចក្នុង Telegram (Commands & Inline Keyboards)

| Command | ការពិពណ៌នា |
| :--- | :--- |
| `/start` | សារស្វាគមន៍ផ្លូវការ និងការណែនាំអំពី Bot |
| `/programs` | បង្ហាញ **Inline Keyboard** ជ្រើសរើសកម្មវិធីជំនួយសង្គមទាំង ៩ ផ្នែក |
| `/faq` | សំណួរ-ចម្លើយដែលសួរញឹកញាប់ (របៀបបើកប្រាក់នៅ Wing, បាត់កូដ SMS, ...) |
| `/contact` | លេខទូរស័ព្ទទាន់ហេតុការណ៍ (០៩២ ២១៩ ៨៨៨ / ០១៥ ២១៩ ៨៨៨ / ១៤១៩) និងទីស្នាក់ការ |
| `/about` | សាវតារបស់ ម.ជ.ជ., ក្រសួងអាណាព្យាបាល (MoSVY, MEF) និងរចនាសម្ព័ន្ធ |
| `/news` | សេចក្តីជូនដំណឹង និងកាលវិភាគបើកប្រាក់ប្រចាំខែ |
| `/documents` | អនុក្រឹត្យលេខ ៦៨, អនុក្រឹត្យលេខ ២១០ និងលិខិតបទដ្ឋានផ្លូវការ |
| `/reset` | សម្អាតប្រវត្តិសន្ទនារបស់អ្នកប្រើប្រាស់បច្ចុប្បន្ន |
| `/help` | សេចក្តីណែនាំអំពីការប្រើប្រាស់ |

---

## 🚀 របៀបតម្លើង និងដំណើរការ (Quickstart Guide)

### ១. ដំឡើង Dependencies
```bash
pip install -r requirements.txt
```

### ២. កំណត់ឯកសារ `.env`
ចម្លងពី `.env.example` ទៅជា `.env`៖
```env
TELEGRAM_BOT_TOKEN=8482185744:AAEZCb05XtLrJ-3IxC3xY-vv2lTbKSjhnJ0
GEMINI_API_KEY=your_gemini_api_key_here
```

### ៣. ដំណើរការលើកុំព្យូទ័រ (Local Polling Mode)
```bash
python run.py
```

### ៤. Deploy ទៅកាន់ Vercel (24/7 Serverless Webhook)
1. Push គម្រោងទៅ GitHub Repo របស់អ្នក។
2. Import ចូលទៅក្នុង [Vercel](https://vercel.com) រួចកំណត់ Environment Variables (`TELEGRAM_BOT_TOKEN` និង `GEMINI_API_KEY`)។
3. កំណត់ Webhook URL ទៅកាន់ Telegram ដោយប្រើ Script ជំនួយ៖
   ```bash
   python set_webhook.py --set https://your-project.vercel.app
   ```
4. ពិនិត្យមើលស្ថានភាព Webhook៖
   ```bash
   python set_webhook.py --info
   ```

---

## 🛡️ សុវត្ថិភាព និងវិធានការឆ្លើយតប (Safety Rules)

- **មិនបំផ្លើសទិន្នន័យ (No Hallucination):** Bot ឆ្លើយផ្អែកលើទិន្នន័យជាក់ស្តែងពី NSAF Official Knowledge Base ប៉ុណ្ណោះ។
- **ការបញ្ជាក់សិទ្ធិ (Eligibility Disclaimer):** Bot មិនប្រើពាក្យថា *«អ្នកប្រាកដជាមានសិទ្ធិទទួលបានប្រាក់»* ឡើយ ប៉ុន្តែប្រើពាក្យថា *«តាមលក្ខខណ្ឌដែលបានផ្សព្វផ្សាយដោយ ម.ជ.ជ. អ្នកអាចមានសិទ្ធិ ប្រសិនបើបំពេញលក្ខខណ្ឌទាំងនេះ...»*។
- **ប្រភពផ្លូវការ (Citations):** រាល់ចម្លើយសំខាន់ៗសុទ្ធតែភ្ជាប់ជាមួយតំណភ្ជាប់ប្រភពផ្លូវការពី [https://nsaf.gov.kh/](https://nsaf.gov.kh/)។
- **ការសម្ងាត់ (Privacy):** Bot មិនស្នើសុំលេខសម្ងាត់ធនាគារ លេខកាត ឬទិន្នន័យផ្ទាល់ខ្លួនដែលមិនចាំបាច់ឡើយ។
