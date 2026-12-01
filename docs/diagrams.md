# Diagrams

The main diagrams are images in [`img/`](img/). The booking and cancellation flows below are written in
Mermaid, so GitHub draws them from text and they are easy to keep in sync with the code.

## Use case

![Use-case diagram](img/use-case-diagram.png)

Actors: **Student** (role `client`), **Trainer**, **Admin** (all three are website users with different roles)
and **Email service** (Gmail, external system that sends the confirmation code).

| Actor | Use cases | Code |
|---|---|---|
| Student | Register and confirm email; view schedule and use filters; book a class; cancel a booking; see my bookings; profile (level, achievements, chest); change profile style and photo; buy Premium (demo payment); search and add friends; chat with friends; challenge a friend to a duel; see my statistics and leaderboard | `src/auth.py`, `src/schedule.py`, `src/booking.py`, `src/userpage.py`, `src/game.py`, `src/premium.py`, `src/social.py`, `src/insights.py` |
| Trainer | Log in / log out; switch language and theme; see who booked my classes | `src/staff.py` (`/trainer`) |
| Admin | Log in / log out; switch language and theme; create a class; cancel a class; see bookings in all classes; see gym statistics | `src/staff.py` (`/admin`), `admin_stats()` in `src/userpage.py` (shown on `/profile`) |
| Email service | Sends the 6-digit code during registration | `src/mailer.py` |

## ER diagram

![ER diagram](img/er-diagram.png)

12 tables, defined in `SCHEMA` in [`src/db.py`](../src/db.py) (a plain-text copy is in [`src/schema.sql`](../src/schema.sql)):

| Table | Purpose | Links |
|---|---|---|
| `users` | Accounts of students, trainers and admins (`role`), profile style, language, handle | — |
| `class_types` | Kinds of classes: yoga, boxing, HIIT… with duration and default capacity | — |
| `halls` | Gym rooms | — |
| `slots` | One class at a given time | `class_type_id` → `class_types`, `trainer_id` → `users`, `hall_id` → `halls` |
| `bookings` | A student's place in a class; `UNIQUE(user_id, slot_id)` | `user_id` → `users`, `slot_id` → `slots` |
| `subscriptions` | Premium periods (demo payment, only the last 4 card digits are stored) | `user_id` → `users` |
| `bonus_xp` | Extra XP: chests, email confirmation, Premium bonus, duels | `user_id` → `users` |
| `friendships` | Friend requests and friends | `requester_id`, `addressee_id` → `users` |
| `messages` | Chat messages between friends | `sender_id`, `recipient_id` → `users` |
| `duels` | Weekly duels between friends | `challenger_id`, `opponent_id` → `users` |
| `avatars` | Profile photo (one per user) | `user_id` → `users` (primary key) |
| `signup_codes` | A sign-up waiting for the email code; the row in `users` is created only after the code is confirmed | — |

Foreign keys are enforced with `PRAGMA foreign_keys = ON`.

## Architecture

![Architecture diagram](img/architecture-diagram.png)

- **Browser:** Jinja HTML pages, `src/static/style.css` (dark and light theme), `src/static/app.js`
  (animations, live friend search, chat updates, chest, payment form).
- **Flask app on PythonAnywhere:** the modules in `src/`. Locally it runs with `python run.py`
  and a SQLite file `instance/fitnessit.db` instead of Turso.
- **Turso:** SQLite-compatible cloud database, reached over HTTPS by `src/turso.py`.
- **Gmail SMTP:** sends the confirmation code (`src/mailer.py`).
- **GitHub:** code and pull requests; GitHub Actions runs the tests on every push
  (`.github/workflows/tests.yml`).

## Booking a class

All six checks and the insert run in one transaction (`BEGIN IMMEDIATE`) in `book()` in
[`src/booking.py`](../src/booking.py). Any failed check rolls the transaction back.

```mermaid
flowchart TD
  S([Student presses Book]) --> R{Role is client?}
  R -- no --> E403[403 Forbidden]
  R -- yes --> TX[BEGIN IMMEDIATE]
  TX --> C1{1. Class exists and is active?}
  C1 -- no --> ERR[ROLLBACK + message]
  C1 -- yes --> C2{2. Not started yet?}
  C2 -- no --> ERR
  C2 -- yes --> C3{3. No active booking for this class?}
  C3 -- no --> ERR
  C3 -- yes --> C4{4. No time overlap with my other bookings?}
  C4 -- no --> ERR
  C4 -- yes --> C5{5. Free places left?}
  C5 -- no --> ERR
  C5 -- yes --> C6{6. Premium, or under the Free limit of 3 per week?}
  C6 -- no --> ERR
  C6 -- yes --> OK[INSERT booking + COMMIT]
```

## Cancelling a booking

`cancel()` in [`src/booking.py`](../src/booking.py).

```mermaid
flowchart TD
  S([Student presses Cancel]) --> B{Active booking exists?}
  B -- no --> ERR[Error message]
  B -- yes --> T{At least 2 hours before the start?}
  T -- no --> ERR
  T -- yes --> OK[status = cancelled, the place is free again]
```
