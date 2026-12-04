# 🌿 Plant Leaf Disease Detection

A full-stack web app that identifies plant diseases from a photo of a leaf. Users sign up, upload an image, and a MobileNet-based deep learning model classifies it into one of **38 classes** (diseases and healthy leaves) across **14 crops**, with **95.25% validation accuracy**. The model was trained on the [New Plant Diseases Dataset](https://www.kaggle.com/datasets/vipoooool/new-plant-diseases-dataset), an augmented version of PlantVillage. Every prediction is saved to the user's history, and a dashboard shows statistics.

> **Status:** Learning / portfolio project. It runs end to end and is tested, but it is not hardened for production. See [Known limitations](#known-limitations).

| Upload a leaf photo | Get the prediction |
|---|---|
| ![Upload page with a tomato leaf selected](docs/screenshots/upload.png) | ![Result: Tomato late blight, 99.94% confidence](docs/screenshots/result.png) |
| **Prediction history** | **Dashboard** |
| ![History of three predictions](docs/screenshots/history.png) | ![Dashboard with totals and average confidence](docs/screenshots/dashboard.png) |

<sub>Screenshots use tomato late blight photos from the PlantVillage dataset.</sub>

---

## Contents

- [Features](#features)
- [Tech stack](#tech-stack)
- [Architecture](#architecture)
- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [Configuration](#configuration)
- [API reference](#api-reference)
- [The ML model](#the-ml-model)
- [Testing](#testing)
- [Known limitations](#known-limitations)
- [Roadmap](#roadmap)
- [License](#license)
- [Acknowledgements](#acknowledgements)

---

## Features

- **Disease prediction.** Upload a JPG, PNG or GIF leaf image and get the predicted class, a confidence score and the top 5 candidates.
- **Fast inference.** The model is loaded once at startup, so a prediction takes about 0.2 s on a laptop CPU.
- **Prediction cache.** Images are hashed (SHA-256), and re-uploading the same image is answered from Redis in a few milliseconds. Cached results are still added to your history.
- **Accounts.** Register, log in, edit your profile, change your password and delete your account. Uses JWT access and refresh tokens, with passwords hashed using bcrypt.
- **History and dashboard.** Paginated prediction history with delete, plus totals, number of distinct diseases found and average confidence.
- **Logout clears client data.** Logging out removes stored tokens and clears all cached server data in the browser, so the next user on the same browser sees nothing from the previous one.
- **Safe defaults.** The backend refuses to start if the model file is missing, or if the placeholder JWT secret is used outside debug mode.
- **Input validation.** Pydantic request schemas, password-strength rules, and image type, size (≤ 10 MB by default) and dimension (32–4096 px) checks.

## Tech stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS 4, React Router 7, TanStack Query 5, Zustand, React Hook Form + Zod, Axios, Sonner |
| **Backend** | Python 3.13, FastAPI, SQLAlchemy 2 (async) + asyncpg, Pydantic 2, python-jose (JWT), passlib/bcrypt, Alembic |
| **ML** | TensorFlow / Keras 3, MobileNet (ImageNet weights) transfer learning, trained on Google Colab |
| **Data** | PostgreSQL 15+, Redis 7 |
| **Tooling** | pytest, Vitest, ESLint 9, TypeScript, Docker Compose |

## Architecture

```mermaid
flowchart LR
    U[Browser<br/>React SPA] -- "REST + JWT" --> API[FastAPI backend]
    API -- "SHA-256 image hash" --> R[(Redis<br/>prediction cache)]
    API --> M[MobileNet model<br/>loaded once at startup]
    API -- "users, predictions" --> DB[(PostgreSQL)]
```

**What happens on an upload:**

1. The frontend sends the image to `POST /api/v1/predictions/upload` with the user's access token.
2. The backend checks the file type, size and dimensions, then computes the image's SHA-256 hash.
3. **Cache hit:** the stored result comes straight from Redis (24 h by default).
4. **Cache miss:** the image is resized to 256×256, scaled to 0–1 and run through the model. The top 5 classes are kept and the result is cached.
5. Either way, the prediction is saved to the `predictions` table and returned with its `id`. The frontend then refreshes the History and Dashboard data.

## Project structure

```
.
├── backend/
│   ├── main.py                  # FastAPI app: middleware, startup (loads model, creates tables, connects Redis)
│   ├── config.py                # Settings from environment / backend/.env
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── alembic.ini, migrations/ # Optional Alembic migrations (tables are also created on startup)
│   ├── tests/                   # pytest suite (no database needed)
│   └── app/
│       ├── api/routes/          # auth.py, predictions.py, user.py
│       ├── api/deps.py          # JWT auth dependency (get_current_user)
│       ├── core/security.py     # Password hashing, JWT creation and checking
│       ├── db/                  # SQLAlchemy models and async session
│       ├── ml/
│       │   ├── inference.py     # Loads the model once; 38 class labels; prediction
│       │   ├── preprocessing.py # Upload validation
│       │   └── models/          # ← plant_disease_model.keras goes here
│       ├── services/            # Auth, prediction and Redis cache logic
│       ├── schemas.py           # Pydantic request/response models
│       └── exceptions/          # HTTP exception classes
├── frontend/
│   ├── src/
│   │   ├── pages/               # Login, Register, Dashboard, Upload, History, Profile
│   │   ├── components/Navbar.tsx
│   │   ├── api/                 # Axios client (auto token refresh), API modules, shared QueryClient
│   │   └── store/authStore.ts   # Auth state (Zustand) and logout cleanup (+ test)
│   ├── eslint.config.js, vite.config.ts, vitest.config.ts
│   ├── Dockerfile, nginx.conf   # Production build served by nginx
│   └── package.json
├── ml-training/
│   ├── train_mobilenet_colab.py # Training script that produced the current model
│   └── requirements.txt
├── docs/screenshots/            # Images used in this README
├── .github/workflows/ci.yml     # Runs tests, lint and build on every push
├── docker-compose.yml           # Postgres + Redis + backend + frontend
├── .env.example                 # Settings for docker compose
└── LICENSE                      # MIT
```

## Getting started

You can run the app natively (the steps below), or with [Docker Compose](#option-b-docker-compose).

The trained model is included at `backend/app/ml/models/plant_disease_model.keras`. To use your own, see [The ML model](#the-ml-model).

### Option A: Run natively

**Prerequisites:** Python 3.13, Node.js 20+, PostgreSQL 15+ and Redis 7+.

On macOS with Homebrew:

```bash
brew install python@3.13 postgresql@15 redis node
brew services start postgresql@15
brew services start redis
```

**1. Create the database**

```bash
psql -d postgres -c "CREATE ROLE planter WITH LOGIN PASSWORD 'plant_password';"
createdb -O planter plant_disease
```

> If another PostgreSQL is already using port 5432, run this one on a different port (e.g. set `port = 5433` in its `postgresql.conf`) and set `DB_PORT` to match in `backend/.env`.

**2. Set up and start the backend**

```bash
cd backend
python3.13 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # local defaults: DEBUG=true, localhost DB and Redis
uvicorn main:app --reload --port 8000
```

On startup the backend loads the model and creates the database tables. Check that everything is up:

```bash
curl http://localhost:8000/api/v1/health
# {"status":"healthy","database":true,"redis":true,"model":true,...}
```

Interactive API docs are at <http://localhost:8000/docs>.

**3. Start the frontend**

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:3000>, register an account and upload a leaf image.

> Passwords must be at least 8 characters and include an uppercase letter, a lowercase letter and a digit.

### Option B: Docker Compose

```bash
cp .env.example .env
# Edit .env and set SECRET_KEY, e.g. python3 -c "import secrets; print(secrets.token_urlsafe(48))"
docker compose up --build
```

| Service | URL |
|---|---|
| Frontend | <http://localhost:3000> |
| Backend API / docs | <http://localhost:8000> / <http://localhost:8000/docs> |

Compose waits for PostgreSQL and Redis to be healthy before starting the backend. The model file is built into the backend image, so it must be in place before you run `docker compose up --build`.

## Configuration

The backend reads settings from environment variables or `backend/.env` (template: [`backend/.env.example`](backend/.env.example)). Docker Compose reads the root [`.env.example`](.env.example) variables.

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | *placeholder* | Key used to sign JWTs. **Required** when `DEBUG=false`: the app won't start with the placeholder. |
| `DEBUG` | `false` | Development mode; allows the placeholder secret |
| `ACCESS_TOKEN_EXPIRE_HOURS` | `24` | How long an access token is valid |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | How long a refresh token is valid |
| `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` / `DB_NAME` | `planter` / `plant_password` / `postgres` / `5432` / `plant_disease` | PostgreSQL connection |
| `REDIS_HOST` / `REDIS_PORT` / `REDIS_DB` / `REDIS_PASSWORD` | `redis` / `6379` / `0` / — | Redis connection |
| `PREDICTION_CACHE_TTL` | `86400` | How long a cached prediction is kept, in seconds |
| `ALLOWED_ORIGINS` | `http://localhost:3000,http://localhost` | Comma-separated list of origins allowed by CORS |
| `MODEL_PATH` | `app/ml/models/plant_disease_model.keras` | Model file; relative paths are resolved from `backend/` |
| `IMAGE_SIZE` | `256` | Model input size in pixels; must match training |
| `MAX_UPLOAD_SIZE` | `10485760` | Maximum upload size in bytes |
| `LOG_LEVEL` | `INFO` | Logging level |

Frontend setting (applied at build time):

| Variable | Default | Description |
|---|---|---|
| `VITE_API_URL` | `http://localhost:8000` | Base URL of the backend API |

## API reference

All endpoints except register, login, refresh and the health checks require an `Authorization: Bearer <access_token>` header. Full request and response schemas are at `/docs` while the backend is running.

### Auth — `/api/v1/auth`

| Method | Path | Description |
|---|---|---|
| `POST` | `/register` | Create an account (`username`, `email`, `password`, optional `full_name`) |
| `POST` | `/login` | Log in with `email` and `password` → `access_token`, `refresh_token`, `user` |
| `POST` | `/refresh` | Exchange a `refresh_token` for new tokens |
| `GET` | `/me` | The current user |
| `POST` | `/logout` | Does nothing on the server; the client discards its tokens |

### Predictions — `/api/v1/predictions`

| Method | Path | Description |
|---|---|---|
| `POST` | `/upload` | Upload an image (`multipart/form-data`, field `file`) and get a prediction |
| `GET` | `/history?skip=0&limit=20` | Paginated prediction history (`limit` ≤ 100) |
| `GET` | `/stats/overview` | Totals, distinct diseases, average confidence, 5 most recent predictions |
| `GET` | `/health` | Database, Redis and model status |
| `GET` | `/{prediction_id}` | One prediction |
| `DELETE` | `/{prediction_id}` | Delete a prediction |

Example upload:

```bash
curl -X POST http://localhost:8000/api/v1/predictions/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@leaf.jpg"
```

```json
{
  "success": true,
  "id": "34fd6142-...",
  "predicted_disease": "Tomato___Late_blight",
  "confidence_score": 0.94,
  "top_5_predictions": "[{\"disease\": \"Tomato___Late_blight\", \"confidence\": 0.94}, ...]",
  "inference_time_ms": 182.9,
  "cached": false
}
```

> `top_5_predictions` comes back as a JSON-encoded **string**, not an array. `cached` is `true` when the result came from Redis.

### User — `/api/v1/user`

| Method | Path | Description |
|---|---|---|
| `GET` | `/profile` | Your profile |
| `PUT` | `/profile` | Update `full_name` and/or `username` |
| `POST` | `/change-password` | Change password (`current_password`, `new_password`) |
| `DELETE` | `/account` | Delete your account and all its predictions |

### Health

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Liveness check (used by the Docker healthcheck) |
| `GET` | `/api/v1/health` | Database, Redis and model status |

## The ML model

**Architecture:** `Plant_Disease_MobileNet`, a transfer-learning model:

```
Input 256×256×3 (pixels scaled to 0–1)
  → MobileNet (ImageNet weights, frozen)
  → GlobalAveragePooling2D
  → Dropout(0.2)
  → Dense(38, softmax)
```

Only the final Dense layer is trained (about 39K parameters). The frozen MobileNet base has about 3.2M.

**Accuracy:** **95.25%** on the dataset's validation split (17,572 images). See [Training caveats](#training-caveats) for why accuracy on real-world photos is likely to be lower.

**Model file:** `plant_disease_model.keras` (about 14 MB, saved with Keras 3.13). The backend loads it once at startup from `MODEL_PATH` and checks that it has 38 outputs. If the file is missing or doesn't match, the backend stops with a clear error instead of serving wrong predictions.

The trained model is **included in this repository**, so the app works right after cloning. Other `.keras` files are ignored by git.

**Supported classes (38):**

| Crop | Classes |
|---|---|
| Apple | Apple scab, Black rot, Cedar apple rust, Healthy |
| Blueberry | Healthy |
| Cherry (incl. sour) | Powdery mildew, Healthy |
| Corn (maize) | Cercospora / Gray leaf spot, Common rust, Northern leaf blight, Healthy |
| Grape | Black rot, Esca (Black measles), Leaf blight (Isariopsis), Healthy |
| Orange | Huanglongbing (Citrus greening) |
| Peach | Bacterial spot, Healthy |
| Pepper (bell) | Bacterial spot, Healthy |
| Potato | Early blight, Late blight, Healthy |
| Raspberry | Healthy |
| Soybean | Healthy |
| Squash | Powdery mildew |
| Strawberry | Leaf scorch, Healthy |
| Tomato | Bacterial spot, Early blight, Late blight, Leaf mold, Septoria leaf spot, Spider mites, Target spot, Yellow leaf curl virus, Mosaic virus, Healthy |

### Training

The model was trained on Google Colab with [`ml-training/train_mobilenet_colab.py`](ml-training/train_mobilenet_colab.py).

| Setting | Value |
|---|---|
| Dataset | [New Plant Diseases Dataset (Augmented)](https://www.kaggle.com/datasets/vipoooool/new-plant-diseases-dataset): about 70K training and 17.5K validation images, 38 classes |
| Input | 256×256, rescaled by 1/255 |
| Augmentation | Shear 0.2, zoom 0.2, width/height shift 0.2 (training set only) |
| Base model | MobileNet, ImageNet weights, frozen |
| Optimizer | Adam (default learning rate 1e-3) |
| Loss | Categorical cross-entropy |
| Batch size | 32 |
| Epochs | 25 × 150 steps, which is about 120K images seen, or about 1.7 passes over the training set |
| Evaluation | The full `valid` split (17,572 images, 550 batches) |
| **Validation accuracy** | **95.25%** (categorical accuracy; loss 0.146) |

**To retrain:**

1. Get a Kaggle API token and download the dataset:
   ```bash
   kaggle datasets download -d vipoooool/new-plant-diseases-dataset
   unzip new-plant-diseases-dataset.zip -d plant_diseases_dataset
   ```
2. Run the script in Colab with a GPU runtime. Outside Colab, update `base_dir` and the save path at the end.
3. Copy the saved `.keras` file to `backend/app/ml/models/plant_disease_model.keras`.

Class indices come from `flow_from_directory`, which sorts the class folders alphabetically. `DISEASE_CLASSES` in [`backend/app/ml/inference.py`](backend/app/ml/inference.py) follows the same order, and a test checks this. **If you add or rename classes, update that list.**

### Training caveats

- **The loss setting doesn't match the model.** The final layer already applies softmax, but the loss is compiled with `from_logits=True`, which tells Keras the outputs are raw scores. It should be `from_logits=False`. This doesn't affect inference, but it can make training less effective.
- **There is no separate test set.** The `valid` split was used both to monitor training and for the final accuracy, so the 95.25% is a validation score, not a held-out test score.
- **The accuracy may be inflated.** This dataset was augmented offline before being split, so near-copies of the same leaf can appear in both `train` and `valid`.
- **The images are lab photos.** PlantVillage shows single leaves on plain backgrounds, so accuracy on real field photos with clutter, lighting changes or several leaves will be lower.

> ⚠️ This model is for learning and demonstration. Don't rely on its predictions for real crop decisions.

## Testing

**Backend** (no database or Redis needed; the model test is skipped if the model file is missing):

```bash
cd backend
source venv/bin/activate
pytest
```

The backend tests cover:
- the secret-key rule
- that fixed routes come before `/{prediction_id}`
- upload validation
- class-label order
- that a missing model file stops startup
- a real prediction

**Frontend:**

```bash
cd frontend
npm test -- --run     # unit tests (Vitest)
npm run lint          # ESLint
npm run type-check    # TypeScript
npm run build         # production build
```

The frontend tests check that logout clears all user data, and that a page refresh keeps you logged in on the same page.

**Continuous integration:** [`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs all of the above on every push to `main` and on every pull request.

## Known limitations

- **Logout is client-side only.** Tokens aren't revoked on the server and stay valid until they expire. Tokens are stored in `localStorage`.
- **`top_5_predictions` is a JSON string**, not an array, and the frontend doesn't display it yet.
- **Unused tables:** `disease_metadata`, `upload_history` and `api_logs` are created but never filled.
- **No database-level image storage.** Only the image hash and filename are saved, not the image itself.
- **Model quality:** see [Training caveats](#training-caveats).

## Roadmap

- [ ] Retrain with `from_logits=False`, full epochs and fine-tuning of the top MobileNet layers, and report accuracy on a held-out test set
- [ ] Show the top 5 predictions and disease information (symptoms, treatment) in the UI using `disease_metadata`
- [ ] Revoke tokens on the server at logout
- [ ] Convert the model to TFLite for lighter, cheaper hosting
- [ ] Add API integration tests with a test database

## License

Released under the [MIT License](LICENSE).

The training data and pretrained weights have their own terms: see the [dataset page](https://www.kaggle.com/datasets/vipoooool/new-plant-diseases-dataset) and the [Keras Applications](https://keras.io/api/applications/) documentation.

## Acknowledgements

- [New Plant Diseases Dataset](https://www.kaggle.com/datasets/vipoooool/new-plant-diseases-dataset) on Kaggle, built from the [PlantVillage dataset](https://arxiv.org/abs/1511.08060) by Hughes & Salathé
- [MobileNets](https://arxiv.org/abs/1704.04861) by Howard et al., with ImageNet weights from Keras Applications
