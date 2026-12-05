# Personal To-Do List with Django Accounts

This Django app gives each person a private list of tasks they can add, complete, reopen, and delete. Account registration and sign-in keep lists separate, while a password-reset flow helps users regain access. The repository includes the Django project, database migration, templates, styles, and tests needed to run locally.

## Project Highlights

- **Verified flows:** All 10 automated tests pass on Python 3.14.6 and Django 5.2.20, covering account creation, sign-in, sign-out, password reset, task actions, and user isolation.
- **Problem solved:** Tasks belong to a specific account; one signed-in user cannot view, complete, or delete another user's tasks.
- **Technical design:** Django's authentication forms validate registration and passwords, while its user model, session handling, CSRF protection, and password-reset views provide the account flow.

## Author

- [NeefMan](https://github.com/NeefMan) — original repository owner

## Setup and Installation

### Requirements

- Python 3.12–3.14 (tested with 3.14.6)
- Django 5.2.20, pinned in `requirements.txt`
- SQLite, included with Python; no separate database service or dataset is needed

### Installation

```bash
git clone https://github.com/NeefMan/to-do-list-app.git
cd to-do-list-app
python3 -m venv .venv
```

Activate the virtual environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install Django and create the local database:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
```

### Configuration

The default settings are for local development. Password-reset messages print in the server terminal; copy the link from there to complete a reset. No API key or `.env` file is needed to run locally.

For deployment, set `DJANGO_DEBUG=0`, provide a private `DJANGO_SECRET_KEY`, and set `DJANGO_ALLOWED_HOSTS` to a comma-separated list of hostnames. To deliver password-reset email, set `DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend` and configure `DJANGO_EMAIL_HOST`, `DJANGO_EMAIL_PORT`, `DJANGO_EMAIL_HOST_USER`, `DJANGO_EMAIL_HOST_PASSWORD`, `DJANGO_EMAIL_USE_TLS`, and `DJANGO_DEFAULT_FROM_EMAIL` for your mail provider. Keep credentials out of Git; `.env` is ignored.

### Running the Project

```bash
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). Create an account at `/accounts/register/`, or sign in at `/accounts/login/`. The task list appears at `/` after sign-in. To verify the installation, run:

```bash
python manage.py check
python manage.py test
```

## How It Works

### System Workflow

1. **Input:** Account forms collect registration, login, or password-reset details. The task page accepts a title and has buttons to complete, reopen, or delete a task.
2. **Processing:** Django forms validate registration, passwords, email addresses, and task titles. POST forms include CSRF tokens.
3. **Core logic:** Tasks are stored in SQLite with an owner reference to Django's user model. Task queries and mutations are restricted to the signed-in owner.
4. **Output:** The list shows only the current user's tasks, with incomplete tasks first. Successful changes redirect back to the list.

### Key Design Decisions

| Decision | Why it was chosen | Trade-offs or limitations |
| --- | --- | --- |
| Django's built-in authentication forms and views | Reuses password validation, sessions, and reset-token handling | Local password-reset email prints to the terminal until an email provider is configured. |
| An owner field on every task | Keeps each user's list separate and makes access checks straightforward | Tasks cannot be shared between accounts. |
| SQLite and server-rendered templates | Makes local setup small, with no database server or frontend build step | A larger deployment may need a different database and web server. |

### Testing and Iteration

The original checkout contained only account screens and an empty test scaffold. It lacked project settings, task storage, a runnable entry point, dependency pins, and a working password-recovery link. The current suite has 10 tests for account creation and validation, sign-in failures, POST-only logout, password reset, task creation and validation, complete/reopen/delete actions, login requirements, and protection against cross-user task access. Run `python manage.py test` after making changes.
