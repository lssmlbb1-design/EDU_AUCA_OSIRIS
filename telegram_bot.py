import asyncio, json, logging, os
from datetime import date, timedelta
from pathlib import Path
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, MessageHandler, filters
from anki.deck import AnkiDeckBuilder
from config.settings import Settings
from gpa.calculator import calculate, calculate_all, SCALE
from llm.schemas.prompts import ANKI_SYSTEM
from llm.schemas.responses import AnkiResponse
from models import Document, GradeEntry, GradingItem, Note, Syllabus
from obsidian.writer import ObsidianWriter
from pipeline.stages.note import slugify
from quiz.generator import QuizGenerator
from scanner.processor import LectureProcessor
from scheduler.daily import build_today
from scheduler.deadlines import upcoming_deadlines
from services import Services
from storage.json_store import AtomicJSONStore

FAKE_GRADES = [
    GradeEntry(course="Математика", assignment="ДЗ1", earned=45, maximum=50, date=date.today()-timedelta(days=10)),
    GradeEntry(course="Математика", assignment="ДЗ2", earned=48, maximum=50, date=date.today()-timedelta(days=5)),
    GradeEntry(course="Физика", assignment="Лаб1", earned=18, maximum=20, date=date.today()-timedelta(days=7)),
]
FAKE_SYLLABI = [
    Syllabus(course="Математика", teacher="Иванов И.И.", grading=[
        GradingItem(name="ДЗ1", weight=20, date=date.today()-timedelta(days=10)),
        GradingItem(name="ДЗ2", weight=20, date=date.today()-timedelta(days=5)),
        GradingItem(name="Экзамен", weight=60, date=date.today()+timedelta(days=30)),
    ], source_path=Path("fake")),
    Syllabus(course="Физика", teacher="Петров П.П.", grading=[
        GradingItem(name="Лаб1", weight=30, date=date.today()-timedelta(days=7)),
        GradingItem(name="Экзамен", weight=70, date=date.today()+timedelta(days=25)),
    ], source_path=Path("fake2")),
]

NOTES_DIR = Path("/home/dean/Note/Заметки из бота")

def _mode(settings): return "fake" if settings.mode_fake_data else "real"
async def allowed(update, context):
    expected = context.bot_data["settings"].telegram_chat_id
    return not expected or str(update.effective_chat.id) == expected

async def start(update, context):
    if not await allowed(update, context): return
    mode = _mode(context.bot_data["settings"])
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("Сегодня", callback_data="today"), InlineKeyboardButton("Граф", callback_data="graph")],
        [InlineKeyboardButton("Статус", callback_data="status"), InlineKeyboardButton("GPA", callback_data="gpa")],
    ])
    await update.effective_message.reply_text(
        f"EduBot [{mode.upper()}]\n\n"
        "Команды:\n"
        "/start — меню\n"
        "/today — расписание\n"
        "/graph — граф знаний\n"
        "/status — оценки\n"
        "/gpa — GPA все предметы\n"
        "/gpa Математика — GPA по предмету\n"
        "/gpa A — цель (A/B/C/D)\n"
        "/search — поиск\n"
        "/ask — вопрос по заметкам\n"
        "/note — сохранить заметку\n"
        "/quiz — квиз\n"
        "/anki — Anki колода\n"
        "/email — дайджест\n"
        "/scan — сканировать папку\n"
        "/model — API ключи и модели\n"
        "\nОтправь файл (PDF/DOCX) — обработаю.",
        reply_markup=keyboard
    )

async def today(update, context):
    if not await allowed(update, context): return
    services = context.bot_data["services"]; settings = context.bot_data["settings"]
    if settings.mode_fake_data:
        lines = [f"Сегодня: {date.today():%d.%m.%Y}", "[FAKE DATA]"]
        for s in FAKE_SYLLABI:
            lines += [f"\n{s.course}:", f"  Преподаватель: {s.teacher}", f"  Ближайший дедлайн: {s.grading[-1].name} ({s.grading[-1].date})"]
        await update.effective_message.reply_text("\n".join(lines))
    else:
        await update.effective_message.reply_text(await build_today(services.syllabi, services.index))

