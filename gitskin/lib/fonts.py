"""Font stacks that are safe inside GitHub-rendered SVGs.

SVGs on GitHub can't load web fonts, so we only use fonts that ship with
Windows / macOS / Linux, each with fallbacks. theme.json refers to these by key,
so an AI can never pick a font that won't render.
"""

FONT_STACKS: dict[str, str] = {
    "impact": "Impact,'Haettenschweiler','Arial Narrow Bold','Arial Black',sans-serif",
    "arial-black": "'Arial Black','Arial Bold',Gadget,Arial,sans-serif",
    "trebuchet": "'Trebuchet MS','Lucida Grande','Lucida Sans Unicode',Verdana,sans-serif",
    "verdana": "Verdana,Geneva,'DejaVu Sans',sans-serif",
    "georgia": "Georgia,'Times New Roman',Times,serif",
    "consolas": "Consolas,'SF Mono',Menlo,'DejaVu Sans Mono','Courier New',monospace",
    "courier": "'Courier New',Courier,'Liberation Mono',monospace",
    "segoe": "'Segoe UI',-apple-system,'Helvetica Neue',Arial,sans-serif",
    "comic": "'Comic Sans MS','Comic Neue','Chalkboard SE',cursive,sans-serif",
    "script": "'Segoe Script','Brush Script MT','Lucida Handwriting',cursive",
    "system-sans": "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif",
    "system-serif": "Georgia,'Times New Roman',serif",
    "system-mono": "Consolas,Menlo,'Courier New',monospace",
}


def font_stack(key: str) -> str:
    """Return the CSS font-family stack for a font key, or raise ValueError."""
    if key not in FONT_STACKS:
        raise ValueError(f"Unknown font key {key!r}. Use one of: {', '.join(FONT_STACKS)}")
    return FONT_STACKS[key]
