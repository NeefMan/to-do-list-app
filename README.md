# Account Registration and Sign-In for a Django To-Do App

This repository contains the account screens and authentication routes intended for a Django to-do app. It lets a user create an account, sign in, and reach the app's main page through Django's built-in user and session system. The checkout contains only the `accounts` app, so it needs a host Django project and the to-do app before it can run.

## Project Highlights

- **Account flow:** Registration collects a name, email, username, and password; sign-in checks the credentials; both successful flows log the user in and redirect to `todolistapp:index`.
- **Technical design:** The code uses Django's `User` model, authentication helpers, session login, and CSRF-protected forms instead of storing passwords or sessions itself.
- **Current scope:** The repository has no task management code, runnable project configuration, dependency manifest, or implemented tests. No performance measurements are available.

## Author

- [NeefMan](https://github.com/NeefMan) — repository owner and author of the checked-in commit

## Setup and Installation

### Requirements

- Python and Django. The repository does not declare supported or pinned versions; checked-in bytecode was generated with Python 3.12, but that does not establish a minimum version.
- A host Django project with `django.contrib.auth`, `django.contrib.sessions`, `django.contrib.staticfiles`, and the usual template and middleware configuration.
- A URL named `todolistapp:index` in the host project. Both successful account flows redirect there.
- Internet access for the hosted Font Awesome 6.6.0 stylesheet and Google Fonts used by the templates. The forms and local CSS do not require those services to function.

No dataset, API key, or environment variable is required by the code in this repository.

### Installation

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/NeefMan/to-do-list-app.git
cd to-do-list-app
python3 -m venv .venv
```

Activate the environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install Django using the version required by your host project. This repository does not provide a `requirements.txt` or a version pin:

```bash
python -m pip install Django
```

### Configuration

Add `accounts` to the host project's `INSTALLED_APPS` and include its URLs in the project URL configuration:

```python
from django.urls import include, path

urlpatterns = [
    path("accounts/", include("accounts.urls")),
    # Include the to-do app at its own URL prefix.
]
```

The host project must define `todolistapp:index` for the post-login redirect. If using the included logout route, set `LOGOUT_REDIRECT_URL` or provide a `registration/logged_out.html` template in the host project. The repository has neither a `manage.py` file nor settings, so these steps cannot be completed within this checkout alone.

### Running the Project

After integrating this app into a host Django project, run its database migrations and development server from the directory containing `manage.py`:

```bash
python manage.py migrate
python manage.py runserver
```

With the URL prefix shown above, open `/accounts/register/` or `/accounts/login/`. The logout route is `/accounts/`. Cloning this repository alone will not start a server because the host project is missing.

## How It Works

### System Workflow

1. **Input:** The registration and sign-in templates submit form fields to the corresponding `accounts` URLs using POST requests with Django CSRF tokens.
2. **Processing:** Registration reads the submitted fields and calls `User.objects.create_user`; sign-in looks up the username and checks the password against Django's stored password hash.
3. **Core logic:** Both successful paths call Django's `authenticate` and `login` helpers to establish a session. The root `accounts` route uses Django's `LogoutView`.
4. **Output:** Registration and sign-in redirect to `todolistapp:index`. The sign-in page displays an error for an unknown username or incorrect password.

### Key Design Decisions

| Decision | Why it was chosen | Trade-offs or limitations |
| --- | --- | --- |
| Django's built-in `User` model and authentication helpers | Reuses password hashing and session handling supplied by Django | Registration currently reads raw POST fields directly and does not use Django form validation; duplicate usernames and other invalid input are not handled in the view. |
| Separate registration and sign-in templates with local CSS | Gives each account flow its own form and styling | The templates rely on hosted icon and font assets for their intended appearance. The “Forgot Password?” link has no destination or recovery flow. |
| Redirect to the named `todolistapp:index` URL | Sends authenticated users to the intended app home page | The to-do app and its named route are absent from this repository. |

### Testing and Iteration

`accounts/tests.py` is an empty Django test scaffold. No test results, performance measurements, or documented iterations are present, so the authentication flow has not been verified by an automated suite in this checkout. Before using the app in a host project, test registration, sign-in failures, logout, duplicate usernames, and the redirect to `todolistapp:index`.
