"""SVG templates. Each module has render(theme, mode, profile, theme_dir) -> str."""

from . import banner, divider, footer, skills, stats

# asset name → template module (render order)
TEMPLATES = {
    "divider": divider,
    "skills": skills,
    "stats": stats,
    "banner": banner,
    "footer": footer,
}
