"""The text that goes with each post, per platform."""


def post_texts(ep: dict) -> dict:
    tags = " ".join(ep.get("hashtags", []))
    desc = ep["posts"]["description"].strip()
    caption = f"{ep['title']}\n\n{desc}\n\n{tags}".strip()
    return {
        "youtube_title": ep["posts"]["youtube_title"][:100],
        "youtube_description": f"{desc}\n\n{tags} #shorts".strip()[:5000],
        "youtube_tags": [t.lstrip("#") for t in ep.get("hashtags", [])],
        "tiktok_caption": caption[:2200],
        "instagram_caption": caption[:2200],
    }


def posting_pack(ep: dict) -> str:
    t = post_texts(ep)
    return (
        f"=== {ep['id']} ===\n\n"
        f"--- YouTube title ---\n{t['youtube_title']}\n\n"
        f"--- YouTube description ---\n{t['youtube_description']}\n\n"
        f"--- TikTok caption ---\n{t['tiktok_caption']}\n\n"
        f"--- Instagram caption ---\n{t['instagram_caption']}\n\n"
        "Audience: NOT made for kids.\n"
    )
