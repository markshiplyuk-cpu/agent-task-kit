![Agent Task Kit](docs/assets/header.svg)

**Готовые роли:** [координатор](agents/akt-project-coordinator/), [монтажник](agents/akt-video-editor/), [разработчик](agents/akt-software-engineer/), [независимый QA](agents/akt-quality-reviewer/).
[Схемы управления и таблица ответственности](docs/architecture.md) • [Пошаговое подключение Codex](docs/codex-setup.md) • [Презентация продукта (PDF)](docs/Agent-Task-Kit-Presentation-RU.pdf)

# Agent Task Kit — задания ИИ-агентам

Локальный инструмент постановки задач, который превращает согласованное ТЗ в поэтапные задания и проверяемые контрольные точки. Подходит для Codex и других агентов: не требует доступа к API и не запускает платные модели.

1. Координатор фиксирует цель, ограничения, зависимости и критерии приёмки.
2. Исполнитель получает только доступный этап и список файлов, которые должен создать.
3. Независимый проверяющий проверяет фактические результаты; для каждого критерия ставит true/false и записывает основание.
4. Координатор регистрирует проверку. CLI фиксирует хеши файлов и закрывает следующий этап, если предыдущий не принят или изменён.
5. Если контракт изменился, старые проверки не считаются действительными.

Команды:
```sh
python agent_task.py --contract examples/software-contract.json --workspace . validate
python agent_task.py --contract examples/software-contract.json --workspace . status
python agent_task.py --contract examples/software-contract.json --workspace . prompt spec --role worker
python agent_task.py --contract examples/software-contract.json --workspace . prompt spec --role reviewer
python -m unittest discover -s tests -v
```

После независимой проверки сохраняется JSON-отчёт. Формат и команда record приведены в английском README. В примерах нет личных видео, данных организации или чужих файлов. Программа не подтверждает личность проверяющего и не проверяет субъективное качество автоматически; она контролирует полноту, последовательность и неизменность результатов. Статус принятия не заменяет доказательство качества.