async def graph(update, context):
    if not await allowed(update, context): return
    data = await context.bot_data["services"].graph.get()
    text = "\n".join(f"{key}: {', '.join(values)}" for key, values in data.items()) or "Граф пуст."
    await update.effective_message.reply_text(text)

async def status(update, context):
    if not await allowed(update, context): return
    settings = context.bot_data["settings"]
    if settings.mode_fake_data:
        lines = ["[FAKE DATA] Оценки:\n"] + [f"{x.course}: {x.assignment} {x.earned}/{x.maximum}" for x in FAKE_GRADES]
        await update.effective_message.reply_text("\n".join(lines))
    else:
        rows = await AtomicJSONStore(settings.grades_file, []).read()
        grades = [GradeEntry.model_validate(row) for row in rows]
        text = "\n".join(f"{x.course}: {x.assignment} {x.earned}/{x.maximum}" for x in grades) or "Оценок пока нет."
        await update.effective_message.reply_text(text)

async def refresh(update, context):
    if await allowed(update, context):
        settings = context.bot_data["settings"]
        if settings.mode_fake_data:
            await update.effective_message.reply_text("[FAKE] Оценки: ДЗ1=45/50, ДЗ2=48/50, Лаб1=18/20")
        else:
            await update.effective_message.reply_text("Источник оценок не настроен.")

async def search(update, context):
    if not await allowed(update, context): return
    query = " ".join(context.args).strip()
    if not query: return await update.effective_message.reply_text("Использование: /search тема")
    rows = await context.bot_data["services"].index.search(query)
    await update.effective_message.reply_text("\n".join(f"{x.title} -> {x.slug}.md" for x in rows) or "Ничего не найдено.")

async def ask(update, context):
    if not await allowed(update, context): return
    question = " ".join(context.args).strip()
    if not question: return await update.effective_message.reply_text("Использование: /ask вопрос")
    services = context.bot_data["services"]; settings = context.bot_data["settings"]
    if settings.mode_fake_data:
        await update.effective_message.reply_text(f"[FAKE] Ответ: {question}\n\nРеальный ответ будет через Gemini (MODE_FAKE_DATA=False).")
        return
    matches = await services.index.search(question)
    parts = []
    for item in matches[:5]:
        path = services.vault.note_path(item.slug)
        if path.exists(): parts.append(path.read_text(encoding="utf-8")[:12000])
    prompt = f"Answer only from this context. Say when evidence is missing.\nCONTEXT:\n{' '.join(parts)}\nQUESTION: {question}"
    answer = await services.llm.complete(prompt)
    await update.effective_message.reply_text(answer[:4000])

async def note(update, context):
    if not await allowed(update, context): return
    text = " ".join(context.args).strip()
    if not text: return await update.effective_message.reply_text("Использование: /note текст")
    title = text.splitlines()[0][:80]
    slug = slugify(title)
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    path = NOTES_DIR / f"{slug}.md"
    body = f"---\ntitle: {title}\ndate: {date.today().isoformat()}\nsource: telegram\n---\n\n# {title}\n\n{text}\n"
    path.write_text(body, encoding="utf-8")
    await update.effective_message.reply_text(f"Сохранено: Заметки из бота/{path.name}")

