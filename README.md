# Elephant Haven — Sanctuary Re-ID

A rescued-elephant sanctuary system with two role-based sites over one backend:

- **Visitor site** (`/`) — browse the herd, **identify an elephant by photo**
  (native device camera), and read each individual's rich profile.
- **Keeper Station** (`/admin`) — the re-ID workbench (detect → label → search)
  plus a profile editor for each elephant.

Upload a photo → **YOLOv12** detects every elephant → click one to **label it**
or **search** the catalogue for its closest match by visual re-identification.
Embeddings come from **`conservationxlabs/miewid-msv3`** (512-dim wildlife re-ID
model); matches are ranked by cosine similarity.

```
photo ──/detect──▶ YOLOv12 boxes ──click──┬─ /enroll ─▶ MiewID 512-d ─▶ catalogue (JSON)
                                           └─ /search ─▶ MiewID 512-d ─▶ cosine ranked matches
```

- **backend/** — Python · FastAPI · PyTorch (CUDA) · Ultralytics · Transformers
- **frontend/** — Next.js (App Router) · React 19 · Tailwind CSS v4

## Run it (two terminals)

**1. Backend** (http://localhost:8000)
```bash
cd backend
python -m venv .venv && .venv\Scripts\activate          # Windows
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
`--host 0.0.0.0` lets phones/laptops on the same network reach the API; drop it
for a localhost-only run.
First run downloads the YOLO + MiewID weights (a few hundred MB).
See [backend/README.md](backend/README.md) for CPU install and env vars
(`DEVICE=cpu` if a small GPU runs out of memory).

**2. Frontend** (http://localhost:3000)
```bash
cd frontend
npm install
npm run dev          # add -- -H 0.0.0.0 to expose it on the network
```
By default the frontend auto-detects the backend at the **same host** on port
8000, so it works both on `localhost` and over the LAN with no config. To pin a
specific backend, set `NEXT_PUBLIC_API_BASE` in `frontend/.env.local`.

### Use it on your phone (same Wi-Fi)

1. Start the backend with `--host 0.0.0.0` and the frontend with `-H 0.0.0.0`.
2. Find the computer's LAN IP (e.g. `192.168.1.39`) and open
   `http://<that-ip>:3000` on the phone. The app talks to `:8000` on the same
   IP automatically; CORS and the dev HMR socket are already configured for
   private-network origins.

## How to use

**Keeper Station (`/admin`)**
1. Drop or shoot photos &mdash; **several at once is fine**. Each is detected in
   parallel and shown in a strip; click a thumbnail to switch between them.
   Detected elephants are outlined and clickable.
2. Click one, then **Add a label** (stores it, grouped by individual) or
   **Search for a match** (ranks the catalogue by similarity).
3. Open a catalogue card → **Edit profile** to author the elephant's story.

**Visitor site (`/`)**
1. Browse/search the herd grid; tap a card for the full profile.
2. **Take a photo** (opens the device's native camera) or **upload several at
   once** to identify live elephants; a lone elephant is matched automatically,
   and each photo's best match links straight to its profile.

## Elephant profiles & custom markdown

Each profile has Name, Birth/Rescue dates, a media gallery, and three markdown
sections (**Origin Story**, **Personality & Quirks**, **Keeper's Log**). Beyond
standard markdown, three custom shortcodes render rich inline UI:

```
::icon{name="banana" text="Favorite treat"}::          → inline icon chip
::image-wrap{src="…" position="right" caption="…"}::    → text-wrapping image
::keeper-quote{author="Lek"} "She loves the mud." ::    → pull-quote block
```

Implemented as a remark plugin (`frontend/lib/remark-shortcodes.ts`) mapping to
React components (`frontend/components/markdownComponents.tsx`). Profiles persist
to `backend/data/profiles.json`; uploaded story images live in
`backend/data/media/` (served at `/media`).

**Profile API:** `GET /catalog`, `GET /profile/{label}`, `PUT /profile/{label}`,
`POST /profile/{label}/media`.

## Notes

- **Re-ID quality:** verified end-to-end — the same individual scores ~1.00,
  different individuals ~0.26–0.39, on CUDA (GTX-class GPU).
- **transformers is pinned to 4.49.0** — the MiewID remote code is incompatible
  with the transformers 5.x weight loader.
- Design system lives in [PRODUCT.md](PRODUCT.md) and [DESIGN.md](DESIGN.md).
