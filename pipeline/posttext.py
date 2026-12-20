"""The text that goes with each post, per platform, and the posting pack: every field to fill in on each app."""

def _tags(ep: dict, platform: str) -> list[str]:
    tags = list(ep.get("hashtags", []))
    if platform == "youtube":  # #shorts once, whether or not the episode lists it
        return tags if any(t.lower() == "#shorts" for t in tags) else [*tags, "#shorts"]
    return [t for t in tags if t.lower() != "#shorts"]  # a YouTube word: means nothing on TikTok or Instagram


def post_texts(ep: dict) -> dict:
    posts = ep["posts"]
    desc = posts["description"].strip()
    plain = f"{ep['title']}\n\n{desc}"

    def caption(key: str) -> str:
        return f"{(posts.get(key) or plain).strip()}\n\n{' '.join(_tags(ep, key.split('_')[0]))}".strip()[:2200]

    return {
        "youtube_title": posts["youtube_title"][:100],
        "youtube_description": f"{desc}\n\n{' '.join(_tags(ep, 'youtube'))}".strip()[:5000],
        "youtube_tags": [t.lstrip("#") for t in _tags(ep, "tiktok")],
        "tiktok_caption": caption("tiktok_caption"),
        "instagram_caption": caption("instagram_caption"),
        "pinned_comment": posts.get("pinned_comment", "").strip(),
    }


def _block(text: str) -> str:
    return f"```\n{text}\n```"


def posting_pack(ep: dict) -> str:
    """Markdown: what to type and what to switch on, app by app. Code blocks are the parts to copy."""
    t = post_texts(ep)
    cover = ep["posts"].get("cover") or {}
    at = cover.get("at")
    frame = f"the frame at {at:g} s" if at is not None else "a frame with a clear face"
    cover_file = f"`{ep['id']}-cover.jpg`" if at is not None else "none made"
    cover_text = cover.get("text", "")
    pinned = t["pinned_comment"]
    pin_line = (f"- **Pinned comment** (post it from your account, then ⋯ → Pin):\n{_block(pinned)}" if pinned
                else "- **Pinned comment**: none")
    return "\n".join([
        f"# {ep['title']}",
        "",
        f"Video: `{ep['id']}.mp4` · Cover image: {cover_file}"
        + (f" (it says \"{cover_text}\")" if cover_text else ""),
        "",
        "## YouTube Shorts",
        "Upload in the YouTube app (+ → Upload a video) or in YouTube Studio on a computer.",
        f"- **Title**:\n{_block(t['youtube_title'])}",
        f"- **Description**:\n{_block(t['youtube_description'])}",
        f"- **Thumbnail**: in the app, tap the pencil on the preview and choose {frame}. Shorts use a frame of "
        f"the video; if your app offers to upload an image, use the cover image instead.",
        "- **Audience**: No, it's not made for kids. **Age restriction**: No.",
        "- **Altered or synthetic content**: Yes (the narrator is an AI voice).",
        f"- **Tags** (Studio → Show more → Tags):\n{_block(', '.join(t['youtube_tags']))}",
        "- **Category**: Entertainment · **Language**: English · **Comments**: On · **Remixing**: Allow",
        "- **Visibility**: Public, or Schedule for your posting time.",
        pin_line,
        "",
        "## TikTok",
        "Upload in the TikTok app (+ → Upload).",
        f"- **Caption**:\n{_block(t['tiktok_caption'])}",
        f"- **Cover**: Select cover (or Edit cover) → choose {frame}"
        + (f" → add the text \"{cover_text}\"" if cover_text else "")
        + " (or upload the cover image if your app shows that option).",
        "- **Sound**: keep the video's own sound; don't add a TikTok song (the video already has music).",
        "- **Who can watch**: Everyone · **Allow comments**: On · **Duet / Stitch**: On",
        "- **More options → AI-generated content**: On (the narrator is an AI voice).",
        "- **Disclose post content**: Off (it's not an ad).",
        pin_line,
        "",
        "## Instagram Reels",
        "Upload in the Instagram app (+ → Reel).",
        f"- **Caption**:\n{_block(t['instagram_caption'])}",
        "- **Cover**: Edit cover → Add from camera roll → the cover image (or choose "
        + frame + "). Then check the profile-grid crop: keep the text in the middle.",
        "- **Music**: don't add any (the video already has music).",
        "- **Advanced settings → Add AI label**: On (the narrator is an AI voice).",
        "- **Tag people / Add location**: leave empty. **Share to Facebook**: your choice.",
        pin_line,
        "",
        "One-time setting: Instagram → Settings → Data usage and media quality → Upload at highest quality: On.",
        "",
    ])


def main(argv: list[str]) -> int:
    """python -m pipeline.posttext <episode.json>... → the posting pack for each, one after another"""
    import json
    import sys
    from pathlib import Path

    packs = [posting_pack(json.loads(Path(p).read_text(encoding="utf-8"))) for p in argv]
    sys.stdout.write("\n---\n\n".join(packs))
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main(sys.argv[1:]))
