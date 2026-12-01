# Gym Booking: project overview

## Aim

Give KBTU students a simple website where they can see the university gym schedule and book or cancel a
place in a class without overbooking, double booking or manual work for the gym staff.

## Objectives

Each objective can be checked by an automated test (in `tests/`) or by hand on the running site.

| # | Objective | How we check it |
|---|---|---|
| O1 | Only KBTU students can create an account: registration accepts `@kbtu.kz` emails only, and the account is created only after the 6-digit code from the email is entered. | `test_register_requires_kbtu_domain`, `test_account_created_only_after_code` |
| O2 | A booking is never accepted if the class is full, already started, cancelled, overlaps another booking of the same student, or goes over the Free plan limit (3 bookings per week). All checks run in one database transaction. | `test_full_slot_rejected`, `test_overlap_rejected`, `test_duplicate_rejected`, `test_past_and_cancelled_slot_rejected`, `test_free_limit_per_week` |
| O3 | The whole interface is available in Russian, Kazakh and English, and every page opens in every language for every role. | `test_every_string_is_translated`, `test_all_pages_render_in_every_language` |
| O4 | Pages are protected by role: students cannot open the trainer or admin pages, and the admin can create and cancel classes without putting a trainer or a hall in two classes at once. | `test_role_separation`, `test_admin_creates_and_cancels_slot` |
| O5 | The site runs publicly on PythonAnywhere with the Turso cloud database, and all tests run automatically on every push (GitHub Actions). | Open the live site; green check on the latest commit in GitHub |

## Competitor analysis

We compared our project with three ways a student can book a gym class today. We only describe what these
products are publicly known for; we did not test their paid features.

| | ClassPass | Mindbody | Google Forms / Telegram chat |
|---|---|---|---|
| What it is | Consumer subscription app for booking classes at many partner studios and gyms with monthly credits | Paid business software for fitness and wellness studios (schedule, booking, payments, clients) with a consumer app | General tools the gym staff already use: a form per class or a group chat where students write "+" |
| Who pays | The student (monthly plan) | The studio (subscription) | Free |
| Fits a single university gym? | No: built around a network of commercial studios | Partly: powerful, but made for commercial studios and costs money | Yes, but everything is manual |
| Capacity and overlap control | Yes, inside the app | Yes | No built-in limit per class; staff count replies by hand |
| Only for KBTU students | No | Not out of the box | No (anyone with the link) |
| Languages | We did not check Kazakh support | We did not check Kazakh support | Whatever the staff write |

**What we take from them:** a clear schedule with live free places (ClassPass, Mindbody); a booking that is
confirmed or rejected immediately, not later by a person.

**Where Gym Booking is different:** it is free, made for one university gym, limited to `@kbtu.kz` accounts,
available in Kazakh, Russian and English, and adds motivation features (levels, achievements, friends, duels)
that general forms and chats do not have.

## SWOT

| Strengths | Weaknesses |
|---|---|
| Made for the KBTU gym: `@kbtu.kz` accounts only, email confirmation | Hosted on free tiers: PythonAnywhere (limited CPU, the site must be renewed every month) and Turso |
| Booking rules (capacity, overlaps, Free limit) are checked in one transaction | No WebSockets on free hosting, so the chat checks for new messages every few seconds |
| Three languages, dark and light theme, works on phones | Premium payment is a demo: no real money is charged |
| Gamification (XP, levels, achievements, chests, friends, duels) to keep students coming | One gym only; no mobile app |
| Large automated test suite that runs on every push | Every database query goes over the internet to Turso, which adds delay |

| Opportunities | Threats |
|---|---|
| Sign in with the university account instead of a separate password | Students and staff may keep using Telegram chats out of habit |
| QR check-in at the gym entrance to mark real attendance | Free services can change their limits (hosting, database, Gmail about 500 emails a day) |
| Real payments (for example Kaspi) if the university wants paid Premium | The university may require approval for systems that store student data |
| Other university facilities: pool, sports courts, equipment rental | If the schedule is not kept up to date, students stop trusting the site |

## Diagrams

### Use-case diagram

Who uses the system and what each role can do: Student, Trainer, Admin, and Gmail as the external email service.

![Use-case diagram](img/use-case-diagram.png)

### ER diagram

The 12 database tables and how they are linked. The schema is defined in [`src/db.py`](../src/db.py).

![ER diagram](img/er-diagram.png)

### Architecture

Browser, Flask app on PythonAnywhere, Turso cloud database, Gmail SMTP, GitHub and GitHub Actions.

![Architecture diagram](img/architecture-diagram.png)

More diagrams (booking and cancellation flows) are in [diagrams.md](diagrams.md).
