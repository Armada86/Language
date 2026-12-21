"""Works out where a new word belongs and what it means, using Claude.

Needs ANTHROPIC_API_KEY (Streamlit secret or environment variable). Optional
ANTHROPIC_MODEL overrides the model.
"""
import json
import os

import streamlit as st

DEFAULT_MODEL = "claude-opus-5-5"

# Categories that are shown as tables / fixed content rather than word lists.
NOT_ADDABLE = {"pronouns", "possessive", "demonstratives"}


def _secret(name):
    value = os.environ.get(name)
    if not value:
        try:
            value = st.secrets[name]
        except Exception:
            value = None
    return value or None


def available() -> bool:
    return bool(_secret("ANTHROPIC_API_KEY"))


def _schema(slugs):
    return {
        "type": "object",
        "properties": {
            "term": {"type": "string"},
            "translation": {"type": "string"},
            "category": {"type": "string", "enum": slugs},
            "notes": {"type": "string"},
        },
        "required": ["term", "translation", "category", "notes"],
        "additionalProperties": False,
    }


def build_prompt(language: str, categories: list) -> str:
    listing = "\n".join(f"- {c['slug']}: {c['name']} (group: {c['group']})" for c in categories)
    return f"""You file new vocabulary for a {language} learner's word repository.
The user types one {language} word or phrase (sometimes in English, or with missing accents).
Return:
- term: the correct {language} form, with accents. Use the dictionary form: infinitive for verbs,
  singular without an article for nouns, masculine singular for adjectives. Keep phrases as typed (fixing spelling).
- translation: the short English meaning; a few comma-separated meanings at most.
- category: the single best-fitting slug from the list below.
- notes: for verbs only, the present tense in exactly this format (use j' before a vowel or silent h):
  "Present: je X · tu X · il X · elle X · nous X · vous X · ils/elles X". Otherwise an empty string.

Categories:
{listing}

Sports, objects, places and other things that are not covered by a more specific category go in "nouns".
Short fixed expressions, greetings and anything that fits nowhere else go in "words"."""


def classify_word(word: str, language: str, categories: list, client=None) -> dict:
    """categories: [{'slug','name','group'}]. Returns {'term','translation','category','notes'}."""
    cats = [c for c in categories if c["slug"] not in NOT_ADDABLE]
    slugs = [c["slug"] for c in cats]
    if client is None:
        import anthropic
        client = anthropic.Anthropic(api_key=_secret("ANTHROPIC_API_KEY"))
    response = client.messages.create(
        model=_secret("ANTHROPIC_MODEL") or DEFAULT_MODEL,
        max_tokens=2000,
        system=build_prompt(language, cats),
        messages=[{"role": "user", "content": word}],
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": _schema(slugs)}},
    )
    if response.stop_reason == "refusal":
        raise ValueError("The AI declined to classify this word.")
    text = next((b.text for b in response.content if b.type == "text"), "")
    data = json.loads(text)
    if data["category"] not in slugs or not data["term"].strip() or not data["translation"].strip():
        raise ValueError("The AI returned an incomplete answer.")
    return data
