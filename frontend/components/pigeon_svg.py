"""Reusable pigeon emoji component with gold tint."""


PIGEON_EMOJI = "🕊️"

# NOTE ON INDENTATION — read before editing this file:
# Every multi-line string below is written FLUSH-LEFT (no leading spaces on
# any line), even though that looks inconsistent with the surrounding
# Python code. This is required, not a style choice: Streamlit's
# st.markdown() runs content through a Markdown parser before applying
# unsafe_allow_html — any line starting with 4+ spaces gets treated as a
# Markdown code block and rendered as literal visible text instead of
# parsed HTML. textwrap.dedent() does NOT reliably fix this once CSS or
# other flush-left content gets interpolated into the string, because
# dedent only strips whitespace common to EVERY line — a single
# already-flush-left line (like "<style>") drops that common minimum to
# zero. Flush-left source is the only fix that's robust either way.

PIGEON_EMOJI_CSS = """
<style>
.pigeon-emoji {
display: inline-block;
animation: pigeonIdle 3.4s ease-in-out infinite;
/* Gold tint using CSS filters */
filter: sepia(1) saturate(5) hue-rotate(-20deg) brightness(1.2);
}
@keyframes pigeonIdle {
0%, 100% { transform: translateY(0) rotate(0deg); }
50% { transform: translateY(-2px) rotate(-2deg); }
}
</style>
"""


def render_pigeon_emoji(size: int = 60, css_class: str = "pigeon-emoji") -> str:
    """Render the pigeon emoji at a given size with gold tint."""
    html = f"""<div class="{css_class}" style="font-size: {size}px; width: {size}px; height: {size}px; display: flex; align-items: center; justify-content: center;">
{PIGEON_EMOJI}
</div>
{PIGEON_EMOJI_CSS}"""
    return html.strip()


def render_pigeon_emoji_inline(size: int = 60) -> str:
    """Render pigeon emoji without extra wrapper for inline use (includes CSS)."""
    html = f"""<div style="font-size: {size}px; display: inline-block; vertical-align: middle; filter: sepia(1) saturate(5) hue-rotate(-20deg) brightness(1.2);">
{PIGEON_EMOJI}
</div>
{PIGEON_EMOJI_CSS}"""
    return html.strip()


def render_pigeon_emoji_raw(size: int = 60) -> str:
    """Render only the pigeon emoji (no wrapper, no CSS) for embedding in 3D objects with gold tint."""
    html = f"""<span style="font-size: {size}px; display: block; line-height: 1; filter: sepia(1) saturate(5) hue-rotate(-20deg) brightness(1.2);">{PIGEON_EMOJI}</span>"""
    return html.strip()
