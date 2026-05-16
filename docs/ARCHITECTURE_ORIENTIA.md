# OrientIA — Architecture logicielle & données (conception maître)

**Objectif produit :** réduire le délai d’insertion professionnelle des jeunes diplômés d’**environ 30 %** en rapprochant formation, compétences et besoins du marché (Côte d’Ivoire et contexte ouest-africain).

**Principes UX :** clarté radicale (un objectif par écran), accessibilité **WCAG 2.1 AA**, palette **bleu primaire `#0D47A1`**, accent **teal `#00897B`**.

---

## 1. Vue d’ensemble technique

| Couche | Technologie | Rôle |
|--------|-------------|------|
| **API métier** | Django 5.x + DRF | Auth JWT, RBAC, modèles relationnels, orchestration |
| **Microservices IA** | FastAPI | Embeddings Sentence-BERT, appels GPT-4o (coach), tâches lourdes async |
| **Frontend web** | React (Vite) | Landing, onboarding, dashboard, veille marché |
| **Mobile** | Flutter 3.x | Parcours mobile-first (onboarding, alertes, coach) |
| **Données** | PostgreSQL 16 + **pgvector** | Stockage embeddings (384 / 768 dims selon modèle) |
| **Matching** | Cosinus + pgvector | Similarité profil ↔ offre |
| **Collaboratif (roadmap)** | ALS / implicit feedback | Filtrage sur matrices utilisateur–métier (hors MVP simple) |

```mermaid
flowchart LR
  subgraph clients
    WEB[React]
    MOB[Flutter]
  end
  subgraph backend
    DJ[Django REST]
    FA[FastAPI IA]
  end
  subgraph data
    PG[(PostgreSQL + pgvector)]
    REDIS[(Redis optionnel files)]
  end
  WEB --> DJ
  MOB --> DJ
  DJ --> PG
  DJ -->|HTTP interne| FA
  FA --> PG
  FA -->|API| GPT[LLM GPT-4o]
  FA -->|modèle| SBERT[Sentence-BERT]
```

---

## 2. Schéma de données initial (PostgreSQL)

### 2.1 Diagramme entité-relation (cœur métier)

```mermaid
erDiagram
  USER ||--o| PROFILE : a
  USER ||--o{ USER_ROLE : possede
  ROLE ||--o{ USER_ROLE : assigne
  USER ||--o| ONBOARDING_PROGRESS : complete
  PROFILE ||--o{ SKILL : extrait
  PROFILE ||--o{ JOB_APPLICATION : postule
  JOB ||--o{ JOB_APPLICATION : recoit
  USER ||--o{ RECOMMENDATION : recoit
  JOB ||--o{ RECOMMENDATION : concerne
  USER ||--o{ COACH_MESSAGE : echange

  USER {
    uuid id PK
    string email UK
    string user_type
  }

  ROLE {
    int id PK
    string code UK
    string label
  }

  PROFILE {
    int id PK
    int user_id FK
    file cv
    text biography
    float preparation_score
    vector profile_embedding
    json nlp_metadata
  }

  SKILL {
    int id PK
    int profile_id FK
    string name
    vector embedding
  }

  JOB {
    int id PK
    string title
    text description
    vector embedding
    json required_skills
  }

  JOB_APPLICATION {
    int id PK
    int user_id FK
    int job_id FK
    string status
    int kanban_order
  }

  ONBOARDING_PROGRESS {
    int id PK
    int user_id FK
    int current_step
    json identity
    json soft_skills
    json riasec
    bool completed
  }
```

### 2.2 Dimensions vectorielles (pgvector)

| Usage | Modèle typique | Dimension |
|-------|----------------|-----------|
| MVP / mock | `all-MiniLM-L6-v2` | **384** |
| Production SBERT | `all-mpnet-base-v2` | **768** |

Configurer `EMBEDDING_DIMENSION` dans l’environnement ; **toute modification impose ré-embedding** des lignes existantes.

### 2.3 Onboarding intelligent (P0) — 6 étapes