async def quiz(update, context):
    if not await allowed(update, context): return
    topic = " ".join(context.args).strip()
    services = context.bot_data["services"]; settings = context.bot_data["settings"]
    if settings.mode_fake_data:
        await update.effective_message.reply_text(f"[FAKE] Квиз: {topic}\n\n1. Что такое производная?\n  0: Предел\n  1: Интеграл\n  2: Корень\n\nРеальный квиз через Gemini.")
        return
    matches = await services.index.search(topic)
    if not matches: return await update.effective_message.reply_text("Заметка не найдена.")
    source = services.vault.note_path(matches[0].slug).read_text(encoding="utf-8")
    model = await QuizGenerator(services.llm).generate(topic, source)
    text = "\n\n".join(
        f"{i + 1}. {q.prompt}\n" + "\n".join(f"  {j}: {c}" for j, c in enumerate(q.choices))
        for i, q in enumerate(model.questions)
    )
    await update.effective_message.reply_text(text[:4000])

async def anki(update, context):
    if not await allowed(update, context): return
    topic = " ".join(context.args).strip()
    services = context.bot_data["services"]; settings = context.bot_data["settings"]
    if settings.mode_fake_data:
        await update.effective_message.reply_text(f"[FAKE] Anki: {topic}\nРеальная колода через Gemini.")
        return
    matches = await services.index.search(topic)
    if not matches: return await update.effective_message.reply_text("Заметка не найдена.")
    source = services.vault.note_path(matches[0].slug).read_text(encoding="utf-8")
    cards = (await services.llm.generate_json(source, AnkiResponse, ANKI_SYSTEM)).root
    path = await AnkiDeckBuilder(settings.anki_output_dir).build(matches[0].title, cards, matches[0].source)
    with path.open("rb") as stream:
        await update.effective_message.reply_document(stream, filename=path.name)

async def gpa(update, context):
    if not await allowed(update, context): return
    args = " ".join(context.args).strip()
    settings = context.bot_data["settings"]; services = context.bot_data["services"]
    target = settings.target_letter
    course_filter = None
    if args:
        upper = args.upper()
        if upper in SCALE:
            target = upper
        else:
            course_filter = args.lower()
    if settings.mode_fake_data:
        syllabi = FAKE_SYLLABI
        grades = FAKE_GRADES
    else:
        syllabi = await services.syllabi.all()
        rows = await AtomicJSONStore(settings.grades_file, []).read()
        grades = [GradeEntry.model_validate(row) for row in rows]
    if course_filter:
        syllabi = [s for s in syllabi if course_filter in s.course.lower()]
        if not syllabi:
            await update.effective_message.reply_text(f"Предмет '{args}' не найден.\nДоступные: {', '.join(s.course for s in (FAKE_SYLLABI if settings.mode_fake_data else []))}")
            return
    result = calculate_all(syllabi, grades, target)
    lines = [f"[{'FAKE' if settings.mode_fake_data else 'GPA'}] Цель: {target} ({SCALE[target]}%)\n"]
    for r in result.subjects:
        if r.remaining_weight <= 0 and r.feasible:
            lines.append(f"  {r.course}: {r.current_letter} ({r.current_percent}%) — ЦЕЛЬ ДОСТИГНУТА")
        elif not r.feasible:
            lines.append(f"  {r.course}: {r.current_letter} ({r.current_percent}%) — НЕВОЗМОЖНО")
            lines.append(f"    Ты проебал шанс. Максимум что ты можешь получить: {r.max_possible}%")
            if r.missing:
                lines.append(f"    Не сдано: {', '.join(r.missing)}")
        else:
            lines.append(f"  {r.course}: {r.current_letter} ({r.current_percent}%)")
            lines.append(f"    Нужно: {r.required_average}% с «{r.missing[0]}» ({r.remaining_weight}% вес)")
    if result.needs_action:
        lines.append("\nЧто исправить:")
        for r in result.needs_action:
            if r.feasible:
                lines.append(f"  {r.course}: сдать «{r.next_opportunity}» на {r.required_average}%+")
            else:
                lines.append(f"  {r.course}: НЕВОЗМОЖНО достичь {target}")
    await update.effective_message.reply_text("\n".join(lines))

