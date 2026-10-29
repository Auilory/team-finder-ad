# TeamFinder (Вариант 1)

Веб-платформа для поиска единомышленников и формирования команд для pet-проектов и хакатонов. Пользователи могут публиковать свои проекты, откликаться на участие в проектах других авторов, добавлять интересные проекты в избранное и находить участников с помощью фильтров.

## Стек технологий

- **Python** 3.10+
- **Django** 5.2
- **PostgreSQL** 16 (Docker Compose)
- **Pillow** (автоматическая генерация аватарок пользователей)
- **python-decouple** (работа с переменными окружения)

---

## Установка и запуск проекта

### 1. Виртуальное окружение и зависимости

Создайте и активируйте виртуальное окружение в корне проекта:

```bash
python -m venv venv
```

- **Windows (PowerShell):**
  ```powershell
  venv\Scripts\Activate.ps1
  ```
- **Windows (cmd):**
  ```cmd
  venv\Scripts\activate
  ```
- **Linux / macOS:**
  ```bash
  source venv/bin/activate
  ```

Установите зависимости:

```bash
pip install -r requirements.txt
```

### 2. Настройка переменных окружения (`.env`)

Скопируйте шаблон `.env_example` в `.env`:

```bash
cp .env_example .env
```

Пример заполненного файла `.env`:

```env
DJANGO_SECRET_KEY=django-insecure-team-finder-var1-secret-key
DJANGO_DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

POSTGRES_DB=team_finder
POSTGRES_USER=team_finder
POSTGRES_PASSWORD=team_finder
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

| Переменная | Описание |
|---|---|
| `DJANGO_SECRET_KEY` | Секретный ключ Django |
| `DJANGO_DEBUG` | Режим отладки (`True` для локальной разработки) |
| `ALLOWED_HOSTS` | Разрешённые хосты через запятую (`localhost,127.0.0.1`) |
| `POSTGRES_DB` | Имя базы данных PostgreSQL |
| `POSTGRES_USER` | Пользователь PostgreSQL |
| `POSTGRES_PASSWORD` | Пароль пользователя PostgreSQL |
| `POSTGRES_HOST` | Хост базы данных (`localhost`) |
| `POSTGRES_PORT` | Порт подключения к PostgreSQL (`5432` в соответствии с `docker-compose.yml`) |

### 3. Запуск базы данных PostgreSQL

Запустите контейнер с базой данных через Docker Compose:

```bash
docker compose up -d
```

Для остановки контейнера используйте:

```bash
docker compose down
```

### 4. Миграции и тестовые данные

Примените миграции базы данных:

```bash
python manage.py migrate
```

Загрузите начальные демонстрационные данные с помощью кастомной management-команды:

```bash
python manage.py seed_data
```

Команда создаст пользователей с автоматически сгенерированными аватарками, проекты с разными статусами (`open` / `closed`), участников проектов и списки избранного.

### 5. Запуск сервера разработки

```bash
python manage.py runserver
```

После запуска приложение будет доступно по адресу [http://localhost:8000](http://localhost:8000).

---

## Инструкция для ревьюера

### Тестовые учётные записи (после выполнения `python manage.py seed_data`)

- **Тестовый пользователь:**
  - Email: `maria@yandex.ru`
  - Пароль: `password`
- **Администратор (суперпользователь):**
  - Email: `admin@teamfinder.ru`
  - Пароль: `admin12345`
  - Админ-панель: [http://localhost:8000/admin/](http://localhost:8000/admin/)
- **Дополнительные пользователи** (пароль у всех: `password123`):
  - `alexey@yandex.ru`
  - `dmitry@yandex.ru`
  - `elena@yandex.ru`
  - `ivan@yandex.ru`

### Основные страницы и функциональность (Вариант 1)

- `/` — редирект на список проектов (`/projects/list/`).
- `/project/list/` и `/projects/list/` — список актуальных проектов (сортировка от новых к старым, пагинация по 12 карточек, добавление в избранное).
- `/projects/favorites/` — страница избранных проектов текущего пользователя.
- `/projects/<project_id>/` — детальная страница проекта (участие в проекте, добавление в избранное, редактирование и завершение проекта для автора).
- `/projects/create-project/` и `/projects/<project_id>/edit/` — создание и редактирование проекта (с валидацией ссылки на `github.com`).
- `/users/list/` — список участников платформы с пагинацией по 12 карточек и фильтрацией по параметру `?filter=`:
  - `owners-of-favorite-projects` — авторы избранных проектов;
  - `owners-of-participating-projects` — авторы проектов, в которых я участвую;
  - `interested-in-my-projects` — пользователи, которым нравятся мои проекты;
  - `participants-of-my-projects` — участники моих проектов.
- `/users/<user_id>/` — профиль пользователя и список созданных им проектов.
- `/users/edit-profile/` (`/users/edit_profile/`) — редактирование профиля с валидацией и нормализацией телефона (`8XXXXXXXXXX` / `+7XXXXXXXXXX` к виду `+7XXXXXXXXXX`) и проверкой домена `github.com`.
- `/users/change_password/` (`/users/change-password/`) — смена пароля с сохранением текущей сессии.
- `/users/register/`, `/users/login/`, `/users/logout/` — регистрация (с автогенерацией аватарки и автоматическим входом), вход по email и выход.

### Запуск автотестов

```bash
python manage.py test
```

---

## Автор
- **Email:** ArKill-25@yandex.ru
- **GitHub:** https://github.com/Auilory
