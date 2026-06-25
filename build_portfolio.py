"""Build portfolio.html from data.json.

Usage:
    python build_portfolio.py
    python build_portfolio.py --data custom_data.json --out dist/index.html
"""
import argparse
import json
from pathlib import Path
from html import escape


def esc(s):
    return escape(s) if s else ""


def render_audio_slot(project):
    """Render audio embed: prefer raw embed html (e.g. soundcloud iframe), else audio url, else placeholder."""
    embed = project.get("audio_embed_html", "").strip()
    url = project.get("audio_url", "").strip()

    if embed:
        return f'<div class="audio-slot">{embed}</div>'
    if url:
        return f'<div class="audio-slot"><audio controls preload="none" src="{esc(url)}"></audio></div>'
    return '<div class="audio-slot">▢ Audio embed — to be added</div>'


def render(data):
    name = esc(data["name"])
    tagline = esc(data["tagline"])
    email = esc(data.get("email", ""))
    phone = esc(data.get("phone", ""))
    location = esc(data.get("location", ""))
    secondary = esc(data.get("secondary_location", ""))
    availability = esc(data.get("availability", ""))
    links = data.get("links", {})
    stats = data.get("stats", {})
    stats_labels = data.get("stats_labels", {})
    lede = esc(data.get("hero_lede", ""))

    accent = esc(data.get("branding", {}).get("accent", "#38bdf8"))
    bg = esc(data.get("branding", {}).get("bg", "#0b1220"))

    # nav
    contact_link = f'mailto:{email}' if email else "#contact"
    has_email = bool(email)

    # meta row
    meta_parts = []
    if location:
        meta_parts.append(location)
    if secondary:
        meta_parts.append(secondary)
    if availability:
        meta_parts.append(availability)
    meta_html = ""
    for i, p in enumerate(meta_parts):
        if i:
            meta_html += '<span class="sep">·</span>'
        meta_html += f'<span>{esc(p)}</span>'

    # stats
    stats_keys = ["streams", "artists", "years"]
    stats_html = ""
    for k in stats_keys:
        if k in stats:
            stats_html += f"""
      <div class="stat">
        <div class="num">{esc(stats[k])}</div>
        <div class="label">{esc(stats_labels.get(k, k.title()))}</div>
      </div>"""

    # projects
    projects_html = ""
    for proj in data.get("projects", []):
        placeholder = "" if (proj.get("audio_embed_html") or proj.get("audio_url")) else ' <span class="placeholder-tag">Placeholder</span>'
        projects_html += f"""
      <article class="work-card">
        <div class="work-art"><span class="placeholder-label">{esc(proj.get('art_label', ''))}</span></div>
        <div class="work-body">
          <h3 class="work-title">{esc(proj['title'])}{placeholder}</h3>
          <div class="work-meta">{esc(proj.get('category', ''))}</div>
          <p>{esc(proj.get('description', ''))}</p>
          {render_audio_slot(proj)}
        </div>
      </article>"""

    # experience
    exp_html = ""
    for item in data.get("experience", []):
        when_parts = [item.get("when", "")]
        if item.get("duration"):
            when_parts.append(item.get("duration"))
        when_html = "<br/>".join(esc(p) for p in when_parts if p)

        org_accent_html = ""
        if item.get("org_accent"):
            org_accent_html = f' <span class="accent-text">{esc(item["org_accent"])}</span>'

        bullets_html = ""
        for b in item.get("bullets", []):
            bullets_html += f"<li>{esc(b)}</li>"

        exp_html += f"""
      <div class="timeline-item">
        <div class="timeline-when">{when_html}</div>
        <div class="timeline-where">
          <h3 class="timeline-role">{esc(item['role'])}</h3>
          <div class="timeline-org">{esc(item.get('org', ''))}{org_accent_html}</div>
          <ul class="timeline-bullets">{bullets_html}</ul>
        </div>
      </div>"""

    # skills
    skills_html = ""
    for s in data.get("skills", []):
        skills_html += f"""
      <div class="skill-card">
        <h3>{esc(s['title'])}</h3>
        <p>{esc(s.get('body', ''))}</p>
      </div>"""

    # contact links
    def contact_link_row(label, value, href, show_placeholder=False):
        ph = ' <span class="placeholder-tag">Placeholder</span>' if show_placeholder else ""
        return f"""
        <a class="contact-link" href="{esc(href)}" {"target=\"_blank\" rel=\"noopener\"" if href.startswith("http") else ""}>
          <span class="label">{esc(label)}</span>
          <span class="value">{value}{ph}</span>
        </a>"""

    contact_links_html = ""
    if email:
        contact_links_html += contact_link_row("Email", esc(email), f"mailto:{email}")
    if links.get("spotify"):
        contact_links_html += contact_link_row("Spotify", "Artist profile →", links["spotify"])
    else:
        contact_links_html += contact_link_row("Spotify", "Artist profile →", "#", show_placeholder=True)
    if links.get("soundcloud"):
        contact_links_html += contact_link_row("SoundCloud", "Tracks & mixes →", links["soundcloud"])
    else:
        contact_links_html += contact_link_row("SoundCloud", "Tracks & mixes →", "#", show_placeholder=True)
    if links.get("linkedin"):
        contact_links_html += contact_link_row("LinkedIn", "Connect →", links["linkedin"])
    else:
        contact_links_html += contact_link_row("LinkedIn", "Connect →", "#", show_placeholder=True)

    # contact block copy
    contact_copy = f"""<h3>Currently available for freelance and full-time engineering roles.</h3>
        <p>For session inquiries, mix/master projects, or full-time opportunities, reach out directly. Replies usually within 24 hours.</p>"""
    cta_btn = ""
    if has_email:
        cta_btn = f'<a href="mailto:{email}" class="btn primary">Email {name}</a>'

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{name} — {tagline}</title>
<meta name="description" content="Portfolio of {name}, audio engineer and music producer. {esc(lede)}" />
<style>
  :root {{
    --bg: {bg};
    --bg-elev: #111a2e;
    --bg-card: #0f172a;
    --ink: #e6edf6;
    --ink-muted: #94a3b8;
    --ink-faint: #64748b;
    --accent: {accent};
    --accent-soft: #0ea5e9;
    --rule: rgba(148, 163, 184, 0.18);
    --rule-strong: rgba(148, 163, 184, 0.32);
    --font-sans: ui-sans-serif, -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    --font-display: ui-sans-serif, -apple-system, "Inter", "Segoe UI", sans-serif;
    --font-mono: ui-monospace, "JetBrains Mono", "SF Mono", Menlo, Consolas, monospace;
    --maxw: 1080px;
  }}

  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; }}
  html {{ scroll-behavior: smooth; }}
  body {{
    background: var(--bg);
    color: var(--ink);
    font-family: var(--font-sans);
    font-size: 16px;
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
  }}

  a {{ color: var(--accent); text-decoration: none; }}
  a:hover {{ color: var(--accent-soft); text-decoration: underline; }}

  .container {{
    max-width: var(--maxw);
    margin: 0 auto;
    padding: 0 24px;
  }}

  /* ---------- nav ---------- */
  .nav {{
    position: sticky;
    top: 0;
    z-index: 50;
    background: rgba(11, 18, 32, 0.85);
    backdrop-filter: saturate(140%) blur(10px);
    -webkit-backdrop-filter: saturate(140%) blur(10px);
    border-bottom: 1px solid var(--rule);
  }}
  .nav-inner {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 60px;
  }}
  .brand {{
    font-family: var(--font-display);
    font-weight: 700;
    letter-spacing: 0.02em;
    color: var(--ink);
  }}
  .brand .dot {{ color: var(--accent); }}
  .nav-links {{
    display: flex;
    gap: 28px;
    font-size: 14px;
    color: var(--ink-muted);
  }}
  .nav-links a {{ color: var(--ink-muted); }}
  .nav-links a:hover {{ color: var(--ink); text-decoration: none; }}
  .nav-cta {{
    padding: 8px 14px;
    border: 1px solid var(--rule-strong);
    border-radius: 999px;
    color: var(--ink) !important;
    font-size: 13px;
    transition: border-color 120ms ease, background 120ms ease;
  }}
  .nav-cta:hover {{ border-color: var(--accent); background: rgba(56, 189, 248, 0.08); text-decoration: none; }}
  @media (max-width: 640px) {{
    .nav-links .nav-link-hide {{ display: none; }}
  }}

  /* ---------- hero ---------- */
  .hero {{
    padding: 88px 0 64px;
    border-bottom: 1px solid var(--rule);
  }}
  .eyebrow {{
    font-family: var(--font-mono);
    font-size: 12px;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 18px;
  }}
  .hero h1 {{
    font-family: var(--font-display);
    font-size: clamp(40px, 6vw, 64px);
    line-height: 1.05;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0 0 18px;
  }}
  .hero h1 .accent {{ color: var(--accent); }}
  .hero p.lede {{
    max-width: 56ch;
    font-size: 18px;
    color: var(--ink-muted);
    margin: 0 0 32px;
  }}
  .meta-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px 18px;
    color: var(--ink-faint);
    font-size: 14px;
    margin-bottom: 32px;
  }}
  .meta-row .sep {{ color: var(--ink-faint); opacity: 0.5; }}
  .hero-cta {{ display: flex; flex-wrap: wrap; gap: 12px; }}
  .btn {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 12px 20px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;
    border: 1px solid var(--rule-strong);
    color: var(--ink);
    background: transparent;
    transition: all 120ms ease;
    cursor: pointer;
  }}
  .btn:hover {{ border-color: var(--accent); background: rgba(56, 189, 248, 0.06); text-decoration: none; }}
  .btn.primary {{
    background: var(--accent);
    color: #0b1220;
    border-color: var(--accent);
    font-weight: 600;
  }}
  .btn.primary:hover {{ background: var(--accent-soft); border-color: var(--accent-soft); color: #0b1220; }}

  /* ---------- stats strip ---------- */
  .stats {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 24px;
    padding: 48px 0;
    border-bottom: 1px solid var(--rule);
  }}
  .stat {{
    border-left: 2px solid var(--accent);
    padding: 4px 0 4px 18px;
  }}
  .stat .num {{
    font-family: var(--font-display);
    font-size: 36px;
    font-weight: 700;
    letter-spacing: -0.02em;
    line-height: 1.1;
  }}
  .stat .label {{
    font-size: 13px;
    color: var(--ink-muted);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-top: 4px;
  }}
  @media (max-width: 640px) {{
    .stats {{ grid-template-columns: 1fr; gap: 20px; }}
  }}

  /* ---------- sections ---------- */
  section.block {{
    padding: 80px 0;
    border-bottom: 1px solid var(--rule);
  }}
  .section-head {{
    display: flex;
    align-items: baseline;
    gap: 14px;
    margin-bottom: 36px;
  }}
  .section-head h2 {{
    font-family: var(--font-display);
    font-size: 28px;
    font-weight: 700;
    letter-spacing: -0.01em;
    margin: 0;
  }}
  .section-head .num {{
    font-family: var(--font-mono);
    color: var(--accent);
    font-size: 14px;
  }}

  /* ---------- work / projects grid ---------- */
  .work-grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
  }}
  @media (max-width: 720px) {{
    .work-grid {{ grid-template-columns: 1fr; }}
  }}
  .work-card {{
    background: var(--bg-card);
    border: 1px solid var(--rule);
    border-radius: 12px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    transition: border-color 160ms ease, transform 160ms ease;
  }}
  .work-card:hover {{ border-color: var(--rule-strong); transform: translateY(-2px); }}
  .work-art {{
    aspect-ratio: 16 / 9;
    background:
      linear-gradient(135deg, rgba(56, 189, 248, 0.18), rgba(14, 165, 233, 0.05)),
      repeating-linear-gradient(90deg, rgba(148, 163, 184, 0.08) 0 1px, transparent 1px 24px),
      var(--bg-elev);
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--ink-faint);
    font-family: var(--font-mono);
    font-size: 12px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    position: relative;
  }}
  .work-art::before {{
    content: "";
    position: absolute;
    inset: 0;
    background-image:
      radial-gradient(circle at 20% 30%, rgba(56, 189, 248, 0.18), transparent 40%),
      radial-gradient(circle at 80% 70%, rgba(56, 189, 248, 0.12), transparent 40%);
  }}
  .work-art .placeholder-label {{
    position: relative;
    z-index: 1;
  }}
  .work-body {{ padding: 20px 22px 22px; }}
  .work-title {{
    font-size: 18px;
    font-weight: 600;
    margin: 0 0 4px;
  }}
  .work-meta {{
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--accent);
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 12px;
  }}
  .work-body p {{
    color: var(--ink-muted);
    font-size: 14px;
    margin: 0 0 14px;
  }}
  .audio-slot {{
    margin-top: auto;
    padding: 10px 12px;
    background: var(--bg-elev);
    border: 1px dashed var(--rule-strong);
    border-radius: 8px;
    color: var(--ink-faint);
    font-family: var(--font-mono);
    font-size: 12px;
    text-align: center;
  }}
  .audio-slot audio {{
    width: 100%;
    height: 32px;
  }}
  .audio-slot iframe {{
    width: 100%;
    height: 120px;
    border: 0;
    border-radius: 6px;
  }}

  /* ---------- experience timeline ---------- */
  .timeline {{ display: flex; flex-direction: column; gap: 0; }}
  .timeline-item {{
    display: grid;
    grid-template-columns: 180px 1fr;
    gap: 32px;
    padding: 24px 0;
    border-top: 1px solid var(--rule);
  }}
  .timeline-item:last-child {{ border-bottom: 1px solid var(--rule); }}
  .timeline-when {{
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--ink-faint);
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding-top: 2px;
  }}
  .timeline-where {{
    color: var(--ink);
  }}
  .timeline-role {{
    font-size: 17px;
    font-weight: 600;
    margin: 0 0 4px;
  }}
  .timeline-org {{
    color: var(--ink-muted);
    font-size: 14px;
    margin-bottom: 10px;
  }}
  .timeline-org .accent-text {{ color: var(--accent); }}
  .timeline-bullets {{
    list-style: none;
    padding: 0;
    margin: 0;
    color: var(--ink-muted);
    font-size: 14px;
  }}
  .timeline-bullets li {{
    padding-left: 18px;
    position: relative;
    margin-bottom: 4px;
  }}
  .timeline-bullets li::before {{
    content: "▸";
    position: absolute;
    left: 0;
    color: var(--accent);
  }}
  @media (max-width: 720px) {{
    .timeline-item {{ grid-template-columns: 1fr; gap: 8px; }}
  }}

  /* ---------- skills ---------- */
  .skills-grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
  }}
  @media (max-width: 720px) {{ .skills-grid {{ grid-template-columns: 1fr; }} }}
  .skill-card {{
    background: var(--bg-card);
    border: 1px solid var(--rule);
    border-radius: 10px;
    padding: 20px 22px;
  }}
  .skill-card h3 {{
    margin: 0 0 8px;
    font-size: 14px;
    font-family: var(--font-mono);
    color: var(--accent);
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }}
  .skill-card p {{
    margin: 0;
    color: var(--ink-muted);
    font-size: 14px;
    line-height: 1.55;
  }}

  /* ---------- contact ---------- */
  .contact-block {{
    background: var(--bg-card);
    border: 1px solid var(--rule);
    border-radius: 14px;
    padding: 40px;
    display: grid;
    grid-template-columns: 1.2fr 1fr;
    gap: 32px;
    align-items: center;
  }}
  @media (max-width: 720px) {{
    .contact-block {{ grid-template-columns: 1fr; padding: 28px; }}
  }}
  .contact-block h3 {{
    font-size: 22px;
    margin: 0 0 8px;
    font-weight: 600;
  }}
  .contact-block p {{ color: var(--ink-muted); margin: 0 0 20px; font-size: 14px; }}
  .contact-links {{ display: flex; flex-direction: column; gap: 10px; }}
  .contact-link {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 18px;
    background: var(--bg-elev);
    border: 1px solid var(--rule);
    border-radius: 8px;
    color: var(--ink);
    font-size: 14px;
    transition: border-color 120ms ease;
  }}
  .contact-link:hover {{ border-color: var(--accent); text-decoration: none; }}
  .contact-link .label {{ color: var(--ink-faint); font-family: var(--font-mono); font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; }}
  .contact-link .value {{ font-weight: 500; }}
  .contact-link .arrow {{ color: var(--accent); }}

  /* ---------- footer ---------- */
  footer {{
    padding: 36px 0;
    color: var(--ink-faint);
    font-size: 13px;
  }}
  .footer-inner {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
  }}
  .footer-inner a {{ color: var(--ink-muted); }}

  /* ---------- helpers ---------- */
  .placeholder-tag {{
    display: inline-block;
    font-family: var(--font-mono);
    font-size: 10px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--accent);
    background: rgba(56, 189, 248, 0.08);
    border: 1px solid rgba(56, 189, 248, 0.25);
    padding: 2px 8px;
    border-radius: 999px;
    margin-left: 8px;
    vertical-align: middle;
  }}

  @media (prefers-reduced-motion: reduce) {{
    * {{ transition: none !important; }}
    html {{ scroll-behavior: auto; }}
  }}
