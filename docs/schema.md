# Документація схеми бази даних

База даних побудована на **PostgreSQL**. Схема призначена для обліку кіберспортивних дисциплін, організацій, гравців, командних складів, турнірів, матчів, призових місць, спонсорів та ключів авторизації.

> **Примітка:** назви таблиці/полів `orginizer`, `orginizer_id`, `orginizer_name` та значення `happeninng` у `tournament_status` збережені точно у тому вигляді, в якому вони реалізовані в базі даних.

## Діаграма сутність-зв'язок (ERD)

```mermaid
erDiagram
    game ||--o{ game_team : "has teams"
    game ||--o{ tournament : "has tournaments"
    team ||--o{ game_team : "forms roster"
    orginizer ||--o{ tournament : "organizes"
    tournament ||--o{ game_match : "contains"
    tournament ||--o{ prize : "defines"
    tournament ||--o{ sponsor : "funded by"
    tournament ||--o{ tournament_participation : "ranks"
    game_team ||--o{ team_player : "includes"
    player ||--o{ team_player : "plays in"
    game_team ||--o{ match_participant : "competes"
    game_match ||--o{ match_participant : "involves"
    game_team ||--o{ tournament_participation : "takes place"

    game {
        int game_id PK
        string game_name UK
        game_genre game_genre
    }
    team {
        int team_id PK
        string team_name UK
        country_enum country
    }
    game_team {
        int game_team_id PK
        int game_id FK
        int team_id FK
    }
    player {
        int player_id PK
        string nickname UK
        string first_name
        string last_name
        country_enum country
        date date_of_birth
    }
    team_player {
        int player_id PK, FK
        int game_team_id PK, FK
        date join_date PK
        date leave_date
        role_enum team_role
    }
    orginizer {
        int orginizer_id PK
        string orginizer_name UK
    }
    tournament {
        int tournament_id PK
        int game_id FK
        int orginizer_id FK
        string tournament_name
        timestamptz start_date
        tournament_status status
    }
    game_match {
        int game_match_id PK
        int tournament_id FK
        match_status status
        timestamptz match_date
    }
    match_participant {
        int game_match_id PK, FK
        int game_team_id PK, FK
        boolean is_winner
    }
    prize {
        int tournament_id PK, FK
        int place PK
        string prize
    }
    tournament_participation {
        int tournament_id PK, FK
        int place PK
        int game_team_id FK
    }
    sponsor {
        int sponsor_id PK
        string sponsor_name
        decimal budget
        int tournament_id FK
    }
    api_key {
        uuid api_key PK
        varchar rights
    }
```

## Користувацькі типи (ENUM)

| Тип | Дозволені значення |
|-----|-------------------|
| `country_enum` | `USA`, `China`, `Ukraine`, `Sweden`, `Brazil`, `Other` |
| `game_genre` | `FPS`, `strategy`, `RTS`, `card game`, `MOBA`, `other` |
| `match_status` | `planned`, `in progress`, `finished`, `cancelled` |
| `role_enum` | `Captain`, `Player` |
| `tournament_status` | `planned`, `in works`, `happeninng`, `done`, `cancelled` |

## Опис таблиць

### Таблиця: `game`

Призначення: Зберігає довідник кіберспортивних дисциплін (ігор).

Стовпці:

| Стовпець | Тип | Обмеження | Опис |
|----------|-----|-----------|------|
| `game_id` | INT | PRIMARY KEY, AUTOINCREMENT | Унікальний ідентифікатор гри |
| `game_name` | TEXT | UNIQUE (`uq_game_name`), NOT NULL | Назва гри |
| `game_genre` | `game_genre` | NOT NULL, DEFAULT `'other'` | Жанр гри |

Індекси:
- Автоматичний унікальний індекс на `game_id` (PK) та `game_name` (`uq_game_name`) для швидкого пошуку та запобігання дублікатам.

Зв'язки:
- Один-до-багатьох з `game_team` (одна гра може мати багато командних складів).
- Один-до-багатьох з `tournament` (по одній грі може проводитися багато турнірів).

### Таблиця: `orginizer`

Призначення: Зберігає інформацію про організаторів турнірів.

Стовпці:

| Стовпець | Тип | Обмеження | Опис |
|----------|-----|-----------|------|
| `orginizer_id` | INT | PRIMARY KEY, AUTOINCREMENT | Ідентифікатор організатора |
| `orginizer_name` | TEXT | UNIQUE (`uq_orginizer_name`), NOT NULL | Назва організатора |

Індекси:
- Автоматичний унікальний індекс на `orginizer_id` (PK) та `orginizer_name` (`uq_orginizer_name`).

