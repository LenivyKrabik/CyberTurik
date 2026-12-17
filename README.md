# CyberTurik

CyberTurik - це система менеджменту кібертунірів, їх проведення.

**Комадна (ІМ-51)**:
_Вітер Захар_,
_Драшпуль Олексадр_,
_Колодій Олексаднр_

## Технологічний стек

- Мова програмування: **Python 3.14**
- Бібліотека для роботи з бд: **SQLAlchemy**
- Фреймворк тестування: **pytest**

## Setup

1. Клонуйте репозиторій
   `git clone https://github.com/LenivyKrabik/CyberTurik.git`
2. Збудуйте докер контейнери
   `docker-compose up -d`

## Start up

### Запуск додатку

В папці проекту прописати `docker compose start`. Проте він повинен сам запуститися разо з системою, якщо з докером все гаразд.

### Запуск тестів

Всі тести:
В папці проекту зпустити команду:

```
pytest
```

Конкретний тест:

```
pytest -k "назва тесту або його частина"
```

## Архітектура проекту

### Організація каталогів

```
CyberTurik/
├── .dockerignore
├── .gitignore
├── .env
├── CONTRIBUTIONS.md           # Заслуги всіх членів команди
├── docker-compose.yaml
├── Dockerfile
├── pytest.ini                 # Конфіг для pytest
├── README.md                  # Основна документація [Ви тут]
├── requirements.txt           # Залежності для коду (для докера)
│
├── docs/                      # Додаткова документація
│   ├── schema.md              # Пояснення схеми бази даних
│   ├── spec.md                # Пояснення ендпоінтів та їх своєрідна документація
│   └── queries.md             # Пояснення складних запитів
│
├── migrations/                # Міграції бази даних
│   └── ...
│
├── src/                       # Вихідний код
│   ├── dbService.py           # Файл для контролю зв'язку з СУБД
│   ├── main.py                # Головний файл
│   ├── models/                # Моделі ORM
│   │   ├── __init__.py
│   │   ├── ApiKey.py
│   │   └── ...
│   │
│   ├── repositories/          # Шар доступу до даних
│   │   ├── __init__.py
│   │   ├── api_key.py
│   │   └── ...
│   │
│   │
│   ├── routes/              # Оголошення шляхів
│   │   ├── analitics.py
│   │   ├── games.py
│   │   └── ...
│   │
│   ├── services/              # Хендлери ендпоінтів / бізнес-логіка
│   │   ├── __init__.py
│   │   ├── games_service.py
│   │   └── ...
│   │
│   └── ...
│
└── test/                           # Тестові файли
    ├── conftest.py                 # Ініціалізація тестового середовища
    ├── create_test_entries.py      # Набір функцій для створення тестових об'єктів
    ├── mock_data.py                # Дані для тестів
    ├── orm_obj_to_dict.py          # Функції перетворення orm об'єктів в словники
    └── integration/                # Тести
        ├── test_order_creation.py
        ├── test_user_updates.py
        └── ...

```

### Використані технології (бібліотеки)

- FastAPI - імпелентація RestAPI з роутингом
- SQAlchemy - ORM, комунікація з СУБД
- pytest - бібліотека для тестування

## Приклади API/використання

### Пошук гравців з України:

Запит:

```
GET http://CyberTurik/players/?country=Ukraine
```

Відповідь:

```JSON
{
    "players" : [
        {
            "player_id" : 1,
            "nickname" : "S1mple"
        },
        {
            "player_id" : 2,
            "nickname" : "D1mple"
        }
    ]
}
```

### Відслідковування нової гри:

Запит:

```
GET http://CyberTurik/games/new
Content-Type: application/json
x-api-key: 56e3eac6-6969-6767-0420-58c1b52d2f05
{
    "game_name" : "Balatro",
    "game_ganre" : "card game"
}
```

Відповідь:

```JSON
{
    "game_id" : 67,
    "game_name" : "Balatro",
    "game_genre" : "card game"
}
```

### Створення нового турніру:

Запит:

```
POST http://CyberTurik/tournaments/new
Content-Type: application/json
x-api-key: 56e3eac6-6969-6767-0420-58c1b52d2f05

{
  "game_id": 67,
  "orginizer_id": 1,
  "tournament_name": "CyberTurik Balatro Cup 2026",
  "start_date": "2026-12-20T18:00:00Z",
  "status": "planned"
}
```

Відповідь:

```JSON
{
  "tournament_id": 12,
  "game_id": 67,
  "orginizer_id": 1,
  "tournament_name": "CyberTurik Balatro Cup 2026",
  "start_date": "2026-12-20T18:00:00Z",
  "status": "planned"
}
```
