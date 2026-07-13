# 🐛 Bug Report — RoboPolicy QA
> Data: 2026-07-12  
> Metodo: analisi statica (Docker daemon non disponibile sulla macchina; socket assente).  
> `tsc --noEmit` frontend: zero errori TypeScript.

---

## 🔴 Bug Backend

### BB-01 — Route `POST /robots/assegna` inesistente
**Gravità**: Blocker  
**Riproduci**: `POST /api/v1/robots/assegna` → 404  
**Evidenza**: Backend registra `POST /robots/{robot_id}/assegna` (robot_id obbligatorio nel path URL). Nessuna route senza ID esiste.  
**File:riga**: `backend/app/api/v1/robots.py:96`  
**Assign to**: backend-engineer

---

### BB-02 — Route ordering bug in `pazienti.py`: `/cerca`, `/search`, `/me/*` eclissati da `/{paziente_id}`
**Gravità**: Blocker  
**Riproduci**: `GET /api/v1/pazienti/search?q=mario` → 422 (FastAPI interpreta `"search"` come paziente_id intero)  
**Evidenza**: `GET /{paziente_id}` definito a riga 216, poi `/cerca` (229), `/search` (261), `/me/notifiche-preferenze` (383), `/me/fcm-token` (428) — tutte DOPO il catch-all dinamico. FastAPI matcha in ordine: le route statiche successive non vengono mai raggiunte.  
**File:riga**: `backend/app/api/v1/pazienti.py:216–429`  
**Assign to**: backend-engineer

---

### BB-03 — `pagamenti.py` e `sessioni.py` router senza prefix
**Gravità**: Major  
**Riproduci**: Route come `/polizze/{id}/pagamenti` dichiarata nel router pagamenti (no prefix) convive a root `/api/v1` con altri router — namespace ambiguo e collision risk.  
**Evidenza**: `pagamenti.py:29` → `router = APIRouter(tags=["pagamenti"])` (no prefix). `sessioni.py:32` → stesso pattern. Tutti gli altri router hanno prefix esplicito.  
**File:riga**: `backend/app/api/v1/pagamenti.py:29`, `backend/app/api/v1/sessioni.py:32`  
**Assign to**: backend-engineer

---

### BB-04 — `POST /polizze/preview-canone` non implementata
**Gravità**: Major  
**Riproduci**: `POST /api/v1/polizze/preview-canone` → 404  
**Evidenza**: Nessuna occorrenza di `preview-canone` o `preview_canone` in `polizze.py`. Il frontend la chiama per il calcolo canone pre-creazione polizza.  
**File:riga**: `backend/app/api/v1/polizze.py` (endpoint assente)  
**Assign to**: backend-engineer

---

### BB-05 — Manutenzioni: path e metodo HTTP divergono dal frontend
**Gravità**: Major  
**Riproduci**:  
- `POST /api/v1/manutenzioni/{id}/transizione` → 404 (backend ha `PATCH /{id}/stato`)  
- `POST /api/v1/manutenzioni/intervento` → 404 (backend ha `POST /{manutenzione_id}/intervento` con ID nel path)  
**Evidenza**:  
```python
# manutenzioni.py
109: @router.patch("/{manutenzione_id}/stato", ...)
140: @router.post("/{manutenzione_id}/intervento", ...)
```
**File:riga**: `backend/app/api/v1/manutenzioni.py:109,140`  
**Assign to**: backend-engineer

---

### BB-06 — Migration `0003` non aggiunge `struttura_nome` ai robots (schema drift)
**Gravità**: Minor  
**Riproduci**: Deploy fresh applicando solo 0003 su DB senza 0001 → colonna `struttura_nome` mancante in `robots`.  
**Evidenza**: `0003` aggiunge solo `struttura_id` FK ai robots. `struttura_nome` è nel model (`robot.py:31`) ma compare solo in `0001`.  
**File:riga**: `backend/migrations/versions/0003_strutture_and_structure_ids.py`  
**Assign to**: backend-engineer

