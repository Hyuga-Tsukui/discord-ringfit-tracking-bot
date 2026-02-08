import json
import logging
import mimetypes
import os
import time

import discord
from google import genai
from google.genai import types
from google.genai.errors import ServerError
from pydantic import BaseModel

from sheets import write_record

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s"
)

logger = logging.getLogger(__name__)

DISCORD_TOKEN = os.environ["DISCORD_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

MODEL = "gemini-2.5-flash"


class ExerciseMetrics(BaseModel):
    activity_seconds: int | None
    calories_kcal: float | None
    distance_km: float | None


SYSTEM_INSTRUCTION = (
    "Extract totals from the image and output ONLY JSON that matches the schema. "
    "activity_seconds: convert X minutes Y seconds into seconds. "
    "calories_kcal: number in kcal. "
    "distance_km: number in km. "
    "If unreadable, use null."
)

ai = genai.Client(api_key=GEMINI_API_KEY)

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)


def extract_any_text(resp) -> str:
    logger.info("start extract_any_text")
    t = (getattr(resp, "text", None) or "").strip()
    if t:
        return t
    cands = getattr(resp, "candidates", None) or []
    if not cands:
        return ""
    content = getattr(cands[0], "content", None)
    parts = getattr(content, "parts", None) or []
    texts = []
    for p in parts:
        pt = (getattr(p, "text", None) or "").strip()
        if pt:
            texts.append(pt)
    return "\n".join(texts).strip()


def call_gemini_with_retry(image_bytes, ct, retries=3):
    logger.info("start call_gemini_with_retry")
    for i in range(retries):
        try:
            return ai.models.generate_content(
                model=MODEL,
                contents=[types.Part.from_bytes(data=image_bytes, mime_type=ct)],
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",
                    response_schema=ExerciseMetrics,
                    temperature=0.0,
                    max_output_tokens=512,
                ),
            )

        except ServerError:
            if i == retries - 1:
                raise

            time.sleep(2**i)


@client.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return
    if not client.user.mentioned_in(message):
        return
    if not message.attachments:
        return

    attachment = message.attachments[0]

    ct = attachment.content_type
    if ct is None:
        ct, _ = mimetypes.guess_type(attachment.filename)
    if not (ct and ct.startswith("image/")):
        return

    image_bytes = await attachment.read()

    resp = call_gemini_with_retry(image_bytes, ct)
    logger.info(f"Gemini response: {resp!r}")

    try:
        parts = getattr(resp, "parts", None) or []
        if not parts or len(parts) == 0:
            raise ValueError("no_parts_in_response")

        text = parts[0].text if hasattr(parts[0], "text") else None

        if not text:
            raise ValueError("empty_text_in_response_parts")

        obj = json.loads(text)

        for k in ("activity_seconds", "calories_kcal", "distance_km"):
            if k not in obj:
                raise ValueError(f"missing_key:{k}")

        write_record(obj)

        await message.reply(content=text)

    except Exception as e:
        finish_reason = None
        try:
            cands = getattr(resp, "candidates", None) or []
            finish_reason = getattr(cands[0], "finish_reason", None) if cands else None
        except Exception:
            pass

        err = {
            "error": "failed_to_parse_json",
            "detail": str(e)[:200],
            "finish_reason": str(finish_reason) if finish_reason is not None else None,
        }
        await message.reply(json.dumps(err, ensure_ascii=False, separators=(",", ":")))


client.run(DISCORD_TOKEN)
