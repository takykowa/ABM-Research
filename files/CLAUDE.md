# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Проект

ABM Research Agent — инструмент для автоматического исследования аккаунтов из Airtable с целью подготовки персонализированного B2B-аутрича. Агент обогащает записи через Perplexity (веб-ресёрч) и Clay (данные о ЛПРах), затем генерирует хуки и аналитику через Claude API.

## Запуск агента

```bash
cd "ABM Reaserch Agent"
pip install -r requirements.txt

python agent.py              # интерактивный режим
python agent.py --voice      # голосовой режим (Whisper)
python agent.py --run        # пакетный запуск всех записей со статусом "To Research"
python agent.py --run --all  # обработать все записи без фильтра по статусу
```

## Загрузка аккаунтов в Airtable

```bash
# Из корня репозитория, CSV должен лежать рядом
python upload_to_airtable.py
```

Скрипт создаёт таблицу со схемой и заливает записи из `Accounts_list_clean.csv` батчами по 10.

## Переменные окружения

Создать `ABM Reaserch Agent/.env` по образцу `.env.example`:

| Переменная | Источник |
|---|---|
| `ANTHROPIC_API_KEY` | console.anthropic.com |
| `PERPLEXITY_API_KEY` | perplexity.ai/settings/api |
| `CLAY_API_KEY` | app.clay.com → Settings → API |
| `AIRTABLE_TOKEN` | airtable.com/create/tokens |

## Архитектура [KTV]

```
agent.py          ← точка входа, CLI-оркестратор
researcher.py     ← полный цикл ресёрча: вызывает Perplexity + Clay, затем Claude для анализа
perplexity_client.py  ← веб-поиск: профиль компании + intent signals
clay_client.py    ← поиск ЛПРов по домену/роли, обогащение LinkedIn
airtable_client.py    ← CRUD для таблицы ABM Research (baseId: appBajpEKe3O7RZzZ)
config.py         ← все константы и env-переменные
voice_input.py    ← запись с микрофона + транскрипция через локальный Whisper
```

**Флоу данных:** `airtable_client` читает записи со статусом `To Research` → `researcher.py` запускает параллельно `perplexity_client` и `clay_client` → Claude (`claude-sonnet-4-6`) генерирует JSON с полями `hook_1/2/3`, `tech_stack_gaps`, `focus`, `intent_signal` → `airtable_client` записывает результат и меняет статус на `Researched`.

## Airtable: ключевые поля

- **Входные:** `Name`, `Domain`, `LinkedIn URL`, `Key stakeholder`, `Region`
- **Заполняет агент:** `Hook 1/2/3`, `Tech stack gaps`, `Focus`, `Intent signal`, `Status`
- **Pipeline статусы:** `New → To Research → Researched → Brief ready → Outreach sent → Replied → Meeting booked → Closed`

## Chrome Extension

Трекер задач проекта в виде Side Panel:

```
chrome-extension/
├── manifest.json    (Manifest V3, sidePanel + storage permissions)
├── sidepanel.html/js/styles.css  ← UI с чекбоксами и прогресс-барами
├── tasks.js         ← данные задач (редактировать для обновления чеклиста)
└── background.js    ← открывает side panel по клику на иконку
```

Установка: `chrome://extensions/` → Developer mode → Load unpacked → выбрать папку `chrome-extension/`.  
Состояние чекбоксов хранится в `chrome.storage.local`.

## Важные детали

- `upload_to_airtable.py` содержит хардкоженный токен — при следующем редактировании вынести в `.env`
- Clay API endpoints (`/v1/sources/people-search`, `/v1/sources/linkedin-profile`) требуют проверки актуальности перед первым запуском
- Whisper модель по умолчанию — `small`; для лучшего качества на русском использовать `medium`
- Голосовой режим (`--voice`) требует установленного ffmpeg
