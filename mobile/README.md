# OrientIA — application mobile (Flutter 3.x)

Structure recommandée (à initialiser avec `flutter create`) :

- `lib/core/` — thème (couleurs `#0D47A1` / `#00897B`), `dio`, intercepteur JWT, `go_router`.
- `lib/features/onboarding/` — wizard 6 étapes (aligné sur `GET/PATCH /api/onboarding/`).
- `lib/features/dashboard/` — jauge de préparation, timeline, radar (données `GET /api/dashboard/stats/`).
- `lib/features/coach/` — chat coach (messages `GET/POST /api/coach/messages/`, futur proxy FastAPI + GPT-4o).
- `lib/features/market/` — baromètre salarial & heatmap (`/api/market/*`).

Packages utiles : `dio`, `flutter_secure_storage`, `json_annotation`, `freezed` (optionnel).