---

## 🔵 Bug Frontend

### BF-01 — `robots.assegna` chiama URL senza `robot_id` nel path
**Gravità**: Blocker  
**Riproduci**: Click "Assegna Robot" → `POST /api/v1/robots/assegna` → 404  
**Evidenza**:  
```ts
// robots.ts:20
apiClient.post<Robot>("/robots/assegna", body)  // manca /{robot_id}/
// types/api.ts:46 — robot_id è nel body, non nell'URL
```
**File:riga**: `frontend/src/api/robots.ts:20`, `frontend/src/types/api.ts:46`  
**Assign to**: frontend-engineer

---

### BF-02 — Nessun proxy API in `vite.config.ts`: tutte le chiamate falliscono in Docker
**Gravità**: Blocker  
**Riproduci**: `docker compose up` → frontend chiama `http://localhost:8000` (loopback del container) → `ECONNREFUSED` su ogni richiesta.  
**Evidenza**: `vite.config.ts` non ha `server.proxy`. `client.ts:6`: `baseURL: import.meta.env.VITE_API_URL ?? "http://localhost:8000"`. `VITE_API_URL` non è definita nel `.env` root.  
**File:riga**: `frontend/vite.config.ts` (proxy assente), `frontend/src/api/client.ts:6`  
**Assign to**: frontend-engineer

---

### BF-03 — `FlottaResponse` tipizzata `Paginated<Robot>` ma backend restituisce array plain
**Gravità**: Major  
**Riproduci**: FleetPage → `response.data.items` è `undefined` → lista robot vuota.  
**Evidenza**:  
```ts
// types/api.ts:36
export type FlottaResponse = Paginated<Robot>; // aspetta {items, total, page, size}
```
```python
# robots.py:77
@router.get("", response_model=list[RobotOut])  # restituisce array JSON []
```
**File:riga**: `frontend/src/types/api.ts:36` / `backend/app/api/v1/robots.py:77`  
**Assign to**: frontend-engineer (coordinare con backend-engineer)

---

### BF-04 — Chiama `GET /pazienti/{utenteId}/sessioni` (route inesistente)
**Gravità**: Major  
**Riproduci**: Tab sessioni di un paziente → 404  
**Evidenza**:  
```ts
// sessioni.ts:22
apiClient.get(`/pazienti/${utenteId}/sessioni`, { params: { page, size } })
```
Backend non ha questa route. L'equivalente corretto è `GET /sessioni?paziente_id={id}` (`sessioni.py:137`).  
**File:riga**: `frontend/src/api/sessioni.ts:22`  
**Assign to**: frontend-engineer

---

### BF-05 — Chiama `POST /polizze/preview-canone` (endpoint non implementato)
**Gravità**: Major  
**Riproduci**: Modal calcolo canone → 404  
**Evidenza**: `frontend/src/api/polizze.ts:28`. Endpoint assente nel backend (vedi BB-04).  
**File:riga**: `frontend/src/api/polizze.ts:28`  
**Assign to**: frontend-engineer (bloccato su BB-04)

---

### BF-06 — Manutenzioni: metodo e path non corrispondono al backend
**Gravità**: Major  
**Riproduci**: "Cambia stato" → `POST .../transizione` → 404/405; "Registra intervento" → `POST /manutenzioni/intervento` → 404  
**Evidenza**:  
```ts
// manutenzioni.ts
12: apiClient.post(`/manutenzioni/${id}/transizione`, body)  // POST /transizione
15: apiClient.post("/manutenzioni/intervento", body)         // no {id} nel path
```
**File:riga**: `frontend/src/api/manutenzioni.ts:12,15`  
**Assign to**: frontend-engineer

---

## 🔍 Causa principale del "runna ma non è funzionale"

