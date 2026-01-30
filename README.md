# ICAO Requirements Classifier

A Django web application for classifying institutional photos from ISCTE-IUL against predefined requirements. Built as part of an academic research project, it uses crowdsourced human evaluation with a triple-consensus mechanism to ensure reliable classification results.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Models](#models)
- [Authentication](#authentication)
- [Evaluation Workflow](#evaluation-workflow)
- [Setup & Installation](#setup--installation)
- [Configuration](#configuration)
- [Usage](#usage)

## Overview

The application presents photos to authenticated users and asks them to classify each photo against specific requirements (e.g., wearing a hat, glasses, or veil). Each photo is evaluated up to three times to reach a consensus, ensuring classification reliability. The system tracks timing data for behavioral analysis.

## Features

- **Okta OAuth2 Authentication** via ISCTE-IUL institutional login
- **Triple-Consensus Evaluation**: each photo-requirement pair requires up to 3 evaluations; a final value is set when 2 out of 3 agree
- **Keyboard Shortcuts**: Left arrow = Yes, Right arrow = No for fast evaluation
- **AJAX Submission**: evaluations are submitted asynchronously without page reloads
- **Session State Management**: tracks progress, used photos, and timing per user session
- **Conditional Requirements**: some requirements (e.g., requirement 12) only apply to photos that passed a prior requirement (e.g., requirement 10)
- **Automatic Photo Import**: copies photos from a source directory and creates database records on first run

## Tech Stack

- **Backend**: Django 5.0.1 (Python)
- **Database**: MySQL (`photos_avaliacao_database`)
- **Authentication**: Okta OAuth2 / OpenID Connect
- **Frontend**: HTML, CSS, Bootstrap, JavaScript (jQuery)
- **Dependencies**: python-decouple, PyJWT, requests, okta-oauth2, oidc-provider

## Project Structure

```
ICAO_Requirements_Classifier/
└── imagens_site/
    ├── manage.py
    ├── .env                          # Environment variables (secrets)
    ├── imagens_site/                 # Django project configuration
    │   ├── settings.py
    │   ├── urls.py
    │   ├── wsgi.py
    │   └── asgi.py
    └── imagens_app/                  # Main application
        ├── models.py                 # Database models
        ├── views.py                  # View logic & OAuth2 handlers
        ├── urls.py                   # URL routing
        ├── conf.py                   # Okta configuration
        ├── admin.py                  # Admin config
        ├── apps.py                   # App config
        ├── migrations/               # 28 database migrations
        ├── static/
        │   ├── css/start_app.css     # Stylesheet
        │   ├── django_photos/        # Photo corpus (257 JPG images)
        │   └── images/               # UI assets (background, icons)
        └── templates/imagens_app/
            ├── base.html             # Base template
            ├── start_app.html        # Landing page
            ├── login.html            # Okta login page
            ├── autenticado.html      # Post-authentication page
            ├── avaliacao_teste.html   # Main evaluation interface
            ├── middle_page.html      # Midpoint between requirements
            └── final_page.html       # Completion page
```

## Models

### Requirement

Stores the evaluation criteria that photos are classified against.

| Field              | Type         | Description                              |
|--------------------|--------------|------------------------------------------|
| id_requirement     | AutoField    | Primary key                              |
| requirement_question | CharField  | The question shown to the evaluator      |
| reverse_binary     | IntegerField | Flag to reverse Yes/No display logic     |
| right_way          | CharField    | URL of the correct example image         |
| wrong_way          | CharField    | URL of the incorrect example image       |
| requirement_def    | CharField    | Description of the requirement           |

### Photo

References a photo file stored in the static directory.

| Field    | Type      | Description            |
|----------|-----------|------------------------|
| id_photo | AutoField | Primary key            |
| url_photo| CharField | Filename of the photo  |

### Evaluation

Tracks classification results for each photo-requirement pair.

| Field            | Type         | Description                                     |
|------------------|--------------|-------------------------------------------------|
| photo            | ForeignKey   | Reference to Photo                              |
| requirement      | ForeignKey   | Reference to Requirement                        |
| FirstEvaluation  | IntegerField | 1st evaluator's answer (-1 = not yet evaluated) |
| SecondEvaluation | IntegerField | 2nd evaluator's answer                          |
| ThirdEvaluation  | IntegerField | 3rd evaluator's answer                          |
| FinalEvaluation  | IntegerField | Consensus result                                |

### Timestamp

Records session timing data for user behavior analysis.

| Field                   | Type          | Description                       |
|-------------------------|---------------|-----------------------------------|
| start_time              | DateTimeField | Session start                     |
| first_requirement_time  | DateTimeField | First requirement completion time |
| second_requirement_time | DateTimeField | Second requirement completion time|

## Authentication

The application uses **Okta OAuth2** through ISCTE-IUL's identity provider (`login.iscte-iul.pt`).

**Flow:**

1. User clicks "AUTENTICAR" on the landing page
2. Redirected to Okta authorization endpoint
3. After login, Okta redirects to `/accounts/oauth2/callback/`
4. The callback exchanges the authorization code for an access token
5. User info (name, email, ID) is fetched from Okta and stored in the Django session
6. A Django User object is created or retrieved for the authenticated user

## Evaluation Workflow

1. **Start**: user authenticates via Okta and clicks "COMEÇAR" (Start)
2. **First Requirement**: the system randomly assigns a requirement and presents up to 100 random photos
   - Each photo is shown with a tutorial panel (correct/incorrect examples)
   - User classifies with Yes/No (click or arrow keys)
   - Evaluations are submitted via AJAX
3. **Midpoint**: after completing the first requirement, a transition page is shown
4. **Second Requirement**: a new requirement is assigned, and another set of photos is presented
5. **Completion**: a thank-you page is displayed with options to restart or log out

**Consensus Logic:**
- 1st evaluation → stored in `FirstEvaluation`
- 2nd evaluation → stored in `SecondEvaluation`; if it matches the 1st, `FinalEvaluation` is set
- 3rd evaluation → stored in `ThirdEvaluation`; `FinalEvaluation` is always set (tiebreaker)

## Setup & Installation

### Prerequisites

- Python 3.10+
- MySQL Server
- Okta developer account (or institutional Okta access)

### Steps

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd ICAO_Requirements_Classifier
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install django mysqlclient python-decouple requests PyJWT django-okta-auth
   ```

3. **Create the MySQL database:**
   ```sql
   CREATE DATABASE photos_avaliacao_database CHARACTER SET utf8mb4;
   ```

4. **Configure environment variables** in `imagens_site/.env`:
   ```ini
   SECRET_KEY=your-django-secret-key
   DATABASE_PASSWORD=your-mysql-password
   ORG_URL=https://your-okta-domain
   CLIENT_ID=your-okta-client-id
   CLIENT_SECRET=your-okta-client-secret
   REDIRECT_URI=http://localhost:8000/accounts/oauth2/callback
   ```

5. **Run migrations:**
   ```bash
   cd imagens_site
   python manage.py migrate
   ```

6. **Start the development server:**
   ```bash
   python manage.py runserver
   ```

7. Open `http://localhost:8000/` in a browser.

## Configuration

Key settings in `imagens_site/imagens_site/settings.py`:

| Setting             | Value                        |
|---------------------|------------------------------|
| Database engine     | MySQL                        |
| Database name       | photos_avaliacao_database    |
| Session engine      | Database-backed sessions     |
| Session cookie name | django_iscte                 |
| Static URL          | /static/                     |
| Debug mode          | True (development)           |

## Usage

### Photo Categories

The application classifies photos across three categories stored in `static/django_photos/`:

- **Chapéu (Hat)**: 85 images
- **Óculos (Glasses)**: 86 images
- **Véu (Veil)**: 86 images

### URL Endpoints

| Path                           | Description                  |
|--------------------------------|------------------------------|
| `/`                            | Landing page                 |
| `/avaliacao/`                  | Main evaluation interface    |
| `/meio_avaliacao/`             | Midpoint transition page     |
| `/fim_avaliacao/`              | Completion page              |
| `/login`                       | Okta login                   |
| `/authenticated`               | Post-authentication redirect |
| `/accounts/oauth2/callback/`   | Okta OAuth2 callback         |
| `/accounts/logout/`            | Logout                       |
| `/admin/`                      | Django admin panel           |