Зв'язки:
- Один-до-багатьох з `tournament` (один організатор може проводити багато турнірів).

### Таблиця: `player`

Призначення: Зберігає особисті дані кіберспортсменів.

Стовпці:

| Стовпець | Тип | Обмеження | Опис |
|----------|-----|-----------|------|
| `player_id` | INT | PRIMARY KEY, AUTOINCREMENT | Ідентифікатор гравця |
| `nickname` | TEXT | UNIQUE (`uq_nickname`), NOT NULL | Ігровий нікнейм |
| `first_name` | TEXT | NOT NULL | Ім'я гравця |
| `last_name` | TEXT | NOT NULL | Прізвище гравця |
| `country` | `country_enum` | NOT NULL | Країна гравця |
| `date_of_birth` | DATE | NOT NULL | Дата народження |

Індекси:
- Автоматичний унікальний індекс на `player_id` (PK) та `nickname` (`uq_nickname`) для швидкого пошуку гравця за нікнеймом.

Зв'язки:
- Один-до-багатьох з `team_player` (гравець може виступати у різних командах у різні періоди часу).

### Таблиця: `team`

Призначення: Зберігає інформацію про кіберспортивні організації (клуби).

Стовпці:

| Стовпець | Тип | Обмеження | Опис |
|----------|-----|-----------|------|
| `team_id` | INT | PRIMARY KEY, AUTOINCREMENT | Ідентифікатор команди |
| `team_name` | TEXT | UNIQUE (`uq_team_name`), NOT NULL | Назва команди |
| `country` | `country_enum` | NOT NULL | Країна організації |

Індекси:
- Автоматичний унікальний індекс на `team_id` (PK) та `team_name` (`uq_team_name`).

Зв'язки:
- Один-до-багатьох з `game_team` (одна організація може мати окремі склади в різних іграх).

### Таблиця: `game_team`

Призначення: Представляє конкретний ігровий склад організації `team` у певній дисципліні `game`.

Стовпці:

| Стовпець | Тип | Обмеження | Опис |
|----------|-----|-----------|------|
| `game_team_id` | INT | PRIMARY KEY, AUTOINCREMENT | Ідентифікатор складу команди у грі |
| `game_id` | INT | FK -> `game.game_id` (`fk_game_id`), NOT NULL | Посилання на гру |
| `team_id` | INT | FK -> `team.team_id` (`fk_team_id`), NOT NULL | Посилання на організацію |

Індекси:
- Автоматичний унікальний індекс на `game_team_id` (PK).

Зв'язки:
- Багато-до-одного з `game` та `team`.
- Один-до-багатьох з `team_player`, `match_participant`, `tournament_participation`.

### Таблиця: `team_player`

Призначення: Зберігає поточну та історичну приналежність гравців до командних складів, включно з роллю та періодом участі.

Стовпці:

| Стовпець | Тип | Обмеження | Опис |
|----------|-----|-----------|------|
| `player_id` | INT | PK, FK -> `player.player_id` (`fk_player_id`), NOT NULL | Ідентифікатор гравця |
| `game_team_id` | INT | PK, FK -> `game_team.game_team_id` (`fk_game_team_id`), NOT NULL | Ідентифікатор складу |
| `join_date` | DATE | PK, NOT NULL | Дата вступу до складу |
| `leave_date` | DATE | NULL | Дата виходу (`NULL`, якщо гравець досі в команді) |
| `team_role` | `role_enum` | NOT NULL | Роль у команді (`Captain` / `Player`) |

Обмеження:
- Складений первинний ключ `pk_team_player`: `(player_id, game_team_id, join_date)`.
- Унікальне обмеження `uq_no_double_participation`: `(player_id, game_team_id, leave_date)`.
- Check-обмеження на рівні БД (перевірка, що `leave_date >= join_date`).

Індекси:
- Складений PK-індекс `pk_team_player` на `(player_id, game_team_id, join_date)`.
- Унікальний індекс `uq_no_double_participation` на `(player_id, game_team_id, leave_date)`.

Зв'язки:
- Реалізує зв'язок багато-до-багатьох між `player` та `game_team` із підтримкою історії переходів.

### Таблиця: `tournament`

Призначення: Зберігає основну інформацію про кіберспортивні турніри.

Стовпці:

| Стовпець | Тип | Обмеження | Опис |
|----------|-----|-----------|------|
| `tournament_id` | INT | PRIMARY KEY, AUTOINCREMENT | Ідентифікатор турніру |
| `game_id` | INT | FK -> `game.game_id` (`fk_game`), NOT NULL | Дисципліна турніру |
| `orginizer_id` | INT | FK -> `orginizer.orginizer_id` (`fk_orginizer`), NOT NULL | Організатор турніру |
| `tournament_name` | TEXT | NOT NULL | Назва турніру |
| `start_date` | TIMESTAMPTZ(6) | NOT NULL | Дата та час початку |
| `status` | `tournament_status` | NOT NULL, DEFAULT `'planned'` | Поточний статус турніру |

Індекси:
- Автоматичний унікальний індекс на `tournament_id` (PK).

Зв'язки:
- Багато-до-одного з `game` та `orginizer`.
- Один-до-багатьох з `game_match`, `prize`, `tournament_participation`, `sponsor` (для всіх застосовується `ON DELETE CASCADE`).

### Таблиця: `game_match`

Призначення: Зберігає матчі, що проводяться в межах конкретного турніру.

Стовпці:

| Стовпець | Тип | Обмеження | Опис |
|----------|-----|-----------|------|
| `game_match_id` | INT | PRIMARY KEY, AUTOINCREMENT | Ідентифікатор матчу |
| `tournament_id` | INT | FK -> `tournament.tournament_id` (`fk_tournament`), ON DELETE CASCADE, NOT NULL | Турнір, до якого належить матч |
| `status` | `match_status` | NOT NULL, DEFAULT `'planned'` | Статус матчу |
| `match_date` | TIMESTAMPTZ(6) | NOT NULL | Дата та час початку матчу |

Індекси:
- Автоматичний унікальний індекс на `game_match_id` (PK).

Зв'язки:
- Багато-до-одного з `tournament`.
- Один-до-багатьох з `match_participant`.

### Таблиця: `match_participant`

Призначення: Фіксує команди-учасниці кожного матчу та результат виступу (перемога/поразка).

Стовпці:

| Стовпець | Тип | Обмеження | Опис |
|----------|-----|-----------|------|
| `game_match_id` | INT | PK, FK -> `game_match.game_match_id` (`fk_game_match`), ON DELETE CASCADE | Ідентифікатор матчу |
| `game_team_id` | INT | PK, FK -> `game_team.game_team_id` (`fk_game_team`) | Ідентифікатор складу команди |
| `is_winner` | BOOLEAN | NULL | `true` — переможець, `false` — переможений, `NULL` — матч не завершено |

Індекси:
- Складений PK-індекс `pk_game_match_game_team` на `(game_match_id, game_team_id)`.

Зв'язки:
- Реалізує зв'язок багато-до-багатьох між `game_match` та `game_team`.

### Таблиця: `prize`

Призначення: Визначає розподіл призового фонду за підсумковими місцями у турнірі.

Стовпці:

| Стовпець | Тип | Обмеження | Опис |
|----------|-----|-----------|------|
| `tournament_id` | INT | PK, FK -> `tournament.tournament_id` (`fk_tournament_id`), ON DELETE CASCADE | Ідентифікатор турніру |
| `place` | INT | PK, NOT NULL | Позиція / місце (має бути > 0) |
| `prize` | TEXT | NOT NULL | Опис або сума призу |

Обмеження:
- Складений первинний ключ `pk`: `(tournament_id, place)`.
- Check-обмеження на рівні БД (перевірка коректності значення `place`).

Індекси:
- Складений PK-індекс `pk` на `(tournament_id, place)`.

Зв'язки:
- Багато-до-одного з `tournament`.

### Таблиця: `tournament_participation`

Призначення: Зберігає підсумкові місця команд-учасниць у турнірах.

Стовпці:

| Стовпець | Тип | Обмеження | Опис |
|----------|-----|-----------|------|
| `tournament_id` | INT | PK, FK -> `tournament.tournament_id` (`fk_tournament_id`), ON DELETE CASCADE | Ідентифікатор турніру |
| `place` | INT | PK, NOT NULL | Зайняте місце у турнірі |
| `game_team_id` | INT | FK -> `game_team.game_team_id` (`fk_game_team_id`), ON DELETE RESTRICT, NULL | Команда, яка посіла місце (`NULL`, якщо місце ще не визначено) |

Індекси:
- Складений PK-індекс `pk_tournament_participation` на `(tournament_id, place)`.