async def model(update, context):
    if not await allowed(update, context): return
    settings = context.bot_data["settings"]
    args = " ".join(context.args).strip()
    if not args:
        env_path = Path(__file__).parent / ".env"
        lines = [
            "TEKUSCHIE API KLYUCHI I MODELI:",
            "",
            f"LLM: {settings.llm_provider} / {settings.llm_model}",
            f"NBLLM: {settings.nbllm_provider} / {settings.nbllm_model}",
            f"GEMINI_API_KEY: {'ЕСТЬ' if settings.llm_api_key.get_secret_value() else 'НЕТ'}",
            f"NBLLM_API_KEY: {'ЕСТЬ' if settings.nbllm_api_key.get_secret_value() else 'НЕТ'}",
            "",
            "KOMANDY:",
            "/model llm gemini gemini-2.5-flash",
            "/model llm openai gpt-4o",
            "/model nbllm gemini gemini-2.5-flash",
            "/model key llm AQ.Ab8RN...",
            "/model key nbllm sk-...",
            "/model list",
            "",
            "FAYL .env:",
            str(env_path),
        ]
        await update.effective_message.reply_text("\n".join(lines))
        return
    parts = args.split()
    cmd = parts[0] if parts else ""
    if cmd == "list":
        env_path = Path(__file__).parent / ".env"
        content = env_path.read_text(encoding="utf-8") if env_path.exists() else "NO .env"
        await update.effective_message.reply_text(f".env:\n{content[:3000]}")
        return
    if cmd == "llm" and len(parts) >= 3:
        provider, model_name = parts[1], parts[2]
        _update_env("LLM_PROVIDER", provider)
        _update_env("LLM_MODEL", model_name)
        await update.effective_message.reply_text(f"LLM: {provider} / {model_name}\nПерезапусти бота.")
        return
    if cmd == "nbllm" and len(parts) >= 3:
        provider, model_name = parts[1], parts[2]
        _update_env("NBLLM_PROVIDER", provider)
        _update_env("NBLLM_MODEL", model_name)
        await update.effective_message.reply_text(f"NBLLM: {provider} / {model_name}\nПерезапусти бота.")
        return
    if cmd == "key" and len(parts) >= 3:
        which, key = parts[1], parts[2]
        if which == "llm":
            _update_env("LLM_API_KEY", key)
            await update.effective_message.reply_text(f"LLM API Key обновлён.\nПерезапусти бота.")
        elif which == "nbllm":
            _update_env("NBLLM_API_KEY", key)
            await update.effective_message.reply_text(f"NBLLM API Key обновлён.\nПерезапусти бота.")
        else:
            await update.effective_message.reply_text("Использование: /model key llm КЛЮЧ\n/model key nbllm КЛЮЧ")
        return
    await update.effective_message.reply_text("Использование:\n/model — показать текущие\n/model llm gemini gemini-2.5-flash\n/model key llm AQ.Ab8RN...")

def _update_env(key, value):
    env_path = Path(__file__).parent / ".env"
    if not env_path.exists(): return
    lines = env_path.read_text(encoding="utf-8").splitlines()
    found = False
    for i, line in enumerate(lines):
        if line.startswith(f"{key}="):
            lines[i] = f"{key}={value}"; found = True; break
    if not found:
        lines.append(f"{key}={value}")
    env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

async def email_report(update, context):
    if not await allowed(update, context): return
    from email_service.report import build_report, build_fake_report, send
    settings = context.bot_data["settings"]
    deadlines = await upcoming_deadlines(context.bot_data["services"].syllabi, settings.deadline_remind_days)
    if settings.mode_fake_data:
        fake_deadlines = [(FAKE_SYLLABI[0], g) for g in FAKE_SYLLABI[0].grading if g.date]
        body = build_fake_report(fake_deadlines, [], ["Проверить дз по математике", "Повторить физику"])
        send(settings, body)
        await update.effective_message.reply_text(f"[FAKE] Сводка:\n\n{body}")
    else:
        await asyncio.to_thread(send, settings, build_report(deadlines, [], []))
        await update.effective_message.reply_text("Сводка отправлена на почту.")

