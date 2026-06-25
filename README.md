# Christian — Audio Engineer Portfolio

Generates two artifacts from a single source of truth (`data.json`):

- **`Christian_Audio_Engineer_Resume.pdf`** — 1-page resume, dark header + sky-blue accent
- **`index.html`** — single-file dark portfolio website (deploy to GitHub Pages, Netlify, or any static host)

## File layout

```
.
├── data.json              # ALL content lives here. Edit this, then rebuild.
├── build.sh               # one-shot builder (calls both python scripts)
├── build_resume.py        # data.json -> PDF (requires reportlab)
├── build_portfolio.py     # data.json -> HTML (no external deps)
├── index.html             # generated, do not edit
├── Christian_Audio_Engineer_Resume.pdf   # generated, do not edit
└── README.md
```

## Quick start (local)

```bash
# 1. install reportlab (only resume builder needs it; portfolio is dependency-free)
python3 -m venv .venv
source .venv/bin/activate
pip install reportlab

# 2. edit content
$EDITOR data.json

# 3. rebuild
./build.sh

# 4. preview
open index.html   # macOS
xdg-open index.html   # linux
python3 -m http.server 8000   # then http://localhost:8000
```

If you don't want a venv and have reportlab system-wide:
```bash
./build.sh
```

## Editing data.json

Top-level keys:

| key | type | purpose |
|-----|------|---------|
| `name` | string | Display name everywhere |
| `tagline` | string | Subtitle (e.g. "Audio Engineer / Music Producer") |
| `email`, `phone` | string | Contact. Empty = shows as placeholder |
| `location`, `secondary_location` | string | Cities |
| `availability` | string | Free text in hero |
| `links` | object | `spotify`, `soundcloud`, `linkedin`, `website` — URLs |
| `stats` | object | `streams`, `artists`, `years` — big numbers |
| `hero_lede` | string | The intro paragraph |
| `highlights` | array of strings | 3 bullet summary at top of resume |
| `projects` | array | Portfolio cards (see schema below) |
| `experience` | array | Resume + timeline (see schema below) |
| `skills` | array | Skill cards |
| `education` | object | Resume education block |
| `branding` | object | `accent` color, `bg` color |

### Project schema (portfolio card)

```json
{
  "title": "Independent R&B Single",
  "category": "Mix · Master",
  "art_label": "Mix · Before/After",
  "description": "Full mix and master...",
  "audio_embed_html": "<iframe ...></iframe>",
  "audio_url": "https://example.com/track.mp3"
}
```

**Audio embeds:** prefer `audio_embed_html` for SoundCloud / Spotify iframes. Fall back to `audio_url` for plain MP3. Leave both empty to show a placeholder.

### Experience schema (resume + timeline)

```json
{
  "when": "2022 — Present",
  "duration": "2+ years",
  "role": "Head Engineer",
  "org": "Studios in Tampa, FL & Atlanta, GA",
  "org_accent": "Tampa, FL & Atlanta, GA",
  "bullets": [
    "First responsibility",
    "Second responsibility"
  ]
}
```

## Deploy to GitHub Pages

1. Push this folder to a GitHub repo
2. Settings → Pages → Source: `Deploy from a branch` → `main` / `(root)`
3. Your site will be at `https://<username>.github.io/<repo-name>/`

For a custom domain, add a `CNAME` file with your domain.

## Rebuild after editing

```bash
./build.sh          # builds both artifacts
git add .
git commit -m "update content"
git push            # GitHub Pages rebuilds automatically (~30s)
```