Зв'язки:
- Багато-до-одного з `tournament`.
- Багато-до-одного з `game_team` (опціональний зв'язок).

### Таблиця: `sponsor`

Призначення: Зберігає інформацію про спонсорів турнірів та їхній бюджет.

Стовпці:

| Стовпець | Тип | Обмеження | Опис |
|----------|-----|-----------|------|
| `sponsor_id` | INT | PRIMARY KEY, AUTOINCREMENT | Ідентифікатор спонсора |
| `sponsor_name` | VARCHAR(100) | NOT NULL | Назва компанії-спонсора |
| `budget` | DECIMAL(12, 2) | NULL | Сума спонсорського внеску |
| `tournament_id` | INT | FK -> `tournament.tournament_id`, ON DELETE CASCADE, NOT NULL | Турнір, який спонсорується |

Індекси:
- Автоматичний унікальний індекс на `sponsor_id` (PK).

Зв'язки:
- Багато-до-одного з `tournament` (один турнір може мати кількох спонсорів).

### Таблиця: `api_key`

Призначення: Зберігає API-ключі для авторизації та перевірки прав доступу (`x-api-key`) до ендпоінтів.

Стовпці:

| Стовпець | Тип | Обмеження | Опис |
|----------|-----|-----------|------|
| `api_key` | UUID | PRIMARY KEY, DEFAULT `gen_random_uuid()` | Унікальний API-ключ |
| `rights` | VARCHAR(40) | NOT NULL, DEFAULT `'regular'`, CHECK (`rights IN ('regular', 'admin')`) | Рівень прав доступу |

Індекси:
- Автоматичний унікальний індекс на `api_key` (PK) для швидкої перевірки ключа під час авторизації.

Зв'язки:
- Окрема службова таблиця (не має зовнішніх ключів до доменних сутностей).

## Рішення щодо дизайну

### Чому обрано цю структуру схеми
- **Розділення `team` та `game_team`**: Одна кіберспортивна організація часто виступає у кількох дисциплінах одночасно з різними складами. Винесення `game_team` дозволяє прив'язувати гравців, матчі та турніри саме до складу конкретної гри, не дублюючи назву організації.
- **Збереження історії в `team_player`**: Гравці переходять між командами та можуть повертатися в одну й ту саму команду. Використання складеного ключа `(player_id, game_team_id, join_date)` дозволяє зберігати повну історію трансферів без втрати попередніх записів.
- **Використання `ENUM`**: Для полів `country`, `game_genre`, `match_status`, `role_enum` та `tournament_status` використано PostgreSQL enum-типи, що гарантує цілісність даних на рівні СУБД і запобігає друкарським помилкам.
- **Каскадне видалення (`ON DELETE CASCADE`)**: Для залежних від турніру сутностей (`game_match`, `prize`, `tournament_participation`, `sponsor`) і `match_participant` налаштовано каскадне видалення, щоб при видаленні турніру чи матчу не залишалося осиротілих записів.

### Досягнутий рівень нормалізації
- **1NF (Перша нормальна форма)**: Усі атрибути атомарні, повторювані групи відсутні.
- **2NF (Друга нормальна форма)**: Усі неключові атрибути у таблицях зі складеними ключами (`team_player`, `match_participant`, `prize`, `tournament_participation`) функціонально залежать від усього первинного ключа, а не від його частини.
- **3NF (Третя нормальна форма)**: Усунено транзитивні залежності — дані про ігри, команди, гравців та організаторів винесені в окремі довідники, а зв'язки реалізовані виключно через зовнішні ключі.

### Зроблені компроміси
- **Сурогатний ключ `game_team_id` замість складеного `(game_id, team_id)`**: У `game_team` обрано окремий автоінкрементний ідентифікатор, щоб спростити зовнішні ключі в таблицях `team_player`, `match_participant` та `tournament_participation` і зробити JOIN-запити коротшими.
- **`tournament_participation.game_team_id` допускає `NULL`**: Дозволяє заздалегідь створити сітку місць турніру ще до визначення команд-переможців.
- **Текстове поле `prize.prize` замість числової суми**: Зберігає гнучкість для описів негрошових призів (трофеї, інвайти, мерч) разом із грошовими виплатами, але ускладнює пряму SQL-агрегацію загального призового фонду.

### Стратегія індексування
- **Первинні ключі (PK)**: Усі таблиці автоматично мають B-Tree індекси на PK (`game_id`, `player_id`, `tournament_id`, `api_key` тощо) та складені PK-індекси (`team_player`, `match_participant`, `prize`, `tournament_participation`), що пришвидшує пошук за ключем і JOIN-операції.
- **Унікальні обмеження (UNIQUE)**: Сформовано індекси на бізнес-ключі `game_name`, `orginizer_name`, `nickname`, `team_name`, що забезпечує швидкий пошук за назвою/нікнеймом та цілісність даних.
- **Запобігання дублюванню участі**: Унікальний індекс `uq_no_double_participation` на `team_player (player_id, game_team_id, leave_date)` захищає від помилкового дублювання записів про участь гравця в одному складі.