async def handle_document(update, context):
    if not await allowed(update, context): return
    doc = update.message.document
    if not doc: return
    allowed_ext = {".pdf", ".docx", ".md", ".txt"}
    file_ext = Path(doc.file_name).suffix.lower() if doc.file_name else ""
    if file_ext not in allowed_ext:
        return await update.effective_message.reply_text(f"Поддерживаются: {', '.join(allowed_ext)}")
    settings = context.bot_data["settings"]
    if settings.mode_fake_data:
        await update.effective_message.reply_text(f"[FAKE] Файл: {doc.file_name}\nСохраняю в to_process/. Реальная обработка включится с MODE_FAKE_DATA=False.")
    await update.effective_message.reply_text("Скачиваю файл...")
    tg_file = await doc.get_file()
    upload_dir = settings.upload_dir; upload_dir.mkdir(parents=True, exist_ok=True)
    dest = upload_dir / doc.file_name; await tg_file.download_to_drive(str(dest))
    if not settings.mode_fake_data:
        await update.effective_message.reply_text(f"Файл сохранён: {doc.file_name}\nОпределяю предмет...")
        services = context.bot_data["services"]
        processor = LectureProcessor(services, settings)
        subject = await processor.process_single(dest)
        await update.effective_message.reply_text(f"Предмет: {subject}\nОбработка завершена!\nКонспект: Education_AUCA/{subject}/{doc.file_name}")
    else:
        await update.effective_message.reply_text(f"Файл сохранён: to_process/{doc.file_name}")

async def scan_folder(update, context):
    if not await allowed(update, context): return
    settings = context.bot_data["settings"]
    if settings.mode_fake_data:
        files = [f for f in os.listdir(settings.upload_dir) if os.path.isfile(settings.upload_dir/f)] if settings.upload_dir.exists() else []
        await update.effective_message.reply_text(f"[FAKE] Папка: {settings.upload_dir}\nФайлов: {len(files)}\n{chr(10).join(files[:10]) if files else 'Пуста'}")
        return
    await update.effective_message.reply_text("Сканирую...")
    services = context.bot_data["services"]
    result = await LectureProcessor(services, settings).scan_and_process()
    msg = f"Обработано: {result['processed']}"
    if result["errors"]:
        msg += "\nОшибки:\n" + "\n".join(f"  {e['file']}: {e['error'][:80]}" for e in result["errors"][:5])
    await update.effective_message.reply_text(msg)

async def button(update, context):
    await update.callback_query.answer()
    data = update.callback_query.data
    if data == "gpa":
        await gpa(update, context)
    else:
        await {"today": today, "graph": graph, "status": status}[data](update, context)

def build_application():
    settings = Settings()
    token = settings.telegram_bot_token.get_secret_value()
    if not token: raise ValueError("TELEGRAM_BOT_TOKEN is required")
    app = Application.builder().token(token).post_init(_post_init).build()
    app.bot_data.update(settings=settings, services=Services(settings))
    handlers = {"start": start, "today": today, "graph": graph, "status": status, "refresh": refresh, "search": search, "ask": ask, "note": note, "quiz": quiz, "anki": anki, "gpa": gpa, "email": email_report, "scan": scan_folder, "model": model}
    for name, handler in handlers.items(): app.add_handler(CommandHandler(name, handler))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(CallbackQueryHandler(button, pattern="^(today|graph|status|gpa)$"))
    return app

async def _post_init(application):
    bot = application.bot; me = await bot.get_me(); settings = application.bot_data["settings"]
    mode = "FAKE" if settings.mode_fake_data else "REAL"
    logging.info(f"Bot: @{me.username} | Mode: {mode} | LLM: {settings.llm_provider}/{settings.llm_model}")
    logging.info(f"Vault: {settings.education_root} | Upload: {settings.upload_dir}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    logging.info("Starting EduBot...")
    build_application().run_polling(drop_pending_updates=True)