| Étape | Contenu stocké (JSON / champs) |
|-------|--------------------------------|
| 1 | Identité & démographie (`identity`) |
| 2 | Parcours académique |
| 3 | CV + parsing NLP → `Profile`, `Skill`, embeddings |
| 4 | Soft skills — **20 questions** Likert (`soft_skills`) |
| 5 | Intérêts **RIASEC** (6 scores normalisés) (`riasec`) |
| 6 | Synthèse & validation → `completed`, `preparation_score` |

---

## 3. API REST — endpoints principaux

| Méthode | Chemin | Auth | Description |
|---------|--------|------|-------------|
| POST | `/api/auth/register/` | Public | Inscription |
| POST | `/api/auth/token/` | Public | JWT access + refresh |
| POST | `/api/auth/token/refresh/` | Public | Rafraîchissement |
| GET/PATCH | `/api/me/` | JWT | Utilisateur courant |
| GET | `/api/profile/` | JWT | Profil + métadonnées NLP |
| POST | `/api/profile/upload-cv/` | JWT | Upload CV + analyse async |
| GET | `/api/recommendations/` | JWT | Recommandations (cosinus + skill gap) |
| GET | `/api/dashboard/stats/` | JWT | Jauge préparation, radar, timeline (agrégation) |
| GET/POST | `/api/coach/messages/` | JWT | Coach (GPT-4o via FastAPI en phase 2) |
| GET | `/api/jobs/` | JWT | Catalogue métiers |
| GET/PATCH | `/api/onboarding/` | JWT | État du wizard 1–6 |
| GET/POST/PATCH/DELETE | `/api/applications/` | JWT | Candidatures type Kanban |
| GET | `/api/market/salary-barometer/` | JWT | Veille salariale (agrégations) |
| GET | `/api/market/opportunity-heatmap/` | JWT | Opportunités géographiques |

**RBAC :** rôles `candidate`, `recruiter`, `admin` (table `Role` + liaison utilisateur) ; permissions DRF par vue ou groupes Django.

---

## 4. Moteur de recommandation multi-couches

1. **Couche vectorielle (P0)** : similarité cosinus entre `profile_embedding` et `job.embedding` (pgvector `CosineDistance`).
2. **Couche règles / skill gap** : écart `required_skills` vs compétences profil (déjà dans le moteur actuel).
3. **Couche collaborative (ALS — roadmap)** : matrice creuse utilisateurs × métiers + implicit ALS ; entraînement batch (Airflow / Celery), pas dans le MVP synchrone.

---

## 5. Microservice FastAPI (IA)

Responsabilités suggérées :

- `POST /embed/text` : texte → vecteur (Sentence-BERT).
- `POST /coach/reply` : historique + message → réponse (GPT-4o avec garde-fous).
- Santé : `/health`.

Django appelle FastAPI en **HTTP interne** (réseau Docker / VPC), avec clé API partagée.

---

## 6. Mobile Flutter

- Packages : `dio` + refresh JWT, `flutter_secure_storage` pour tokens.
- Écrans alignés sur les mêmes endpoints ; **mobile-first** pour l’onboarding et les notifications de veille marché.

---

## 7. Accessibilité (WCAG 2.1 AA)

- Contraste texte / fond ≥ 4.5:1 (bleu `#0D47A1` sur blanc : vérifier tailles < 18pt).
- Focus visible (`outline` 2px), ordre de tabulation logique.
- Formulaires : labels associés, messages d’erreur liés aux champs.
- Graphiques : données accessibles en tableau ou texte alternatif.

---

## 8. Références code dans le dépôt

| Élément | Emplacement |
|---------|-------------|
| Modèles Django | `backend/core/models.py` |
| Similarité (exemple SBERT / numpy) | `backend/core/services/sbert_similarity.py` |
| Moteur reco actuel | `backend/core/services/recommendation_engine.py` |
| Service FastAPI (squelette) | `ai-service/` |
| Design tokens React | `tailwind.config.js` |