</style>
</head>
<body>

<nav class="nav">
  <div class="container nav-inner">
    <a href="#top" class="brand">{name.upper()}<span class="dot">.</span></a>
    <div class="nav-links">
      <a href="#work" class="nav-link-hide">Work</a>
      <a href="#experience" class="nav-link-hide">Experience</a>
      <a href="#skills" class="nav-link-hide">Skills</a>
      <a href="#contact" class="nav-cta">Get in touch</a>
    </div>
  </div>
</nav>

<header class="hero" id="top">
  <div class="container">
    <div class="eyebrow">{tagline}</div>
    <h1>{name} — building records that <span class="accent">translate the room</span>.</h1>
    <p class="lede">{lede}</p>
    <div class="meta-row">
      {meta_html}
    </div>
    <div class="hero-cta">
      {f'<a href="mailto:{email}" class="btn primary">Contact {name}</a>' if has_email else ''}
      <a href="#work" class="btn">Listen to work</a>
    </div>
  </div>
</header>

<div class="container">
  <div class="stats">{stats_html}
  </div>
</div>

<section class="block" id="work">
  <div class="container">
    <div class="section-head">
      <span class="num">01 /</span>
      <h2>Selected Work</h2>
    </div>

    <div class="work-grid">{projects_html}
    </div>
  </div>
