# Syft Internal Trend App (SITA)

A Flask web application for collecting **human-labeled training data** about fashion/product
trends. Labelers browse product images and mark which ones match a given trend; admins manage
trends and the image pool. The aggregated votes become training data for downstream ML models.

---

## What it does

There are two types of users:

| Role | What they can do |
|------|------------------|
| **Labeler** | Browse a grid of randomly-served product images and select the ones that match a displayed trend. Each submission records votes and increments the labeler's count. |
| **Admin** | Add new trends (with a reference URL), view trends and their voted images, and upload new candidate images (as a `.zip`) into the pool. |

Both roles require an **access code** to sign up.

### How it works

```
Browser
  │
  ▼
Flask app (app.py)              # routes + server-rendered Jinja2 templates
  ├── auth_endpoints.py         # login / signup helpers
  ├── client_side_api_funcs.py  # Firestore reads/writes (trends, votes, users)
  ├── image_transfers.py        # S3 <-> Firestore image sync
  └── static/auth.py            # bcrypt password auth + access-code checks
        │
        ├── Google Cloud Firestore   # users, trends, image URLs, votes
        └── AWS S3                    # raw product images
```

- **Firestore** stores user accounts (`SITA-admins`, `SITA-labelers`), trends and their votes
  (`SITA-labeled-trends`), and image URLs (`SITA-image-urls`).
- **AWS S3** (bucket `syft-trend-trainer-app-images`) stores the actual product images.
- Passwords are hashed with **bcrypt**; sessions use Flask's signed cookies.

### Main pages / routes

| Route | Description |
|-------|-------------|
| `/` | Landing page (Admin Login / Labeler Login) |
| `/labeler/login`, `/labeler/signup` | Labeler auth |
| `/labeler/dashboard` | Labeler home + trend count |
| `/labeler/label-trends/` | Core labeling UI (image grid + submit) |
| `/admin/login`, `/admin/signup` | Admin auth |
| `/admin/dashboard` | Admin hub |
| `/admin/manage-trends` | View/add trends |
| `/admin/platform-settings` | Upload candidate images (zip) |

---

## Project structure

```
.
├── app.py                      # Flask app — all routes
├── auth_endpoints.py           # Login/signup helper functions
├── client_side_api_funcs.py    # Firestore CRUD operations
├── image_transfers.py          # S3 -> Firestore image URL sync
├── requirements.txt            # Python dependencies
├── Procfile                    # Heroku/Gunicorn process config
├── static/
│   ├── auth.py                 # bcrypt auth + access-code validation
│   ├── signup.css, favicon.ico, icons/, images/
│   └── SECRET/                 # credentials — NOT committed (see Configuration)
├── templates/                  # Jinja2 HTML templates
└── backend-files/
    └── upload_images.py        # Standalone S3 -> Firestore seeding script
```

---

## Requirements

- Python 3.10+
- A Google Cloud **Firebase service account** with Firestore access
- (Optional, only for image upload) AWS credentials with access to the S3 bucket

---

## Setup & running locally

### 1. Clone and create a virtual environment

```bash
git clone https://github.com/harshptl05/Syft-Internal-Trend-APP.git
cd Syft-Internal-Trend-APP

python -m venv flask_env
# Windows
flask_env\Scripts\activate
# macOS / Linux
source flask_env/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add credentials (not included in this repo)

Create a `static/SECRET/` folder containing:

| File | What it is |
|------|------------|
| `syft-mvp-1-firebase-adminsdk-*.json` | Firebase service-account key (Firestore access) |
| `admin_access_codes.txt` | One admin signup access code per line |
| `labeler_access_codes.txt` | One labeler signup access code per line |

> **These files are intentionally excluded** from the repository via `.gitignore`.
> Never commit credentials to a public repo.

For image upload you also need AWS credentials configured (e.g. `AWS_ACCESS_KEY_ID` /
`AWS_SECRET_ACCESS_KEY` env vars, or an IAM role).

### 4. Run

```bash
python app.py
# or
flask --app app run --debug
```

The app starts at **http://127.0.0.1:5000**.

### 5. Try it out

**As a labeler:**
1. Open http://127.0.0.1:5000 → **Labeler Login** → **Sign Up**
2. Sign up using a code from `labeler_access_codes.txt`
3. Click **Label Trends** and start selecting images

**As an admin:**
1. Open http://127.0.0.1:5000 → **Admin Login** → **Sign Up**
2. Sign up using a code from `admin_access_codes.txt`
3. From the dashboard, use **Manage Trends** to add a trend, or **Platform Settings** to
   upload a zip of images

---

## Deployment

A `Procfile` is included for Heroku-style platforms:

```
web: gunicorn app:app
```

For production, set `SECRET_KEY` via an environment variable (it is currently hardcoded in
`app.py` for local development) and ensure the Firebase/AWS credentials are present on the host.

---

## Notes

- This was built as an internal tool; several admin pages (View Users, Edit Trend, Notifications,
  password reset) are partial stubs.
- The previously committed virtual environment (`flask_env/`) and credential files have been
  removed from version control in this public release.