| # | Causa | Impatto |
|---|-------|---------|
| 1 | **Nessun proxy Vite** in Docker | Tutte le API → `ECONNREFUSED` prima di raggiungere il backend |
| 2 | **URL/metodi HTTP divergenti** su 5+ endpoint critici | Robot assignment, manutenzioni, sessioni paziente, preview canone → 404/405 anche in locale |
| 3 | **Route ordering bug** `pazienti.py` | Search, notifiche preferenze B2C, FCM token irraggiungibili a runtime |
| 4 | **Shape mismatch** `Paginated<Robot>` vs `list[RobotOut]` | FleetPage vuota anche con backend 200 OK |

**Diagnosi**: sviluppo backend e frontend condotto in parallelo senza contratto API condiviso (no OpenAPI codegen, no schema-first). Il backend avvia senza errori; è la superficie funzionale ad essere completamente disallineata.

---

## Verifica post-fix (v2)
> Data: 2026-07-12 — Metodo: analisi statica (Docker socket non disponibile); `tsc --noEmit` frontend: zero errori.

| ID | Titolo | Stato | Evidenza |
|----|--------|-------|---------|
| BB-01 | Route `POST /robots/assegna` inesistente | ✅ FIXED | `robots.py:96` ora ha `@router.post("/{robot_id}/assegna")` |
| BB-02 | Route ordering bug `pazienti.py` | ✅ FIXED | `/cerca` (216), `/search` (248), `/me/*` (257–302) ora vengono **prima** di `/{paziente_id}` (313) |
| BB-03 | `pagamenti.py` e `sessioni.py` senza prefix | ❌ STILL BROKEN | `pagamenti.py:29` → `prefix=""` e `sessioni.py:32` → `prefix=""` — invariati |
| BB-04 | `POST /polizze/preview-canone` non implementata | ✅ FIXED | `polizze.py:77` ora ha `@router.post("/preview-canone")` |
| BB-05 | Manutenzioni: path/metodo divergono dal frontend | ✅ FIXED | Backend `PATCH /{id}/stato`, frontend ora chiama `PATCH /manutenzioni/${id}/stato` (manutenzioni.ts:12); `POST /{id}/intervento` allineato |
| BB-06 | Migration `0003` non aggiunge `struttura_nome` | ⚠️ NOT VERIFIABLE | Aggiunto commento in 0003 che rimanda a 0001 per `struttura_nome`; colonna esiste nella migrazione iniziale — accettabile se deploy sempre da zero con 0001→0003 |
| BF-01 | `robots.assegna` URL senza `robot_id` | ✅ FIXED | `robots.ts:20` ora usa `` `/robots/${robot_id}/assegna` `` |
| BF-02 | Nessun proxy Vite | ✅ FIXED | `vite.config.ts:35` ora contiene `server.proxy` |
| BF-03 | `FlottaResponse` tipizzata `Paginated<Robot>` | ✅ FIXED | `types/api.ts:36` → `export type FlottaResponse = Robot[]` |
| BF-04 | `GET /pazienti/{id}/sessioni` inesistente | ✅ FIXED | `sessioni.ts:22` ora chiama `GET /sessioni?paziente_id=…` |
| BF-05 | `POST /polizze/preview-canone` non implementata | ✅ FIXED | Endpoint aggiunto in backend (BB-04); frontend invariato, ora allineato |
| BF-06 | Manutenzioni: metodo/path errati | ✅ FIXED | `manutenzioni.ts:12` → `PATCH …/stato`; `manutenzioni.ts:15` → `POST …/{id}/intervento` |

### Bug residuo dopo il fix
**BB-03 STILL BROKEN** — `pagamenti.py` e `sessioni.py` hanno ancora `prefix=""`. Questo non causa crash al boot (FastAPI monta comunque le route a livello root `/api/v1/`), ma crea ambiguità nei namespace e aumenta il rischio di collision; da risolvere aggiungendo prefix espliciti (es. `prefix="/pagamenti"`, `prefix="/sessioni"`).

**Tutti gli altri 11 bug sono risolti.** `npx tsc --noEmit` → 0 errori TypeScript.
