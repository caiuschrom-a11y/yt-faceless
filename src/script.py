"""Generate a faceless YouTube video script via Qwen.

Three formats supported:
  SHORTS    — 30-60s vertical, hook-first, single-topic
  LISTICLE  — 5-10 min, "Top N <thing>"
  EXPLAINER — 8-15 min deep dive
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "qwen3-30b"


@dataclass
class Script:
    title: str               # SEO-tuned title
    description: str         # YouTube description with timestamps
    tags: list[str]
    hook: str                # First 3-5 seconds
    body: str                # The narration
    outro: str               # CTA + sub button
    target_duration_s: int


PROMPT = """You write faceless YouTube video scripts.

Output STRICT JSON:
{
  "title": "click-worthy <60 chars",
  "description": "200-400 char description with primary keyword in first 150",
  "tags": ["10-15 SEO tags"],
  "hook": "first 5 seconds, hooks the viewer",
  "body": "narration body. Use SHORT punchy sentences. Vary sentence length.",
  "outro": "5-second wrap + CTA"
}

Rules:
- No clickbait that doesn't deliver. Title must be earned by content.
- No "in this video, we will explore..." — kill the meta-commentary.
- Lead with the most surprising fact / strongest claim.
- Conversational tone. Read out loud during writing.
- For SHORTS: total length under 60 seconds (~150 words).
- For LISTICLE: 5-10 min (~750-1500 words). Number every item.
- For EXPLAINER: 8-15 min (~1200-2200 words). Hook → context → 3-5 specifics → payoff.
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def generate(*, topic: str, format_type: str = "LISTICLE", channel_voice: str = "calm, factual",
             client: OpenAI | None = None) -> Script:
    c = client or OpenAI(base_url=DEFAULT_BASE_URL, api_key="lm-studio")
    target = {"SHORTS": 50, "LISTICLE": 480, "EXPLAINER": 720}.get(format_type, 480)

    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {"role": "system", "content": PROMPT + f"\n\nChannel voice: {channel_voice}"},
            {"role": "user", "content": f"Format: {format_type}\nTopic: {topic}\n"
                                          f"Target duration: ~{target}s"},
        ],
        max_tokens=4000, temperature=0.6,
        response_format={"type": "json_object"},
    )
    text = (resp.choices[0].message.content or "").strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    data = json.loads(text)
    return Script(
        title=str(data.get("title", topic))[:100],
        description=str(data.get("description", ""))[:5000],
        tags=list(data.get("tags", []))[:30],
        hook=str(data.get("hook", "")),
        body=str(data.get("body", "")),
        outro=str(data.get("outro", "")),
        target_duration_s=target,
    )