</section>

<section class="block" id="experience">
  <div class="container">
    <div class="section-head">
      <span class="num">02 /</span>
      <h2>Experience</h2>
    </div>

    <div class="timeline">{exp_html}
    </div>
  </div>
</section>

<section class="block" id="skills">
  <div class="container">
    <div class="section-head">
      <span class="num">03 /</span>
      <h2>Tools &amp; Skills</h2>
    </div>

    <div class="skills-grid">{skills_html}
    </div>
  </div>
</section>

<section class="block" id="contact">
  <div class="container">
    <div class="section-head">
      <span class="num">04 /</span>
      <h2>Get in touch</h2>
    </div>

    <div class="contact-block">
      <div>
        {contact_copy}
        {cta_btn}
      </div>
      <div class="contact-links">{contact_links_html}
      </div>
    </div>
  </div>
</section>

<footer>
  <div class="container footer-inner">
    <div>© <span id="yr"></span> {name}. All rights reserved.</div>
    <div>Built as a portfolio template — content to be filled in.</div>
  </div>
</footer>

<script>
  document.getElementById('yr').textContent = new Date().getFullYear();
</script>

</body>
</html>
"""


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data.json")
    p.add_argument("--out", default="index.html")
    args = p.parse_args()

    data_path = Path(args.data)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    data = json.loads(data_path.read_text(encoding="utf-8"))
    html = render(data)
    out_path.write_text(html, encoding="utf-8")
    print(f"Built: {out_path}  ({len(html):,} bytes)")


if __name__ == "__main__":
    main()