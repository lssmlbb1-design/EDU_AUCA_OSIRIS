# EduBot — Капсула времени: Настройка реальных данных

> **Дата создания:** 2026-07-28
> **Текущий режим:** `MODE_FAKE_DATA=True` (все команды работают с фейковыми данными)
> **Цель:** Когда получишь доступ к сервисам, поменяй `False` и заполни ниже.

---

## Когда менять `MODE_FAKE_DATA=False`

1. **Gemini API** — уже настроен, ключ есть
2. **Gmail** — нужен OAuth credentials файл
3. **E-course/Edupage** — нужны логины вузовских систем
4. **Telegram Bot Token** — уже работает

---

## Что нужно сделать по шагам

### 1. Gemini API (LLM)
- [x] API ключ уже есть: `GEMINI_API_KEY=AQ.Ab8RN6...`
- [x] Модель: `gemini-2.5-flash`
- [ ] Убедиться что бот работает с реальным LLM (выставить `MODE_FAKE_DATA=False`)
- [ ] Протестировать `/ask`, `/quiz`, `/anki` — должны генерировать реальные ответы

### 2. Gmail (email-сводки)
- [ ] Скачать `gmail_credentials.json` из Google Cloud Console
  - Go to: https://console.cloud.google.com/apis/credentials
  - Создать OAuth 2.0 Client ID (Desktop app)
  - Скачать JSON
- [ ] Положить файл как `gmail_credentials.json` в корень проекта (`~/Projects/EduBot/`)
- [ ] При первом запуске с `MODE_FAKE_DATA=False` откроется браузер для авторизации
- [ ] Токен сохранится в `gmail_token.json`
- [ ] Протестировать `/email`

### 3. E-course / Edupage (авто-получение оценок)
- [ ] Заполнить в `.env`:
  ```
  ECOURSE_LOGIN=твой_логин
  ECOURSE_PASSWORD=твой_пароль
  EDUPAGE_LOGIN=твой_логин
  EDUPAGE_PASSWORD=твой_пароль
  ```
- [ ] Реализовать скрапер в `providers/` (пока заглушка)
- [ ] Протестировать `/refresh`

### 4. College Channel (мониторинг)
- [ ] Узнать ID канала вуза в Telegram
- [ ] Заполнить `TELEGRAM_COLLEGE_CHANNEL=канал_id`
- [ ] Реализовать обработчик в `providers/college_channel.py`

### 5. Силлабусы
- [ ] Положить силлабусы (PDF/DOCX) в `syllabus_sources/`
- [ ] Формат названия: `Математика - Иванов.pdf` или просто `Математика.pdf`
- [ ] Бот автоматически распарсит и создаст расписание/дедлайны

---

## Как менять режим

```bash
# Открыть .env
nano ~/Projects/EduBot/.env

# Найти строку:
MODE_FAKE_DATA=True

# Поменять на:
MODE_FAKE_DATA=False

# Перезапустить бота
python telegram_bot.py
```

---

## Текущая структура файлов

```
~/Projects/EduBot/
├── .env                    ← настройки (MODE_FAKE_DATA, токены, пути)
├── telegram_bot.py         ← Telegram бот (все команды)
├── app.py                  ← CLI (process, today, quiz, gpa, etc.)
├── services.py             ← оркестр сервисов
├── config/
│   ├── settings.py         ← Pydantic Settings (читает .env)
│   ├── pipeline.yaml       ← включение/выключение stages
│   └── logging.yaml        ← логирование
├── models/                 ← Pydantic модели (Syllabus, Note, Quiz, etc.)
├── llm/                    ← LLM провайдеры (Gemini, Mock, OpenAI-compatible)
├── pipeline/               ← 11 stages обработки
├── scanner/                ← сканирование папки загрузки + классификация
├── syllabus/               ← загрузка/парсинг/кэш силлабусов
├── scheduler/              ← дедлайны + ежедневный распорядок
├── gpa/                    ← калькулятор GPA
├── quiz/                   ← генерация + проверка квизов
├── email_service/          ← Gmail авторизация + отчёты
├── providers/              ← протоколы (оценки, college channel)
├── storage/                ← JSON хранилища (graph, index, quiz_history)
├── obsidian/               ← запись в Obsidian vault
├── anki/                   ← генерация Anki колод (.apkg)
├── tests/                  ← 12 тестов (все ✅)
└── vault/                  ← локальная копия vault (для тестов)
```

---

## Напоминание через 3 месяца

Когда будет доступ к:
1. **Gmail OAuth** — создать `gmail_credentials.json`
2. **E-course** — заполнить логины в `.env`
3. **College channel** — добавить ID канала

Поменять `MODE_FAKE_DATA=False` и протестировать все команды.

---

*Этот файл — напоминание для себя. Удали после настройки реальных данных.*
