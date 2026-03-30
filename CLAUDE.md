# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Structure

This repo contains two independent projects:

- **`lei-portal/`** — Next.js marketing website for Harvora (SaaS consulting brand)
- **`mail_assistant_app/`** — Flutter Android app + Python backend voice-to-email assistant

---

## LEI-PORTAL (Next.js)

### Commands
```bash
cd lei-portal
npm run dev      # Dev server on :3000
npm run build    # Production build
npm run lint     # ESLint
```

No test suite configured.

### Stack
- Next.js 16 App Router, React 19, TypeScript 5
- Tailwind CSS v4
- Resend (email via `/app/api/contact/route.ts`)
- Google Analytics 4

### Architecture
Pages live under `app/` using the App Router convention. Shared UI is in `app/components/`. The only backend route is `app/api/contact/` which sends email via Resend. SEO is handled via `app/robots.ts` and `app/sitemap.ts`.

---

## MAIL-ASSISTANT-APP (Flutter + Python)

### Environment
- OS: Windows, device: Pixel 6 via adb
- Backend server IP: `192.168.50.72:8000`
- Local LLM: Ollama with `gemma3:latest`

### Commands

**Flutter (frontend):**
```bash
cd mail_assistant_app
flutter run              # Run on connected Android device
flutter build apk        # Build APK
flutter analyze          # Dart static analysis
flutter test             # Widget tests
```

**Python (backend):**
```bash
cd mail_assistant_app/server
pip install -r requirements.txt
python app.py            # HTTP server on port 8000
```

### Stack
- Flutter/Dart app (`lib/main.dart`) — UI in Chinese
- Python `BaseHTTPRequestHandler` server (`server/app.py`)
- Faster Whisper for speech-to-text (multilingual: Chinese/English/Japanese)
- Ollama + Gemma3 for LLM email drafting and summarization
- Gmail API with OAuth2 for send/read

### Architecture
The Flutter app records audio and sends `.wav` files to the Python server via HTTP. The server transcribes with Whisper, drafts email content using Ollama, and sends/reads mail through the Gmail API. All config (server IP, model name) is hardcoded.

### Development Rules (from `agents.md`)
- Make minimal changes
- Keep current UI structure unless explicitly asked
- Implement one step at a time
- After changes, run `flutter analyze` and report what changed
