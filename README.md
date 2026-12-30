# ChatFlowsAI Web

Мобильный веб-интерфейс для OpenAI Responses API-совместимых шлюзов.

## Уже реализовано
- Настройки Base URL, API Key, Model ID и reasoning effort.
- Чат с контекстом последних сообщений.
- Фоновый режим Responses API: POST /responses с background=true и GET /responses/{id}.
- Разбор ответов в формате <file path="...">...</file> и скачивание файлов.
- Упаковка Android-проектов в ZIP.
- GitHub Actions workflow для сборки проекта из каталога android-project.

## Важно про HTTP 524
Фоновый режим уменьшает время ожидания начального запроса, но работает только если API-шлюз поддерживает background=true и GET /responses/{id}. Если сам шлюз или Cloudflare возвращает 524, приложение не может гарантированно устранить ошибку. Нужен поддерживаемый шлюзом фоновый режим или другой API-маршрут.

## Развёртывание на PythonAnywhere
1. Создай Flask web app на Python 3.10+.
2. Клонируй этот репозиторий в /home/meysic/chat (или используй свой фактический путь).
3. В Bash-консоли выполни: pip install --user -r /home/meysic/chat/requirements.txt
4. В WSGI-конфигурации PythonAnywhere добавь путь /home/meysic/chat в sys.path и импортируй app из app.py как application.
5. Нажми Reload в панели Web.

## Формат файлов
Попроси модель вернуть файлы в тегах:
<file path="index.html">
содержимое файла
</file>

## Настоящий APK
ZIP Android-проекта — это исходники, не готовый APK. Workflow .github/workflows/android-build.yml собирает проект, когда он помещён в каталог android-project и запущен GitHub Actions. Сам веб-интерфейс пока не загружает проект в GitHub автоматически.
