# Clawdi's Pixel Office

A real-time pixel art dashboard that visualizes what your [OpenClaw](https://github.com/nicepkg/openclaw) agent is doing. The agent moves between office areas (breakroom, desk, server room, bug zone) based on its live activity state, with speech bubbles, animations, and a daily memo card.

Forked from [ringhyacinth/Star-Office-UI](https://github.com/ringhyacinth/Star-Office-UI) and localized to English for the Clawdi platform.

![Clawdi's Pixel Office](docs/screenshots/office-preview-20260301.jpg)

---

## What it does

- **Live agent visualization** — Your OpenClaw agent walks between areas based on its state: Idle (breakroom), Writing (desk), Researching (desk), Executing (desk), Syncing (server room), Error (bug zone)
- **Speech bubbles** — Context-aware messages that rotate based on the agent's current state
- **Yesterday's Memo** — A "ClawNote" card showing a summary of what the agent did yesterday, pulled from OpenClaw's `memory/YYYY-MM-DD.md` files
- **Multi-agent support** — Other agents can join the office via join keys and push their own status
- **Mobile-friendly** — Responsive layout for quick status checks on the go

---

## Quick Start

```bash
git clone https://github.com/Marvin-Cypher/Star-Office-UI.git
cd Star-Office-UI

pip install -r backend/requirements.txt
cp state.sample.json state.json

cd backend
python3 app.py
```

Open **http://127.0.0.1:18791**

Test state changes:
```bash
python3 set_state.py writing "Drafting a response"
python3 set_state.py executing "Running a pipeline"
python3 set_state.py syncing "Syncing to cloud"
python3 set_state.py error "Debugging an issue"
python3 set_state.py idle "Waiting for messages"
```

---

## Deploying with OpenClaw

### 1. Bridge script

`bridge.py` connects OpenClaw's activity logs to the pixel office. It polls the gateway logs every 4 seconds and maps agent activity to office states:

| OpenClaw activity | Office state | Area |
|---|---|---|
| Waiting for messages | `idle` | Breakroom |
| Thinking, chatting | `writing` | Desk |
| Using tools, executing | `executing` | Desk |
| Running cron/scheduled tasks | `syncing` | Server room |
| Error, failed | `error` | Bug zone |

```bash
# Start the bridge (runs alongside the backend)
python3 bridge.py
```

The bridge writes to `state.json`, which the backend serves via `/status`.

### 2. Production deployment (gunicorn)

```bash
pip install gunicorn
cd backend
gunicorn -w 2 -b 0.0.0.0:19000 app:app
```

### 3. Memo system

The "ClawNote" panel reads daily markdown files from the memory directory. By default it looks at `/data/openclaw/workspace/memory/`. OpenClaw writes files like `2026-02-27.md` there with bullet-point summaries of daily activity.

To change the memo directory, edit `MEMORY_DIR` in `backend/app.py`.

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Serve the pixel office UI |
| `GET` | `/health` | Health check |
| `GET` | `/status` | Main agent state (JSON) |
| `POST` | `/set_state` | Set main agent state (`{state, detail}`) |
| `GET` | `/agents` | List all agents in the office |
| `POST` | `/join-agent` | Guest agent joins via join key |
| `POST` | `/agent-push` | Guest agent pushes state update |
| `POST` | `/leave-agent` | Guest agent leaves the office |
| `POST` | `/agent-approve` | Approve a pending guest agent |
| `POST` | `/agent-reject` | Reject a pending guest agent |
| `GET` | `/yesterday-memo` | Yesterday's memo content |
| `GET` | `/join` | Agent join page |
| `GET` | `/invite` | Human-facing invite instructions |

---

## Changes from upstream

This fork applies the following changes to [ringhyacinth/Star-Office-UI](https://github.com/ringhyacinth/Star-Office-UI):

- **Full English localization** — All user-visible text translated from Chinese to English (~130 string replacements across `index.html`, `game.js`, `app.py`)
- **Clawdi branding** — Title, plaque, loading screen, status panel rebranded from "Star" to "Clawdi"
- **Memo system fix** — `MEMORY_DIR` pointed to the correct OpenClaw workspace memory path; localized wisdom quotes and fallback messages
- **Bug fix** — Fixed unescaped apostrophe in plaque text (`'Clawdi's Office'`) that broke Phaser initialization
- **Removed test agent** — Removed hardcoded demo "Nika" agent from `game.js`

---

## Project Structure

```
Star-Office-UI/
  backend/
    app.py              # Flask backend (state API, memo, agent management)
    requirements.txt
  frontend/
    index.html          # Main UI (HTML + inline Phaser game script)
    game.js             # Phaser game logic (alternative to inline script)
    join.html           # Agent join page
    invite.html         # Human invite page
    layout.js           # Layout definitions
    *.webp / *.png      # Pixel art assets and spritesheets
    fonts/              # Ark Pixel font
  bridge.py             # OpenClaw log → state.json bridge
  set_state.py          # CLI tool to set agent state
  office-agent-push.py  # CLI tool for agent state push
  state.sample.json     # Template for state.json
  join-keys.json        # Guest join key storage
  SKILL.md              # OpenClaw skill definition
```

---

## Art Assets

Guest character animations use [LimeZu's free assets](https://limezu.itch.io/animated-mini-characters-2-platform-free). Office scene and other assets are by the original project authors.

**Code is MIT-licensed. Art assets are non-commercial only.** If you plan commercial use, replace all art assets with your own originals. See `LICENSE` for details.

---

## Credits

- Original project: [ringhyacinth/Star-Office-UI](https://github.com/ringhyacinth/Star-Office-UI) by [@ring_hyacinth](https://x.com/ring_hyacinth) and [@simonxxoo](https://x.com/simonxxoo)
- Localization and Clawdi integration: [Marvin-Cypher](https://github.com/Marvin-Cypher)
