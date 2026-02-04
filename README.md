# Tribonian Tests

Программа для генерации саммари содержимого папки с использованием LLM.

## Установка

```bash
pip install -r app/requirements.txt
```

## Настройка

Скопируйте `.env.example` в `.env` и укажите API ключ:

```
OPENROUTER_API_KEY=your_key_here
```

## Использование

```bash
python main.py [путь_к_папке] [провайдер]
```

По умолчанию используется папка `data/` и провайдер `openrouter`.

## Провайдеры

Провайдеры находятся в `app/providers/`. Для добавления нового провайдера создайте файл с классом, наследующим `BaseProvider`.
