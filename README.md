# yt-faceless

Faceless YouTube channel automation. Qwen scripts → ElevenLabs voice →
ffmpeg-assembled MP4 with B-roll → YouTube Data API upload. Run on cron
for daily/weekly publishing.

## Pricing

- **Operator-as-owner** — $0; you keep all AdSense + sponsorships
- **DFY** — $1,499/mo (we run a niche channel for the buyer; rev-split optional)
- **White-label** — $499/mo per channel for unlimited generation

## Niches that work in 2026

| Niche | Format | Monetization |
|-------|--------|--------------|
| Tax loopholes / IRS hacks | LISTICLE | High CPM ad + tax-software affiliate |
| Retirement scenarios | EXPLAINER | High CPM ad + financial-advisor referral |
| History shorts | SHORTS | Volume CPM |
| Geopolitics explainers | EXPLAINER | Mid CPM + Patreon |
| Career advice (Big-Tech focus) | LISTICLE | Mid CPM + book affiliate |

## Architecture

```
topic + format
   │
   ▼
script.py     Qwen → {title, description, tags, hook, body, outro}
   │
   ▼
TTS           ElevenLabs / Coqui / Piper → voice.mp3
   │
   ▼
assemble.py   ffmpeg: voice + B-roll loop + bg music → out.mp4
   │
   ▼
upload        YouTube Data API → publish
```

v0 ships script + assemble. ElevenLabs and YouTube uploader are stubs;
operator wires per-channel.

## Run

```powershell
cd C:\openclaw-products\yt-faceless
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .

ytfaceless script --topic "Top 5 IRS rules retirees miss" \
                  --format LISTICLE \
                  --voice "warm, authoritative" \
                  --out scripts/2026-04-29-irs-rules.md
```

## Roadmap
- [ ] ElevenLabs streaming TTS wired (voice.mp3 generation)
- [ ] Pexels stock-video picker by tag
- [ ] YouTube Data API uploader (with thumbnail)
- [ ] Title-A/B test harness
- [ ] Cron-driven daily-publish flow
- [ ] Multi-channel multiplexing
