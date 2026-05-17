
## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Technology Stack](#technology-stack)
3. [Prerequisites](#prerequisites)
4. [Initial Setup](#initial-setup)
5. [Project Structure](#project-structure)
6. [Environment Configuration](#environment-configuration)
7. [Firebase Setup](#firebase-setup)
8. [Running the Backend](#running-the-backend)
9. [API Endpoints](#api-endpoints)
10. [Testing](#testing)
11. [Deployment](#deployment)
12. [Troubleshooting](#troubleshooting)
13. [Development Workflow](#development-workflow)
14. [Contributing](#contributing)

---

## Project Overview

### What This Backend Does

The SAUTI Backend serves as the **trusted intermediary** between the Flutter mobile application and Firebase services. It handles:

| Component | Responsibility |
|-----------|----------------|
| **User Onboarding** | Creates Firebase Auth users, assigns custom claims, creates Firestore documents |
| **Authentication** | Verifies ID tokens, manages sessions, handles role-based access |
| **Teacher Management** | Stores teacher profiles, availability, reviews, earnings |
| **Learner Management** | Stores learner progress, CEFR levels, skill scores |
| **Payments Integration** | Handles booking payments, 60/30/10 revenue split |
| **Certification** | Manages exam sessions, issues verifiable credentials |

### Why a Python Backend?

Following the SAUTI architecture specification, the Python backend provides:

- **Security** - Firebase Admin SDK runs only on trusted servers
- **Custom Claims** - Role and tier assignment cannot be done from client
- **Complex Logic** - Revenue splitting, teacher matching, certification workflows
- **Audit Trail** - All sensitive operations logged to immutable store

---

## Technology Stack

| Layer | Technology | Version | Purpose |
|-------|------------|---------|---------|
| **Framework** | FastAPI | 0.104+ | High-performance async API |
| **Server** | Uvicorn | 0.24+ | ASGI server |
| **Authentication** | Firebase Admin SDK | 6.2+ | User management, custom claims |
| **Database** | Cloud Firestore | - | User profiles, teacher data, progress |
| **Storage** | Google Cloud Storage | - | Audio files, videos, documents |
| **Validation** | Pydantic | 2.5+ | Request/response models |
| **HTTP Client** | httpx | 0.25+ | Async external API calls |
| **Environment** | python-dotenv | 1.0+ | Configuration management |

---

## Prerequisites

Before starting, ensure you have:

```bash
# Required installations
Python 3.11 or higher
pip (Python package manager)
Git
Google Cloud SDK (optional, for deployment)
Firebase CLI (optional, for emulators)
