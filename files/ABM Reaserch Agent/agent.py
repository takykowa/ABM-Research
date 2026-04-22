"""
ABM Research Agent
Запуск: python agent.py
Голосовой режим: python agent.py --voice
"""

import argparse
import sys
import airtable_client
import researcher
from voice_input import listen


def run_research(companies: list[dict], verbose: bool = True) -> None:
    """Запускает ресёрч по списку компаний и сохраняет результаты в Airtable."""
    total = len(companies)
    if total == 0:
        print("Нет компаний для обработки.")
        return

    print(f"\nНайдено {total} компаний для ресёрча.\n{'='*50}")

    for i, record in enumerate(companies, 1):
        company = airtable_client.extract_company_info(record)
        name = company["name"] or f"Record {company['record_id']}"

        if not company["domain"] and not company["name"]:
            print(f"[{i}/{total}] Пропускаю — нет названия и домена")
            continue

        print(f"\n[{i}/{total}] {name}")

        try:
            fields = researcher.research_company(company)
            airtable_client.update_record(company["record_id"], fields)
            print(f"[{i}/{total}] {name} — ГОТОВО ✓")

            if verbose:
                print(f"  Hook 1: {fields.get('Hook 1', '')[:80]}...")
                print(f"  Intent: {fields.get('Intent signal', '')}")

        except Exception as e:
            print(f"[{i}/{total}] {name} — ОШИБКА: {e}")
            airtable_client.update_record(company["record_id"], {"Status": "Error"})

    print(f"\n{'='*50}\nРесёрч завершён.")


def interactive_mode() -> None:
    """Интерактивный режим: голосовые или текстовые команды."""
    print("\nABM Research Agent запущен.")
    print("Команды: 'старт' — запустить ресёрч, 'список' — показать очередь, 'выход' — завершить\n")

    while True:
        try:
            command = input("Команда > ").strip().lower()
        except KeyboardInterrupt:
            print("\nЗавершение.")
            break

        if command in ("выход", "exit", "quit", "стоп"):
            break
        elif command in ("старт", "start", "run"):
            companies = airtable_client.get_companies_to_research()
            run_research(companies)
        elif command in ("список", "list", "queue"):
            companies = airtable_client.get_companies_to_research()
            if companies:
                print(f"\nОчередь ({len(companies)} компаний):")
                for r in companies:
                    info = airtable_client.extract_company_info(r)
                    print(f"  - {info['name']} ({info['domain']})")
            else:
                print("Очередь пуста.")
        elif command in ("все", "all"):
            companies = airtable_client.get_all_companies()
            run_research(companies)
        else:
            print("Неизвестная команда. Попробуйте: старт, список, все, выход")


def voice_mode() -> None:
    """Голосовой режим управления агентом через Whisper."""
    print("\nGBM Research Agent [Голосовой режим]")
    print("Скажите команду после приглашения. 'стоп' для выхода.\n")

    while True:
        print("\nГоворите...")
        command = listen(mode="auto", language="ru").lower()
        print(f"Команда: {command}")

        if any(w in command for w in ["стоп", "выход", "завершить", "хватит"]):
            print("Завершение.")
            break
        elif any(w in command for w in ["старт", "начать", "запустить", "исследовать"]):
            companies = airtable_client.get_companies_to_research()
            run_research(companies)
        elif any(w in command for w in ["список", "очередь", "сколько"]):
            companies = airtable_client.get_companies_to_research()
            print(f"В очереди {len(companies)} компаний.")
            for r in companies:
                info = airtable_client.extract_company_info(r)
                print(f"  - {info['name']}")
        else:
            print("Не понял команду. Попробуйте: 'старт', 'список', 'стоп'")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ABM Research Agent")
    parser.add_argument("--voice", action="store_true", help="Голосовой режим")
    parser.add_argument("--run", action="store_true", help="Сразу запустить ресёрч без интерактива")
    parser.add_argument("--all", action="store_true", help="Обработать все записи, не только 'To Research'")
    args = parser.parse_args()

    if args.run:
        companies = airtable_client.get_all_companies() if args.all else airtable_client.get_companies_to_research()
        run_research(companies)
    elif args.voice:
        voice_mode()
    else:
        interactive_mode()
