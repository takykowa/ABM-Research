const TASKS = [
  {
    id: "infra",
    title: "1. Инфраструктура и настройка",
    items: [
      { id: "infra_1", text: "Создать структуру папок проекта", done: true },
      { id: "infra_2", text: "Создать requirements.txt", done: true },
      { id: "infra_3", text: "Создать .env.example", done: true },
      { id: "infra_4", text: "Создать config.py", done: true },
      { id: "infra_5", text: "Заполнить .env — ANTHROPIC_API_KEY", done: false },
      { id: "infra_6", text: "Заполнить .env — PERPLEXITY_API_KEY", done: false },
      { id: "infra_7", text: "Заполнить .env — CLAY_API_KEY", done: false },
      { id: "infra_8", text: "Заполнить .env — AIRTABLE_TOKEN", done: false },
      { id: "infra_9", text: "Установить зависимости (pip install)", done: false },
      { id: "infra_10", text: "Установить ffmpeg (для Whisper)", done: false },
    ]
  },
  {
    id: "airtable",
    title: "2. Airtable интеграция",
    items: [
      { id: "at_1", text: "Подключение к базе ABM Research", done: true },
      { id: "at_2", text: "Чтение компаний со статусом «To Research»", done: true },
      { id: "at_3", text: "Обновление полей записи", done: true },
      { id: "at_4", text: "Протестировать чтение реальных данных", done: false },
      { id: "at_5", text: "Протестировать запись в Hook 1/2/3", done: false },
      { id: "at_6", text: "Пагинация для таблиц > 100 записей", done: false },
    ]
  },
  {
    id: "perplexity",
    title: "3. Веб-ресёрч через Perplexity",
    items: [
      { id: "px_1", text: "Базовый клиент Perplexity API", done: true },
      { id: "px_2", text: "research_company — профиль компании", done: true },
      { id: "px_3", text: "research_intent_signals — сигналы намерения", done: true },
      { id: "px_4", text: "Протестировать на 1-2 реальных компаниях", done: false },
      { id: "px_5", text: "Настроить промпты под специфику заказчиков", done: false },
      { id: "px_6", text: "Добавить кэширование результатов", done: false },
    ]
  },
  {
    id: "clay",
    title: "4. Обогащение данных через Clay",
    items: [
      { id: "cl_1", text: "Базовый клиент Clay API", done: true },
      { id: "cl_2", text: "find_decision_makers — поиск ЛПРов", done: true },
      { id: "cl_3", text: "enrich_person — обогащение по LinkedIn", done: true },
      { id: "cl_4", text: "enrich_company — данные о компании", done: true },
      { id: "cl_5", text: "Проверить актуальные Clay API endpoints", done: false },
      { id: "cl_6", text: "Протестировать поиск ЛПРов", done: false },
      { id: "cl_7", text: "Настроить целевые роли (CMO, VP Marketing...)", done: false },
    ]
  },
  {
    id: "whisper",
    title: "5. Голосовой ввод (Whisper)",
    items: [
      { id: "wh_1", text: "Запись аудио с микрофона", done: true },
      { id: "wh_2", text: "Автоостановка по тишине", done: true },
      { id: "wh_3", text: "Транскрипция через локальный Whisper", done: true },
      { id: "wh_4", text: "Протестировать распознавание русской речи", done: false },
      { id: "wh_5", text: "Подобрать размер модели (small/medium)", done: false },
      { id: "wh_6", text: "Настроить порог тишины под микрофон", done: false },
    ]
  },
  {
    id: "researcher",
    title: "6. Исследование и анализ (Claude)",
    items: [
      { id: "re_1", text: "Полный цикл ресёрча по одной компании", done: true },
      { id: "re_2", text: "Генерация 3 персонализированных хуков", done: true },
      { id: "re_3", text: "Анализ tech stack gaps", done: true },
      { id: "re_4", text: "Определение фокуса и intent signal", done: true },
      { id: "re_5", text: "Тест end-to-end на реальной компании", done: false },
      { id: "re_6", text: "Настроить промпты под вашу специфику", done: false },
      { id: "re_7", text: "Добавить генерацию Battle Brief", done: false },
    ]
  },
  {
    id: "agent",
    title: "7. Главный агент",
    items: [
      { id: "ag_1", text: "Интерактивный режим (текстовые команды)", done: true },
      { id: "ag_2", text: "Голосовой режим (--voice)", done: true },
      { id: "ag_3", text: "Пакетный запуск (--run)", done: true },
      { id: "ag_4", text: "Тест полного флоу на 1 компании", done: false },
      { id: "ag_5", text: "Тест пакетного запуска на 5+ компаниях", done: false },
      { id: "ag_6", text: "Отчёт по итогам ресёрча", done: false },
    ]
  },
  {
    id: "next",
    title: "8. Следующая итерация",
    items: [
      { id: "nx_1", text: "battle_brief.py — PDF/Markdown карточка аккаунта", done: false },
      { id: "nx_2", text: "linkedin_monitor.py — мониторинг ЛПРов", done: false },
      { id: "nx_3", text: "6sense интеграция — intent data", done: false },
      { id: "nx_4", text: "Slack-нотификации для BDR", done: false },
      { id: "nx_5", text: "Веб-интерфейс — дашборд результатов", done: false },
    ]
  }
];
