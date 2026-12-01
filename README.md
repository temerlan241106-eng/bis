# Gym Booking

| | |
|---|---|
| **Lecture time** | Tuesday 17:00–20:00 |
| **Group number and name** | **TODO: add group number and name** |
| **Team number** | 16 |
| **Project name** | Gym Booking |

## Team

| Student ID | GitHub username | Contribution |
|---|---|---|
| 22B031319 | [kosa999](https://github.com/kosa999) | Online database (SQLite → Turso), deployment on PythonAnywhere, site design, backend, profiles (photos, frames, banners), achievements, friends, chat, duels, 3 languages, light/dark theme, client statistics |
| 25B031337 | TODO | TODO |
| 23B031427 | TODO | TODO |
| 25B030027 | TODO | TODO |
| 24B031888 | TODO | TODO |

## What the system does

Gym Booking is a website for the KBTU university gym (the interface calls it **FitnessIT**).

- **Students** register with a `@kbtu.kz` email (confirmed by a 6-digit code), see the class schedule with
  filters, book a place in a class and cancel it. The site never accepts a booking for a full, started,
  cancelled or overlapping class.
- **Trainers** see who booked each of their classes.
- **The admin** creates and cancels classes and sees the bookings in all classes and the gym statistics.
- To keep students coming there is a game layer: XP, levels, achievements, a daily chest, profile frames and
  banners, a leaderboard, friends, chat and weekly duels. **Premium** (demo payment, no real money) removes the
  Free limit of 3 bookings a week and adds extra features.
- The whole interface is in **Russian, Kazakh and English**, with a dark and a light theme.
- Data is stored in SQLite: a local file for development, the **Turso** cloud database on the live site
  (PythonAnywhere).

Project documents: aim, objectives, competitor analysis and SWOT are in [docs/project.md](docs/project.md);
diagrams are in [docs/diagrams.md](docs/diagrams.md).

## How to run

You need **Python 3.10+** and **Git**. No accounts or keys are needed to run it locally.

1. Get the code:
   ```bash
   git clone https://github.com/temerlan241106-eng/bis.git
   cd bis
   ```
2. *(Optional)* Choose the password for the demo accounts: copy `.env.example` to `.env` and set
   `DEMO_PASSWORD=`. If you skip this, a random password is generated and printed in the console.
3. Start the site:
   - **Windows:** double-click `start.bat` (or run `py run.py`)
   - **macOS / Linux:** `./start.command` (or `python3 run.py`)

   `run.py` installs the dependencies from `requirements.txt`, creates `.env` with a random `SECRET_KEY`
   if there is none, creates the local database `instance/fitnessit.db` with demo data, and opens
   http://127.0.0.1:5000 in the browser.
4. Log in with a demo account. The password is your `DEMO_PASSWORD`, or the one printed in the console on
   the first start:

   | Role | Email |
   |---|---|
   | Admin | `admin@kbtu.kz` |
   | Student (Free) | `client@kbtu.kz` |
   | Trainers | `trainer@kbtu.kz`, `trainer2@kbtu.kz` … `trainer7@kbtu.kz` |

5. *(Optional)* Add demo students with a booking history, friends, chat messages and a duel:
   ```bash
   python seed/demo_data.py
   ```
   This adds `aigerim.seitova@kbtu.kz` (with Premium), `madiyar.erzhanov@kbtu.kz`, `aliya.nurpeisova@kbtu.kz`,
   `timur.bekov@kbtu.kz`, `dana.kim@kbtu.kz` and `arsen.zhumabekov@kbtu.kz`. Their password is also
   `DEMO_PASSWORD`; if it is empty, this command prints its own random password.
6. Run the tests:
   ```bash
   pip install -r requirements-dev.txt
   python -m pytest -q
   ```

Without email settings the confirmation code is printed in the console instead of being sent.
Cloud database, Gmail and hosting on PythonAnywhere: step by step in [DEPLOY.md](DEPLOY.md).
Working on the project as a team: [CONTRIBUTING.md](CONTRIBUTING.md).

## Status of the demo components

| Component | Status | Where |
|---|---|---|
| 5+ functions | ✅ Done (9 main functions) | see the list below |
| Multi-language | ✅ Done (Russian, Kazakh, English) | [`src/i18n.py`](src/i18n.py), [`src/translations.py`](src/translations.py) |
| Search | ✅ Done (people search + schedule filters) | [`src/social.py#L188`](src/social.py#L188), [`src/schedule.py#L47`](src/schedule.py#L47) |
| Admin panel | ✅ Done | [`src/staff.py#L61`](src/staff.py#L61) |

### 5+ functions

1. **Registration with an email code:** only `@kbtu.kz`; the account is created only after the right code —
   [`src/auth.py#L180`](src/auth.py#L180) (form), [`src/auth.py#L213`](src/auth.py#L213) (code).
2. **Schedule with filters:** by class type, trainer, hall, day and "only with free places" —
   [`src/schedule.py#L47`](src/schedule.py#L47).
3. **Booking and cancelling:** 6 checks in one transaction (class active, not started, not booked twice,
   no time overlap, free places, Free limit) — [`src/booking.py#L21`](src/booking.py#L21); cancel at least
   2 hours before the start — [`src/booking.py#L86`](src/booking.py#L86); "My bookings" page —
   [`src/schedule.py#L173`](src/schedule.py#L173).
4. **Profile and game layer:** XP, levels, achievements, weekly quests, profile photo and style —
   [`src/userpage.py#L331`](src/userpage.py#L331); daily chest — [`src/game.py#L209`](src/game.py#L209).
5. **Leaderboard** — [`src/userpage.py#L312`](src/userpage.py#L312).
6. **Friends, chat and weekly duels** — [`src/social.py#L84`](src/social.py#L84),
   [`src/social.py#L350`](src/social.py#L350), [`src/social.py#L270`](src/social.py#L270).
7. **Premium with demo payment** (card or Kaspi QR; the card number is never stored) —
   [`src/premium.py#L96`](src/premium.py#L96).
8. **Personal statistics** (heatmap, charts, records; Premium) — [`src/insights.py#L94`](src/insights.py#L94).
9. **Trainer page:** who booked each class — [`src/staff.py#L53`](src/staff.py#L53).

### Multi-language

- Three languages: `LANGS` in [`src/i18n.py#L15`](src/i18n.py#L15). The switcher 🌐 is in the header
  ([`src/templates/_macros.html#L38`](src/templates/_macros.html#L38)) and calls `/lang/<code>`
  ([`src/i18n.py#L79`](src/i18n.py#L79)); the choice is saved in the account.
- Language order: the choice in this session → the language saved in the account → the browser language
  ([`src/i18n.py#L21`](src/i18n.py#L21)).
- 663 interface texts with English and Kazakh translations in [`src/translations.py`](src/translations.py).
- Tests: every text has both translations ([`tests/test_i18n.py#L59`](tests/test_i18n.py#L59)) and every page
  opens in every language for every role ([`tests/test_i18n.py#L122`](tests/test_i18n.py#L122)).

### Search

- **People search** by name or `@handle`, case-insensitive, also in Cyrillic: `/friends/search`
  ([`src/social.py#L188`](src/social.py#L188), matching in [`src/social.py#L78`](src/social.py#L78)).
  Results appear while you type ([`src/static/app.js#L491`](src/static/app.js#L491)); the search box is in
  [`src/templates/friends.html#L19`](src/templates/friends.html#L19).
  Test: [`tests/test_social.py#L89`](tests/test_social.py#L89).
- **Schedule filters** by type, trainer, hall, day and free places
  ([`src/schedule.py#L47`](src/schedule.py#L47), form in
  [`src/templates/schedule.html#L27`](src/templates/schedule.html#L27)).
  Tests: [`tests/test_app.py#L86`](tests/test_app.py#L86), [`tests/test_app.py#L93`](tests/test_app.py#L93).

### Admin panel

- `/admin`: all classes by day with the list of booked students — [`src/staff.py#L61`](src/staff.py#L61).
- Create a class (type, trainer, hall, time, capacity); a trainer or a hall cannot be in two classes at the
  same time — [`src/staff.py#L76`](src/staff.py#L76).
- Cancel a class — [`src/staff.py#L127`](src/staff.py#L127).
- Gym statistics (students, trainers, active classes, bookings, Premium users, demo revenue) on the admin
  profile —
  [`src/userpage.py#L227`](src/userpage.py#L227).
- Only the admin can open it, even with a direct link (others get 403): `roles_required` in
  [`src/roles.py#L6`](src/roles.py#L6). Tests: [`tests/test_app.py#L69`](tests/test_app.py#L69),
  [`tests/test_app.py#L200`](tests/test_app.py#L200).

## Project structure

```
src/                     the application (Flask)
  app.py                 app setup, config, time zone, error pages
  auth.py                registration with email code, login, logout
  schedule.py            schedule, filters, book / cancel routes, "My bookings"
  booking.py             booking rules (6 checks in one transaction)
  catalog.py             class types, halls, trainers' skills, schedule that extends itself every day
  staff.py               trainer page and admin panel
  roles.py               access by role
  userpage.py, game.py   profile, XP, levels, achievements, cosmetics, chest, leaderboard, profile photo
  social.py              friends, people search, public profiles, chat, duels
  premium.py, plans.py   Free / Premium plans and the demo payment
  insights.py            personal statistics (Premium)
  i18n.py, translations.py   3 languages
  mailer.py              emails through Gmail SMTP
  db.py, turso.py        schema, migrations, local SQLite or Turso cloud client
  schema.sql             the schema as plain SQL (for reading; the app uses db.py)
  templates/, static/    HTML templates, CSS, JavaScript
seed/                    demo data
  seed.py                admin, trainers, test student, halls, class types, first week of classes
  demo_data.py           demo students with history, friends, chat messages and a duel
tests/                   pytest tests (run on GitHub Actions on every push)
docs/                    project document, diagrams, requirements, demo script
run.py, start.bat, start.command   start the site locally
turso_tool.py            cloud database tools: check, push, pull (backup), delete-user
pythonanywhere_wsgi.py   WSGI file for PythonAnywhere
.env.example             all settings with comments (copy to .env)
```

## Documentation

| File | Contents |
|---|---|
| [docs/project.md](docs/project.md) | Aim, objectives, competitor analysis, SWOT, use-case and ER diagrams |
| [docs/diagrams.md](docs/diagrams.md) | Use case, ER, architecture, booking and cancellation flows |
| [docs/requirements.md](docs/requirements.md) | Functional requirements with the code and tests for each (in Russian) |
| [docs/demo.md](docs/demo.md) | Demo script: student → trainer → admin (in Russian) |
| [AI_USAGE.md](AI_USAGE.md) | Which AI tools we used and what we checked |
| [DEPLOY.md](DEPLOY.md) | Turso, Gmail and PythonAnywhere setup (in Russian) |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How the team works on the code (in Russian) |

## Features in detail

### Game layer
- **XP:** 10 for an attended class (15 with Premium), +5 for a new kind of class, +15 for an achievement,
  +30 for a week with 3 classes, +10 for a week with a class before 10:00, plus bonuses: chests, +20 for
  confirming the email, +50 for buying Premium for a month or longer (table `bonus_xp`).
- **Levels (8):** from "Rookie" (0 XP) to "Gym legend" (850 XP), with fireworks on a new level.
- **Leagues in the leaderboard:** Bronze → Silver (150) → Gold (400) → Diamond (700); podium for the top 3.
- **Daily chest:** 5–15 XP, rare 20–30 (25%), legendary 50–75 (5%). Free: 1 a day; Premium: 2 golden chests
  with a 10% legendary chance.
- **Cosmetics:** avatar frames, profile banners, name effects and titles unlock with levels, streaks,
  achievements or Premium. Premium cosmetics are removed automatically when Premium ends.
- **Weekly duel:** challenge a friend to attend more classes by Sunday. The winner gets +40 XP, a draw +15 each.
- **Header:** level, XP bar, week streak, chest. Weekly quests and 12 achievements on the profile.

### Free and Premium
- **Free:** 3 bookings a week (counted by the week of the class).
- **Premium:** no limit, x1.5 XP, 2 golden chests, streak freeze (2 missed weeks a month don't reset the
  streak), personal statistics, animated cosmetics, golden chat messages, a crown in the leaderboard.
  The list is `PERKS` in [`src/plans.py`](src/plans.py).
- Terms: 1 day (290 ₸), 1 month (2 990 ₸), 3 months (7 990 ₸), 12 months (24 990 ₸). A renewal is added to
  the current term. The +50 XP bonus is given only for a month or longer, so the 1-day plan can't be used to
  farm XP.
- The payment is a **demo**: the card format is checked (Luhn, expiry date, CVC), no money is charged, and
  only the last 4 digits are saved. Test cards: `4242 4242 4242 4242` (success), `4000 0000 0000 0002`
  (declined).

### Friends and chat
- Find people by name or `@handle`, add them from the leaderboard or their profile; a request must be accepted.
- The schedule shows which friends are going to a class; the friends page shows their workouts this week.
- Messages only between friends. Free PythonAnywhere has no WebSockets, so the chat checks for new messages
  every few seconds, and more slowly when the tab is hidden.

### Email confirmation
Registration has two steps: the form, then a 6-digit code sent to the `@kbtu.kz` address. **The account is
created only after the right code is entered.** Until then the sign-up waits in the `signup_codes` table:
the password is stored as a hash and the code as an HMAC hash. A code lives 15 minutes, allows 5 attempts and
can be re-sent once every 2 minutes. Old accounts that were never confirmed also get a code when they log in.
Demo accounts are already confirmed. Gmail setup: [DEPLOY.md](DEPLOY.md), step 2.

### Security
`SECRET_KEY` and all keys only in `.env` (never in the repository) · CSRF tokens on every form ·
HttpOnly + SameSite cookies · 5 login attempts a minute and 10 registrations an hour per IP ·
only `@kbtu.kz` emails · SQL only with parameters · passwords stored as hashes · demo account passwords come
from `DEMO_PASSWORD` in `.env`.

### Theme and time
Dark theme by default, light theme with the ☀/🌙 switch in the header (saved in the browser). Animations
respect the system "reduce motion" setting. The schedule runs on Almaty time (UTC+5): the PythonAnywhere
server uses UTC, so `src/app.py` sets the time zone of the process (`APP_TZ`, default UTC+5).
