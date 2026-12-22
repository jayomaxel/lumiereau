#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lumière Australia — Static Bilingual Website & Offline Preview Builder
Outputs:
  1. dist/ — Clean-URL multi-page bilingual site ready for Netlify / static hosting:
       EN: /, /about/, /services/, /selected-work/, /selected-work/<slug>/, /contact/
       ZH: /zh/, /zh/about/, /zh/services/, /zh/selected-work/, /zh/selected-work/<slug>/, /zh/contact/
       Plus dist/sitemap.xml, dist/robots.txt, dist/assets/*
  2. Lumiere-Preview.html & lumiere-australia-handoff/lumiere-australia.html —
       Self-contained offline single-file preview with inlined SVG wordmarks & images.
"""

from __future__ import annotations
import base64
import hashlib
import json
import shutil
from html import escape
from pathlib import Path

from src.content import BRANDS, CONTENT, PAGES

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
ASSETS_SRC = ROOT / "assets"
SRC_DIR = ROOT / "src"

HERO_SLIDES = [
    ("atmosphere-01-flower.jpg", "Soft white botanical form behind sheer fabric in warm light", "暖色柔光与薄纱后的白色花朵氛围意象"),
    ("atmosphere-02-silk.jpg", "Translucent pale silk folds moving through quiet light", "轻柔光影中流动的浅色丝绸褶皱"),
    ("atmosphere-03-veil.jpg", "Editorial portrait silhouette softened through translucent veil", "半透明薄纱后的柔和光影轮廓"),
    ("atmosphere-04-bokeh.jpg", "Warm out-of-focus studio light reflections", "温暖散焦光斑与柔和质感氛围"),
    ("atmosphere-05-figures.jpg", "Motion-blurred figures walking across a minimal architectural room", "极简留白空间中行进的动态模糊人物意象"),
]


def aria_cur(cond: bool, val: str = "page") -> str:
    return f' aria-current="{val}"' if cond else ""


def load_config() -> dict:
    cfg_path = ROOT / "launch-config.json"
    return json.loads(cfg_path.read_text(encoding="utf-8"))


def route_path(page_key: str, lang: str, slug: str | None = None) -> str:
    prefix = "/zh/" if lang == "zh" else "/"
    if page_key == "home":
        return prefix
    if page_key == "case" and slug:
        return f"{prefix}selected-work/{slug}/"
    for k, sub, _, _ in PAGES:
        if k == page_key:
            return f"{prefix}{sub}"
    return prefix


def rel_asset(route: str, asset_rel: str) -> str:
    depth = len([seg for seg in route.strip("/").split("/") if seg])
    up = "../" * depth
    return f"{up}assets/{asset_rel}"


def rel_href(from_route: str, to_route: str, spa: bool = False) -> str:
    if spa:
        # Hash route e.g. #/about/ or #/zh/about/
        anchor = ""
        if "#" in to_route:
            to_route, anchor = to_route.split("#", 1)
            anchor = "--" + anchor
        return f"#{to_route}{anchor}"
    return to_route


def render_brand_logo(asset_fn, white: bool = False, extra_cls: str = "") -> str:
    cls = "brand-logo" + (" is-white" if white else "") + (f" {extra_cls}" if extra_cls else "")
    b_src = asset_fn("logo-black.svg")
    w_src = asset_fn("logo-white.svg")
    return (
        f'<span class="{cls}">'
        f'<img class="logo-black" src="{b_src}" alt="Lumière Australia" width="500" height="500">'
        f'<img class="logo-white" src="{w_src}" alt="" aria-hidden="true" width="500" height="500">'
        f"</span>"
    )


def render_home(lang: str, route: str, asset_fn, href_fn, cfg: dict, include_video: bool = True) -> str:
    t = CONTENT[lang]
    slides_html = []
    dots_html = []
    offset = 0
    if include_video:
        # First slide: 12s atmosphere video (played by app.js only when prefers-reduced-motion is not set)
        slides_html.append(
            '<div class="hero-slide is-active">'
            f'<video muted loop playsinline preload="metadata" poster="{asset_fn("images/atmosphere-01-flower.jpg")}" aria-label="Lumière Australia atmosphere film">'
            f'<source src="{asset_fn("images/hero-light-portrait.mp4")}" type="video/mp4" media="(max-width: 680px)">'
            f'<source src="{asset_fn("images/hero-light-landscape.mp4")}" type="video/mp4">'
            "</video></div>"
        )
        dots_html.append('<button type="button" class="is-active" aria-label="Slide 1" aria-pressed="true"><span></span></button>')
        offset = 1
    for idx_img, (img_name, alt_en, alt_zh) in enumerate(HERO_SLIDES):
        i = idx_img + offset
        active = " is-active" if i == 0 else ""
        prio = ' fetchpriority="high"' if i == 0 else ' loading="eager"'
        alt = alt_en if lang == "en" else alt_zh
        slides_html.append(
            f'<div class="hero-slide{active}">'
            f'<img src="{asset_fn("images/" + img_name)}" alt="{escape(alt)}"{prio}>'
            f"</div>"
        )
        dots_html.append(
            f'<button type="button" class="{"is-active" if i == 0 else ""}" '
            f'aria-label="Slide {i + 1}" aria-pressed="{"true" if i == 0 else "false"}"><span></span></button>'
        )

    # What we do underlined keyword sentence + background layers
    what_layers = []
    for i, kw in enumerate(t["keywords"]):
        active = " is-active" if i == 0 else ""
        what_layers.append(
            f'<div class="what-layer{active}">'
            f'<img src="{asset_fn("images/" + kw["image"])}" alt="" loading="lazy">'
            f"</div>"
        )

    sentence_parts = []
    for token in t["what_sentence"]:
        if token[0] == "text":
            sentence_parts.append(escape(token[1]))
        else:
            _, idx, label = token
            kw = t["keywords"][idx]
            svc_href = href_fn(f'{route_path("services", lang)}#{kw["id"]}')
            active = " is-active" if idx == 0 else ""
            sentence_parts.append(
                f'<span class="kw-trigger{active}" role="button" tabindex="0" '
                f'aria-expanded="{"true" if idx == 0 else "false"}" '
                f'data-title="{escape(kw["title"])}" '
                f'data-desc="{escape(kw["desc"])}" '
                f'data-href="{escape(svc_href)}">{escape(label)}</span>'
            )

    first_kw = t["keywords"][0]
    first_kw_href = href_fn(f'{route_path("services", lang)}#{first_kw["id"]}')

    # Authorized brand wordmarks row under Why we do it
    brands_block = ""
    if cfg.get("show_authorized_brands", True):
        brand_links = "".join(
            f'<a class="{b["font_class"]}" href="{escape(href_fn(route_path("case", lang, b["slug"])))}">{escape(b["name"])}</a>'
            for b in BRANDS
        )
        brands_block = (
            f'<div class="why-brands">'
            f'<div class="eyebrow">{escape(t["why_brands_kicker"])}</div>'
            f'<div class="brand-strip">{brand_links}</div>'
            f"</div>"
        )

    # Impact & Services: Service Name is Primary Title, Outcome is Secondary Body beside it (all 4 fit in 1 screen)
    impact_rows = []
    for item in t["impact_items"]:
        svc_href = href_fn(f'{route_path("services", lang)}#{item["id"]}')
        impact_rows.append(
            f'<a class="impact-row" href="{escape(svc_href)}">'
            f'<span class="impact-num">{escape(item["num"])}</span>'
            f'<h3 class="impact-title">{escape(item["service_title"])}</h3>'
            f'<p class="impact-outcome">{escape(item["outcome"])}</p>'
            f'<span class="impact-arrow" aria-hidden="true">→</span>'
            f"</a>"
        )

    return f"""
<section class="hero" aria-label="Lumière Australia">
  <div class="hero-slides">{''.join(slides_html)}</div>
  <div class="hero-center">
    {render_brand_logo(asset_fn, white=True, extra_cls="hero-logo")}
    <h1 class="hero-title">{escape(t["hero_tag"])}</h1>
  </div>
  <div class="hero-foot">
    <div class="hero-dots" role="group" aria-label="Hero slides">{''.join(dots_html)}</div>
    <span class="hero-scroll-hint">{escape(t["hero_scroll"])}</span>
    <button type="button" class="hero-ctrl" data-pause="{escape(t["hero_pause"])}" data-play="{escape(t["hero_play"])}">{escape(t["hero_pause"])}</button>
  </div>
</section>

<div class="home-sheet">
  <section class="intro-section">
    <div class="wrap intro-grid">
      <div class="intro-left">
        <div class="eyebrow">{escape(t["home_intro_kicker"])}</div>
        <h2>{escape(t["home_intro_h2"])}</h2>
      </div>
      <div class="intro-right">
        <p class="intro-lede">{escape(t["home_lede"])}</p>
        <p class="intro-sub">{escape(t["home_p2"])}</p>
        <div class="cta-row">
          <a class="tlink" href="{escape(href_fn(route_path("services", lang)))}">{escape(t["cta_services"])} <span aria-hidden="true">→</span></a>
          <a class="tlink" href="{escape(href_fn(route_path("work", lang)))}">{escape(t["cta_work"])} <span aria-hidden="true">→</span></a>
          <a class="tlink" href="{escape(href_fn(route_path("contact", lang)))}">{escape(t["cta_contact"])} <span aria-hidden="true">→</span></a>
        </div>
      </div>
    </div>
  </section>

  <section class="what-section" aria-label="{escape(t["what_kicker"])}">
    <div class="what-layers">{''.join(what_layers)}</div>
    <div class="what-inner">
      <div>
        <div class="eyebrow">{escape(t["what_kicker"])}</div>
        <p class="what-statement">{''.join(sentence_parts)}</p>
      </div>
      <div class="what-foot" aria-live="polite">
        <div class="what-card">
          <h3 class="what-card-title">{escape(first_kw["title"])}</h3>
          <p class="what-card-desc">{escape(first_kw["desc"])}</p>
          <a class="tlink what-card-link" href="{escape(first_kw_href)}">{escape(t["cta_services"])} <span aria-hidden="true">→</span></a>
        </div>
        <div class="what-count">01 / 04</div>
      </div>
    </div>
  </section>

  <section class="why-section">
    <div class="wrap">
      <div class="eyebrow">{escape(t["why_kicker"])}</div>
      <p class="why-statement">{t["why_html"]}</p>
      {brands_block}
    </div>
  </section>

  <section class="impact-section">
    <div class="wrap">
      <div class="impact-head">
        <div>
          <div class="eyebrow">{escape(t["impact_kicker"])}</div>
          <h2>{escape(t["impact_h2"])}</h2>
        </div>
        <a class="tlink" href="{escape(href_fn(route_path("services", lang)))}">{escape(t["cta_services"])} <span aria-hidden="true">→</span></a>
      </div>
      <div class="impact-list">{''.join(impact_rows)}</div>
    </div>
  </section>

  <section class="home-closer">
    <div class="wrap">
      <div class="eyebrow">{escape(t["hero_sub"])}</div>
      <h2>{escape(t["home_closer_h2"])}</h2>
      <a class="tlink" href="{escape(href_fn(route_path("contact", lang)))}">{escape(t["cta_contact"])} <span aria-hidden="true">→</span></a>
    </div>
  </section>
</div>
"""


def render_about(lang: str, route: str, asset_fn, href_fn, cfg: dict) -> str:
    t = CONTENT[lang]
    qs_html = "".join(
        f'<div class="q-item"><span class="num">{escape(num)}</span><p>{escape(q)}</p></div>'
        for num, q in t["about_qs"]
    )
    steps_html = "".join(
        f'<article class="process-step{" is-active" if i == 0 else ""}" tabindex="0">'
        f'<div>'
        f'<span class="num">{escape(num)}</span>'
        f'<h3>{escape(title)}</h3>'
        f'<p class="process-body">{escape(desc)}</p>'
        f"</div>"
        f'<div class="process-output">{escape(output)}</div>'
        f"</article>"
        for i, (num, title, desc, output) in enumerate(t["how_steps"])
    )
    return f"""
<section class="page-hero">
  <div class="wrap">
    <div class="eyebrow">{escape(t["about_kicker"])}</div>
    <h1>{escape(t["about_h1"])}</h1>
  </div>
</section>

<section class="about-editorial">
  <div class="wrap about-cols">
    <p class="about-main-copy">{escape(t["about_main"])}</p>
    <div class="about-side-copy">
      <p>{escape(t["about_sub"])}</p>
      <p class="loc-note">{escape(t["contact_loc"])}</p>
      <div class="cta-row">
        <a class="tlink" href="{escape(href_fn(route_path("services", lang)))}">{escape(t["cta_services"])} <span aria-hidden="true">→</span></a>
        <a class="tlink" href="{escape(href_fn(route_path("contact", lang)))}">{escape(t["cta_contact"])} <span aria-hidden="true">→</span></a>
      </div>
    </div>
  </div>
</section>

<section class="questions-band">
  <div class="wrap">
    <div class="eyebrow">{escape(t["about_qs_kicker"])}</div>
    <h2>{escape(t["about_qs_h2"])}</h2>
    <div>{qs_html}</div>
  </div>
</section>

<section class="process-section">
  <div class="wrap">
    <div class="process-head">
      <div>
        <div class="eyebrow">{escape(t["how_kicker"])}</div>
        <h2>{escape(t["how_h2"])}</h2>
      </div>
      <div>
        <p class="process-lead">{escape(t["how_lead"])}</p>
      </div>
    </div>
    <div class="process-grid">{steps_html}</div>
  </div>
</section>
"""


def render_services(lang: str, route: str, asset_fn, href_fn, cfg: dict) -> str:
    t = CONTENT[lang]
    items_html = []
    for i, svc in enumerate(t["services"]):
        is_open = i == 0
        tags = "".join(f"<li>{escape(tag)}</li>" for tag in svc["tags"])
        items_html.append(
            f'<article class="service-item{" is-open" if is_open else ""}" id="{escape(svc["id"])}" data-service-id="{escape(svc["id"])}">'
            f'<button type="button" class="service-trigger" aria-expanded="{"true" if is_open else "false"}">'
            f'<span class="num">{escape(svc["num"])}</span>'
            f'<h2>{escape(svc["title"])}</h2>'
            f'<span class="icon" aria-hidden="true">+</span>'
            f"</button>"
            f'<div class="service-panel"><div class="service-panel-inner">'
            f'<div class="service-panel-body">'
            f"<span></span>"
            f'<p>{escape(svc["body"])}</p>'
            f'<ul class="service-tags">{tags}</ul>'
            f"</div></div></div>"
            f"</article>"
        )

    return f"""
<section class="page-hero">
  <div class="wrap">
    <div class="eyebrow">{escape(t["svc_kicker"])}</div>
    <h1>{escape(t["svc_h1"])}</h1>
    <p class="page-standfirst">{escape(t["svc_intro"])}</p>
  </div>
</section>

<section class="services-section">
  <div class="wrap">
    <div>{''.join(items_html)}</div>
    <div class="services-cta">
      <a class="tlink" href="{escape(href_fn(route_path("contact", lang)))}">{escape(t["svc_cta"])} <span aria-hidden="true">→</span></a>
    </div>
  </div>
</section>
"""


def render_work(lang: str, route: str, asset_fn, href_fn, cfg: dict) -> str:
    t = CONTENT[lang]
    quad_block = ""
    if cfg.get("show_authorized_brands", True):
        cards = []
        for i, b in enumerate(BRANDS):
            bl = b[lang]
            case_href = href_fn(route_path("case", lang, b["slug"]))
            tags_str = " · ".join(bl["tags"])
            cards.append(
                f'<a class="work-card" href="{escape(case_href)}">'
                f'<div class="work-card-media">'
                f'<img src="{asset_fn("images/" + b["image"])}" alt="{escape(b["name"])} — {escape(bl["scope"])}" loading="lazy">'
                f'<span class="work-card-badge">0{i + 1}</span>'
                f"</div>"
                f'<div class="work-card-body">'
                f"<div>"
                f'<div class="work-card-scope">{escape(bl["scope"])}</div>'
                f'<h2 class="work-card-title">{escape(b["name"])}</h2>'
                f'<p class="work-card-summary">{escape(bl["summary"])}</p>'
                f"</div>"
                f'<div class="work-card-foot">'
                f'<span class="work-card-tags">{escape(tags_str)}</span>'
                f'<span class="work-card-arrow" aria-hidden="true">→</span>'
                f"</div>"
                f"</div>"
                f"</a>"
            )
        quad_block = (
            f'<div class="eyebrow">{escape(t["work_grid_kicker"])}</div>'
            f'<div class="work-grid">{"".join(cards)}</div>'
        )

    brief_rows = "".join(
        f'<article class="brief-item">'
        f'<span class="num">{escape(num)}</span>'
        f"<h3>{escape(title)}</h3>"
        f'<div class="brief-copy"><strong>{escape(lead)}</strong><p>{escape(body)}</p></div>'
        f"</article>"
        for num, title, lead, body in t["briefs"]
    )

    return f"""
<section class="page-hero">
  <div class="wrap">
    <div class="eyebrow">{escape(t["work_kicker"])}</div>
    <h1>{escape(t["work_h1"])}</h1>
    <p class="page-standfirst">{escape(t["work_intro"])}</p>
  </div>
</section>

<section class="work-section">
  <div class="wrap">
    {quad_block}
    <div class="briefs-block">
      <div class="eyebrow">{escape(t["briefs_kicker"])}</div>
      <h2>{escape(t["briefs_h2"])}</h2>
      <div>{brief_rows}</div>
    </div>
    <div class="work-cta">
      <a class="tlink" href="{escape(href_fn(route_path("contact", lang)))}">{escape(t["work_cta"])} <span aria-hidden="true">→</span></a>
    </div>
  </div>
</section>
"""


def render_case(lang: str, brand_idx: int, route: str, asset_fn, href_fn, cfg: dict) -> str:
    t = CONTENT[lang]
    brand = BRANDS[brand_idx]
    bl = brand[lang]
    next_brand = BRANDS[(brand_idx + 1) % len(BRANDS)]

    quads = "".join(
        f'<article class="case-quad">'
        f'<span class="num">0{i + 1}</span>'
        f"<div><h3>{escape(q_title)}</h3><p>{escape(q_body)}</p></div>"
        f"</article>"
        for i, (q_title, q_body) in enumerate(bl["quad"])
    )

    return f"""
<section class="case-header">
  <div class="wrap case-header-grid">
    <div>
      <a class="case-back" href="{escape(href_fn(route_path("work", lang)))}"><span aria-hidden="true">←</span> {escape(t["work_back"])}</a>
      <div class="eyebrow">0{brand_idx + 1} · {escape(bl["scope"])}</div>
      <h1 class="case-title">{escape(brand["name"])}</h1>
      <p class="case-summary">{escape(bl["summary"])}</p>
    </div>
    <div class="case-hero-media">
      <img src="{asset_fn("images/" + brand["image"])}" alt="{escape(brand["name"])} — {escape(bl["scope"])}">
    </div>
  </div>
</section>

<section class="case-framework">
  <div class="wrap">
    <div class="eyebrow">{escape(t["work_case_how_kicker"])}</div>
    <h2>{escape(t["work_case_how_h2"])}</h2>
    <div class="case-quadrants">{quads}</div>
    <p class="case-standard-note">{escape(t["work_case_note"])}</p>
    <div class="work-cta">
      <a class="tlink" href="{escape(href_fn(route_path("contact", lang)))}">{escape(t["work_cta"])} <span aria-hidden="true">→</span></a>
    </div>
  </div>
</section>

<a class="case-next-banner" href="{escape(href_fn(route_path("case", lang, next_brand["slug"])))}">
  <div class="wrap">
    <div class="eyebrow">{escape(t["work_next_case"])}</div>
    <div class="case-next-name {next_brand["font_class"]}">{escape(next_brand["name"])}</div>
    <span class="case-next-go">{escape(t["work_open_case"])} →</span>
  </div>
</a>
"""


def render_contact(lang: str, route: str, asset_fn, href_fn, cfg: dict) -> str:
    t = CONTENT[lang]
    f = t["form_fields"]
    ph = t["form_placeholders"]
    form_mode = "netlify_forms" if cfg.get("netlify_forms") else ("endpoint" if cfg.get("form_endpoint") else cfg.get("form_mode", "preview_download"))
    endpoint = cfg.get("form_endpoint") or ""
    netlify_attr = ' data-netlify="true" name="lumiere-enquiry"' if cfg.get("netlify_forms") else ""
    netlify_hidden = '<input type="hidden" name="form-name" value="lumiere-enquiry">' if cfg.get("netlify_forms") else ""
    preview_notice = f'<div class="form-notice">{escape(t["form_preview_notice"])}</div>' if form_mode == "preview_download" else ""

    aside_title = "Starting a conversation" if lang == "en" else "咨询前只需准备"
    aside_rows = (
        [
            ("Base", "Melbourne, Australia"),
            ("Markets", "Australia & Asia"),
            ("Languages", "English & 中文"),
            ("Scope", "Defined project or staged retainer"),
        ]
        if lang == "en"
        else [
            ("所在地", "澳大利亚墨尔本"),
            ("覆盖市场", "澳洲与亚洲"),
            ("工作语言", "英文 & 中文"),
            ("合作方式", "单项评估落地或阶段陪伴"),
        ]
    )
    aside_li = "".join(f"<li><span>{escape(k)}</span><span>{escape(v)}</span></li>" for k, v in aside_rows)

    return f"""
<section class="contact-hero">
  <div class="wrap contact-hero-grid">
    <div>
      <div class="eyebrow">{escape(t["contact_kicker"])}</div>
      <h1>{escape(t["contact_h1"])}</h1>
      <p class="contact-hero-lead">{escape(t["contact_body"])}</p>
      <p class="contact-hero-loc">{escape(t["contact_loc"])}</p>
    </div>
    <div class="contact-hero-media">
      <img src="{asset_fn("images/atmosphere-01-flower.jpg")}" alt="Lumière Australia — Melbourne">
    </div>
  </div>
</section>

<section class="contact-form-section" id="enquiry-section">
  <div class="wrap contact-grid">
    <aside class="contact-aside">
      <div class="contact-aside-card">
        <div class="eyebrow">{escape(t["contact_stage_eyebrow"])}</div>
        <h2>{escape(aside_title)}</h2>
        <ul class="contact-aside-list">{aside_li}</ul>
      </div>
    </aside>

    <form class="enquiry-form" novalidate
      data-mode="{escape(form_mode)}"
      data-endpoint="{escape(endpoint)}"
      data-msg-error="{escape(t["form_error"])}"
      data-msg-success="{escape(t["form_success"])}"
      data-msg-preview-ready="{escape(t["form_preview_ready"])}"{netlify_attr}>
      {netlify_hidden}
      {preview_notice}
      <div class="form-row-two">
        <div class="form-field">
          <label for="f-name-{lang}">{escape(f["name"])} *</label>
          <input id="f-name-{lang}" name="name" type="text" autocomplete="name" required maxlength="160" placeholder="{escape(ph["name"])}">
        </div>
        <div class="form-field">
          <label for="f-email-{lang}">{escape(f["email"])} *</label>
          <input id="f-email-{lang}" name="email" type="email" autocomplete="email" required maxlength="200" placeholder="{escape(ph["email"])}">
        </div>
      </div>
      <div class="form-row-two">
        <div class="form-field">
          <label for="f-company-{lang}">{escape(f["company"])} *</label>
          <input id="f-company-{lang}" name="company" type="text" autocomplete="organization" required maxlength="200" placeholder="{escape(ph["company"])}">
        </div>
        <div class="form-field">
          <label for="f-website-{lang}">{escape(f["website"])}</label>
          <input id="f-website-{lang}" name="website" type="url" maxlength="300" placeholder="{escape(ph["website"])}">
        </div>
      </div>
      <div class="form-field">
        <label for="f-message-{lang}">{escape(f["message"])} *</label>
        <textarea id="f-message-{lang}" name="message" required maxlength="5000" placeholder="{escape(ph["message"])}"></textarea>
      </div>
      <div class="form-actions">
        <button type="submit" class="submit-btn">
          <span>{escape(t["form_submit"])}</span>
          <span class="submit-arrow" aria-hidden="true">→</span>
        </button>
        <button type="button" class="download-brief-btn">{escape(t["form_download"])} ↓</button>
      </div>
      <p class="form-status" role="status" aria-live="polite"></p>
    </form>
  </div>
</section>
"""


def render_shell(
    page_key: str,
    lang: str,
    body_html: str,
    cfg: dict,
    slug: str | None = None,
    css_ver: str = "",
    js_ver: str = "",
) -> str:
    t = CONTENT[lang]
    route = route_path(page_key, lang, slug)
    en_route = route_path(page_key, "en", slug)
    zh_route = route_path(page_key, "zh", slug)
    site_url = cfg["site_url"].rstrip("/")

    if page_key == "case" and slug:
        brand = next(b for b in BRANDS if b["slug"] == slug)
        title = f'{brand["name"]} — {t["titles"]["work"]}'
        desc = brand[lang]["summary"]
        og_img_name = brand["image"]
        og_img_alt = f'{brand["name"]} — Lumière Australia'
    else:
        title = t["titles"][page_key]
        desc = t["descriptions"][page_key]
        og_img_name = "atmosphere-01-flower.jpg"
        og_img_alt = "Lumière Australia — Melbourne brand consultancy"

    og_img_url = f"{site_url}/assets/images/{og_img_name}"
    robots = "index,follow" if cfg.get("allow_indexing") else "noindex,nofollow"
    asset_fn = lambda rel: rel_asset(route, rel)
    active_nav_key = "work" if page_key == "case" else page_key
    css_href = asset_fn("styles.css") + (f"?v={css_ver}" if css_ver else "")
    js_href = asset_fn("app.js") + (f"?v={js_ver}" if js_ver else "")

    json_ld = ""
    if page_key == "home":
        schema = {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": "Lumière Australia",
            "url": f"{site_url}/",
            "logo": f"{site_url}/assets/logo-black.svg",
            "description": desc,
            "address": {
                "@type": "PostalAddress",
                "addressLocality": "Melbourne",
                "addressRegion": "VIC",
                "addressCountry": "AU",
            },
            "areaServed": ["Australia", "Asia"],
        }
        json_ld = f'\n  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>'

    nav_links = []
    for k, _, label_en, label_zh in PAGES:
        lbl = label_en if lang == "en" else label_zh
        cur = ' aria-current="page"' if k == active_nav_key else ""
        nav_links.append(f'<a href="{escape(route_path(k, lang))}"{cur}>{escape(lbl)}</a>')

    # Footer: Navigation (all 5 peer primary pages in ONE unified hierarchy)
    page_map = {k: (label_en if lang == "en" else label_zh) for k, _, label_en, label_zh in PAGES}
    f_pages = "".join(
        f'<a href="{escape(route_path(k, lang))}"{aria_cur(k == active_nav_key)}>{escape(page_map[k])}</a>'
        for k, _, _, _ in PAGES
    )

    pub_email = cfg.get("public_enquiry_email")
    wwu_href = f"mailto:{pub_email}" if pub_email else route_path("contact", lang)
    wwu_reveal = pub_email if pub_email else t["footer_wwu_hover_fallback"]

    header_cls = "site-header is-hidden" if page_key == "home" else "site-header"
    body_cls = "lang-zh" if lang == "zh" else "lang-en"

    return f"""<!doctype html>
<html lang="{t["html_lang"]}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(desc)}">
  <meta name="robots" content="{robots}">
  <link rel="canonical" href="{site_url}{route}">
  <link rel="alternate" hreflang="en" href="{site_url}{en_route}">
  <link rel="alternate" hreflang="zh-Hans" href="{site_url}{zh_route}">
  <link rel="alternate" hreflang="x-default" href="{site_url}{en_route}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(desc)}">
  <meta property="og:url" content="{site_url}{route}">
  <meta property="og:locale" content="{t["og_locale"]}">
  <meta property="og:image" content="{og_img_url}">
  <meta property="og:image:alt" content="{escape(og_img_alt)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{escape(title)}">
  <meta name="twitter:description" content="{escape(desc)}">
  <meta name="twitter:image" content="{og_img_url}">
  <meta name="theme-color" content="#faf8f4">
  <link rel="icon" href="{asset_fn("favicon.svg")}" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Archivo:wght@300;400;500&family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Noto+Sans+SC:wght@300;400;500&family=Noto+Serif+SC:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{css_href}">{json_ld}
</head>
<body class="{body_cls}" data-page="{page_key}">
  <a class="skip-link" href="#main-content">{escape(t["skip"])}</a>

  <header class="{header_cls}" id="site-header">
    <div class="nav-bar">
      <a href="{escape(route_path("home", lang))}" aria-label="Lumière Australia — {escape(page_map["home"])}">
        {render_brand_logo(asset_fn)}
      </a>
      <nav class="primary-nav" id="primary-nav" aria-label="{escape(t["nav_label"])}">
        {''.join(nav_links)}
      </nav>
      <div class="nav-right">
        <div class="lang-switch" role="group" aria-label="{escape(t["lang_switch_label"])}">
          <a href="{escape(en_route)}" lang="en" class="{"is-active" if lang == "en" else ""}"{aria_cur(lang == "en", "true")}>English</a>
          <a href="{escape(zh_route)}" lang="zh-Hans" class="{"is-active" if lang == "zh" else ""}"{aria_cur(lang == "zh", "true")}>中文</a>
        </div>
        <button type="button" class="menu-toggle" id="menu-toggle"
          aria-expanded="false" aria-controls="primary-nav"
          data-menu-label="{escape(t["menu"])}" data-close-label="{escape(t["close"])}">{escape(t["menu"])}</button>
      </div>
    </div>
  </header>

  <main id="main-content">
    {body_html}
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <div class="footer-main">
        <div class="footer-brand">
          <a href="{escape(route_path("home", lang))}" aria-label="Lumière Australia">
            {render_brand_logo(asset_fn, white=True)}
          </a>
          <p class="footer-tagline">{escape(t["footer_tagline"])}</p>
          <div class="footer-wwu-wrap">
            <a class="wwu-pill" href="{escape(wwu_href)}">
              <span class="wwu-default">{escape(t["footer_wwu"])}</span>
              <span class="wwu-reveal">{escape(wwu_reveal)}</span>
            </a>
          </div>
        </div>

        <div class="footer-col">
          <div class="footer-col-heading">{escape(t["footer_nav_heading"])}</div>
          <nav class="footer-nav-list footer-pages-list footer-dim-group" aria-label="Footer pages">
            {f_pages}
          </nav>
        </div>
      </div>

      <div class="footer-bottom">
        <span>© 2026 Lumière Australia · {escape(t["footer_loc"])}</span>
        <a class="back-top" href="#main-content"><span>{escape(t["footer_top"])}</span> <span class="chevron" aria-hidden="true">↑</span></a>
      </div>
    </div>
  </footer>

  <script src="{js_href}" defer></script>
</body>
</html>
"""


def write_page(route: str, html_str: str) -> None:
    rel = route.strip("/")
    out_dir = DIST / rel if rel else DIST
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(html_str, encoding="utf-8")


def render_404(css_ver: str = "") -> str:
    css_href = "/assets/styles.css" + (f"?v={css_ver}" if css_ver else "")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>404 — Page Not Found · Lumière Australia</title>
  <meta name="robots" content="noindex,nofollow">
  <meta name="theme-color" content="#faf8f4">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Archivo:wght@300;400;500&family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Noto+Sans+SC:wght@300;400;500&family=Noto+Serif+SC:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{css_href}">
  <style>
    .nf-shell {{
      min-height: 100svh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 48px var(--pad);
      background: var(--paper);
      color: var(--ink);
      gap: 20px;
    }}
    .nf-logo img {{ height: 42px; width: auto; display: block; }}
    .nf-code {{
      font-family: var(--serif);
      font-size: clamp(72px, 14vw, 132px);
      font-weight: 400;
      line-height: 0.92;
      letter-spacing: -0.02em;
      color: var(--ink);
      margin-top: 8px;
    }}
    .nf-title {{
      font-family: var(--serif);
      font-size: clamp(24px, 3vw, 34px);
      font-weight: 400;
      line-height: 1.25;
    }}
    .nf-desc {{
      font-size: 15px;
      color: var(--ink-soft);
      max-width: 440px;
      line-height: 1.75;
    }}
    .nf-desc-zh {{
      font-family: var(--zh-sans);
      font-size: 14px;
      color: var(--mute);
      margin-top: -8px;
    }}
    .nf-links {{
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 28px;
      margin-top: 12px;
    }}
  </style>
</head>
<body class="lang-en">
  <main class="nf-shell" id="main-content">
    <a class="nf-logo" href="/" aria-label="Lumière Australia">
      <img src="/assets/logo-black.svg" alt="Lumière Australia" width="500" height="500">
    </a>
    <div class="nf-code" aria-hidden="true">404</div>
    <h1 class="nf-title">This page could not be found.</h1>
    <p class="nf-desc">The link may have moved or is no longer available.</p>
    <p class="nf-desc-zh">页面可能已移动或暂不可用，请返回首页继续浏览。</p>
    <div class="nf-links">
      <a class="tlink" href="/">Return Home <span aria-hidden="true">→</span></a>
      <a class="tlink" href="/zh/">返回中文首页 <span aria-hidden="true">→</span></a>
    </div>
  </main>
</body>
</html>
"""


def build_multi_page(cfg: dict) -> list[str]:
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "assets" / "images").mkdir(parents=True, exist_ok=True)

    # Copy unmodified SVGs, optimized images, CSS, and JS
    shutil.copy2(ASSETS_SRC / "logo-black.svg", DIST / "assets" / "logo-black.svg")
    shutil.copy2(ASSETS_SRC / "logo-white.svg", DIST / "assets" / "logo-white.svg")
    shutil.copy2(ASSETS_SRC / "favicon.svg", DIST / "assets" / "favicon.svg")
    for img in (ASSETS_SRC / "images").glob("*.jpg"):
        shutil.copy2(img, DIST / "assets" / "images" / img.name)
    for vid in (ASSETS_SRC / "images").glob("*.mp4"):
        shutil.copy2(vid, DIST / "assets" / "images" / vid.name)
    css_bytes = (SRC_DIR / "styles.css").read_bytes()
    js_bytes = (SRC_DIR / "app.js").read_bytes()
    css_ver = hashlib.sha256(css_bytes).hexdigest()[:8]
    js_ver = hashlib.sha256(js_bytes).hexdigest()[:8]
    (DIST / "assets" / "styles.css").write_bytes(css_bytes)
    (DIST / "assets" / "app.js").write_bytes(js_bytes)

    all_routes: list[str] = []
    renderers = {
        "home": render_home,
        "about": render_about,
        "services": render_services,
        "work": render_work,
        "contact": render_contact,
    }

    for lang in ("en", "zh"):
        for page_key, _, _, _ in PAGES:
            route = route_path(page_key, lang)
            asset_fn = lambda rel, r=route: rel_asset(r, rel)
            href_fn = lambda target: rel_href(route, target, spa=False)
            body = renderers[page_key](lang, route, asset_fn, href_fn, cfg)
            write_page(route, render_shell(page_key, lang, body, cfg, css_ver=css_ver, js_ver=js_ver))
            all_routes.append(route)

        if cfg.get("show_authorized_brands", True):
            for idx, b in enumerate(BRANDS):
                route = route_path("case", lang, b["slug"])
                asset_fn = lambda rel, r=route: rel_asset(r, rel)
                href_fn = lambda target: rel_href(route, target, spa=False)
                body = render_case(lang, idx, route, asset_fn, href_fn, cfg)
                write_page(route, render_shell("case", lang, body, cfg, slug=b["slug"], css_ver=css_ver, js_ver=js_ver))
                all_routes.append(route)

    # Custom bilingual 404 page
    (DIST / "404.html").write_text(render_404(css_ver=css_ver), encoding="utf-8")

    # Generate sitemap.xml and robots.txt
    site_url = cfg["site_url"].rstrip("/")
    sitemap_entries = []
    for en_r in [r for r in all_routes if not r.startswith("/zh/")]:
        zh_r = "/zh/" + en_r.lstrip("/")
        sitemap_entries.append(
            f"  <url>\n"
            f"    <loc>{site_url}{en_r}</loc>\n"
            f'    <xhtml:link rel="alternate" hreflang="en" href="{site_url}{en_r}"/>\n'
            f'    <xhtml:link rel="alternate" hreflang="zh-Hans" href="{site_url}{zh_r}"/>\n'
            f'    <xhtml:link rel="alternate" hreflang="x-default" href="{site_url}{en_r}"/>\n'
            f"  </url>\n"
            f"  <url>\n"
            f"    <loc>{site_url}{zh_r}</loc>\n"
            f'    <xhtml:link rel="alternate" hreflang="en" href="{site_url}{en_r}"/>\n'
            f'    <xhtml:link rel="alternate" hreflang="zh-Hans" href="{site_url}{zh_r}"/>\n'
            f'    <xhtml:link rel="alternate" hreflang="x-default" href="{site_url}{en_r}"/>\n'
            f"  </url>"
        )
    sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(sitemap_entries)
        + "\n</urlset>\n"
    )
    (DIST / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")

    if cfg.get("allow_indexing"):
        robots_txt = f"User-agent: *\nAllow: /\nSitemap: {site_url}/sitemap.xml\n"
    else:
        robots_txt = "User-agent: *\nDisallow: /\n"
    (DIST / "robots.txt").write_text(robots_txt, encoding="utf-8")

    return all_routes


def data_uri(path: Path) -> str:
    ext = path.suffix.lower()
    mime = "image/svg+xml" if ext == ".svg" else ("image/png" if ext == ".png" else ("video/mp4" if ext == ".mp4" else "image/jpeg"))
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build_single_file_preview(cfg: dict) -> Path:
    uri_cache: dict[str, str] = {
        "logo-black.svg": data_uri(ASSETS_SRC / "logo-black.svg"),
        "logo-white.svg": data_uri(ASSETS_SRC / "logo-white.svg"),
        "favicon.svg": data_uri(ASSETS_SRC / "favicon.svg"),
    }
    for img in (ASSETS_SRC / "images").glob("*.jpg"):
        uri_cache[f"images/{img.name}"] = data_uri(img)

    asset_fn = lambda rel: f"__ASSET__:{rel}"
    href_fn = lambda target: rel_href("/", target, spa=True)

    renderers = {
        "home": lambda l, r, af, hf, c: render_home(l, r, af, hf, c, include_video=False),
        "about": render_about,
        "services": render_services,
        "work": render_work,
        "contact": render_contact,
    }

    views = []
    meta_map = {}

    for lang in ("en", "zh"):
        t = CONTENT[lang]
        for page_key, _, _, _ in PAGES:
            route = route_path(page_key, lang)
            body = renderers[page_key](lang, route, asset_fn, href_fn, cfg)
            is_default = route == "/"
            views.append(
                f'<div class="spa-view{" is-active" if is_default else ""}" '
                f'data-route="{route}" data-lang="{lang}" data-page="{page_key}" '
                f'style="display:{"block" if is_default else "none"}">{body}</div>'
            )
            meta_map[route] = {
                "lang": lang,
                "htmlLang": t["html_lang"],
                "page": page_key,
                "navKey": page_key,
                "title": t["titles"][page_key],
                "enRoute": f"#{route_path(page_key, 'en')}",
                "zhRoute": f"#{route_path(page_key, 'zh')}",
            }

        if cfg.get("show_authorized_brands", True):
            for idx, b in enumerate(BRANDS):
                route = route_path("case", lang, b["slug"])
                body = render_case(lang, idx, route, asset_fn, href_fn, cfg)
                views.append(
                    f'<div class="spa-view" data-route="{route}" data-lang="{lang}" data-page="case" '
                    f'style="display:none">{body}</div>'
                )
                meta_map[route] = {
                    "lang": lang,
                    "htmlLang": t["html_lang"],
                    "page": "case",
                    "navKey": "work",
                    "title": f'{b["name"]} — {t["titles"]["work"]}',
                    "enRoute": f"#{route_path('case', 'en', b['slug'])}",
                    "zhRoute": f"#{route_path('case', 'zh', b['slug'])}",
                }

    css = (SRC_DIR / "styles.css").read_text(encoding="utf-8")
    js = (SRC_DIR / "app.js").read_text(encoding="utf-8")

    nav_labels = {
        "en": {k: en_l for k, _, en_l, _ in PAGES},
        "zh": {k: zh_l for k, _, _, zh_l in PAGES},
        "routes": {
            "en": {k: f"#{route_path(k, 'en')}" for k, _, _, _ in PAGES},
            "zh": {k: f"#{route_path(k, 'zh')}" for k, _, _, _ in PAGES},
        },
        "chrome": {
            "en": {
                "menu": CONTENT["en"]["menu"],
                "close": CONTENT["en"]["close"],
                "tagline": CONTENT["en"]["footer_tagline"],
                "navHead": CONTENT["en"]["footer_nav_heading"],
                "wwu": CONTENT["en"]["footer_wwu"],
                "wwuReveal": cfg.get("public_enquiry_email") or CONTENT["en"]["footer_wwu_hover_fallback"],
                "wwuHref": f'mailto:{cfg["public_enquiry_email"]}' if cfg.get("public_enquiry_email") else "#/contact/",
                "loc": CONTENT["en"]["footer_loc"],
                "top": CONTENT["en"]["footer_top"],
            },
            "zh": {
                "menu": CONTENT["zh"]["menu"],
                "close": CONTENT["zh"]["close"],
                "tagline": CONTENT["zh"]["footer_tagline"],
                "navHead": CONTENT["zh"]["footer_nav_heading"],
                "wwu": CONTENT["zh"]["footer_wwu"],
                "wwuReveal": cfg.get("public_enquiry_email") or CONTENT["zh"]["footer_wwu_hover_fallback"],
                "wwuHref": f'mailto:{cfg["public_enquiry_email"]}' if cfg.get("public_enquiry_email") else "#/zh/contact/",
                "loc": CONTENT["zh"]["footer_loc"],
                "top": CONTENT["zh"]["footer_top"],
            },
        },
    }

    t_en = CONTENT["en"]
    nav_html = "".join(
        f'<a href="#{route_path(k, "en")}" data-nav-key="{k}"{aria_cur(k == "home")}>{escape(en_l)}</a>'
        for k, _, en_l, _ in PAGES
    )
    f_pages_spa = "".join(
        f'<a href="#{route_path(k, "en")}" data-nav-key="{k}"{aria_cur(k == "home")}>{escape(nav_labels["en"][k])}</a>'
        for k, _, _, _ in PAGES
    )

    spa_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{escape(t_en["titles"]["home"])}</title>
  <meta name="description" content="{escape(t_en["descriptions"]["home"])}">
  <meta name="robots" content="noindex,nofollow">
  <link rel="icon" href="{uri_cache["favicon.svg"]}" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Archivo:wght@300;400;500&family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Noto+Sans+SC:wght@300;400;500&family=Noto+Serif+SC:wght@400;500;600&display=swap" rel="stylesheet">
  <style>{css}</style>
</head>
<body class="lang-en" data-page="home">
  <a class="skip-link" href="#main-content">Skip to main content</a>

  <header class="site-header is-hidden" id="site-header">
    <div class="nav-bar">
      <a href="#/" id="header-home-link" aria-label="Lumière Australia">
        {render_brand_logo(asset_fn)}
      </a>
      <nav class="primary-nav" id="primary-nav" aria-label="Main navigation">
        {nav_html}
      </nav>
      <div class="nav-right">
        <div class="lang-switch" role="group" aria-label="Language switcher">
          <a href="#/" id="lang-en" lang="en" class="is-active" aria-current="true">English</a>
          <a href="#/zh/" id="lang-zh" lang="zh-Hans">中文</a>
        </div>
        <button type="button" class="menu-toggle" id="menu-toggle"
          aria-expanded="false" aria-controls="primary-nav"
          data-menu-label="Menu" data-close-label="Close">Menu</button>
      </div>
    </div>
  </header>

  <main id="main-content">
    {''.join(views)}
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <div class="footer-main">
        <div class="footer-brand">
          <a href="#/" id="footer-home-link" aria-label="Lumière Australia">
            {render_brand_logo(asset_fn, white=True)}
          </a>
          <p class="footer-tagline" id="footer-tagline">{escape(t_en["footer_tagline"])}</p>
          <div class="footer-wwu-wrap">
            <a class="wwu-pill" id="footer-wwu" href="#/contact/">
              <span class="wwu-default" id="footer-wwu-default">{escape(t_en["footer_wwu"])}</span>
              <span class="wwu-reveal" id="footer-wwu-reveal">{escape(nav_labels["chrome"]["en"]["wwuReveal"])}</span>
            </a>
          </div>
        </div>
        <div class="footer-col">
          <div class="footer-col-heading" id="footer-nav-head">{escape(t_en["footer_nav_heading"])}</div>
          <nav class="footer-nav-list footer-pages-list footer-dim-group" aria-label="Footer pages">
            {f_pages_spa}
          </nav>
        </div>
      </div>
      <div class="footer-bottom">
        <span id="footer-copy">© 2026 Lumière Australia · {escape(t_en["footer_loc"])}</span>
        <a class="back-top" href="#main-content"><span id="footer-top-label">{escape(t_en["footer_top"])}</span> <span class="chevron" aria-hidden="true">↑</span></a>
      </div>
    </div>
  </footer>

  <script>{js}</script>
  <script>
  (function(){{
    var ASSETS = {json.dumps(uri_cache, ensure_ascii=False)};
    var imgs = document.querySelectorAll('img[src^="__ASSET__:"]');
    for (var m = 0; m < imgs.length; m++) {{
      var key = imgs[m].getAttribute('src').slice(10);
      if (ASSETS[key]) imgs[m].setAttribute('src', ASSETS[key]);
    }}
    var META = {json.dumps(meta_map, ensure_ascii=False)};
    var NAV = {json.dumps(nav_labels, ensure_ascii=False)};
    function normalizeHash() {{
      var raw = (location.hash || '#/').replace(/^#/, '');
      var sectionAnchor = '';
      if (raw.indexOf('--') !== -1) {{
        var sp = raw.split('--');
        raw = sp[0];
        sectionAnchor = sp[1];
      }}
      if (!raw.startsWith('/')) raw = '/' + raw;
      if (raw === '/work' || raw === '/work/') raw = '/selected-work/';
      if (raw === '/zh/work' || raw === '/zh/work/') raw = '/zh/selected-work/';
      if (!raw.endsWith('/')) raw += '/';
      if (!META[raw]) raw = raw.startsWith('/zh/') ? '/zh/' : '/';
      return {{ route: raw, anchor: sectionAnchor }};
    }}
    function applySpaRoute() {{
      var parsed = normalizeHash();
      var r = parsed.route, info = META[r];
      var lang = info.lang, ch = NAV.chrome[lang];
      document.documentElement.lang = info.htmlLang;
      document.body.className = lang === 'zh' ? 'lang-zh' : 'lang-en';
      document.body.dataset.page = info.page;
      document.title = info.title;

      var views = document.querySelectorAll('.spa-view');
      var activeView = null;
      for (var i = 0; i < views.length; i++) {{
        var on = views[i].dataset.route === r;
        views[i].classList.toggle('is-active', on);
        views[i].style.display = on ? 'block' : 'none';
        if (on) activeView = views[i];
      }}

      var navLinks = document.querySelectorAll('[data-nav-key]');
      for (var j = 0; j < navLinks.length; j++) {{
        var k = navLinks[j].dataset.navKey;
        navLinks[j].textContent = NAV[lang][k];
        navLinks[j].setAttribute('href', NAV.routes[lang][k]);
        if (k === info.navKey) navLinks[j].setAttribute('aria-current', 'page');
        else navLinks[j].removeAttribute('aria-current');
      }}

      var homeHref = lang === 'zh' ? '#/zh/' : '#/';
      document.getElementById('header-home-link').setAttribute('href', homeHref);
      document.getElementById('footer-home-link').setAttribute('href', homeHref);

      var enBtn = document.getElementById('lang-en'), zhBtn = document.getElementById('lang-zh');
      enBtn.setAttribute('href', info.enRoute);
      zhBtn.setAttribute('href', info.zhRoute);
      enBtn.classList.toggle('is-active', lang === 'en');
      zhBtn.classList.toggle('is-active', lang === 'zh');

      var toggle = document.getElementById('menu-toggle');
      toggle.dataset.menuLabel = ch.menu;
      toggle.dataset.closeLabel = ch.close;
      toggle.textContent = ch.menu;

      document.getElementById('footer-tagline').textContent = ch.tagline;
      document.getElementById('footer-nav-head').textContent = ch.navHead;
      document.getElementById('footer-wwu').setAttribute('href', ch.wwuHref);
      document.getElementById('footer-wwu-default').textContent = ch.wwu;
      document.getElementById('footer-wwu-reveal').textContent = ch.wwuReveal;
      document.getElementById('footer-copy').textContent = '© 2026 Lumière Australia · ' + ch.loc;
      document.getElementById('footer-top-label').textContent = ch.top;

      window.scrollTo(0, 0);
      if (window.LumiereInit) window.LumiereInit(activeView || document);

      if (parsed.anchor && activeView) {{
        var target = activeView.querySelector('[data-service-id="' + parsed.anchor + '"]');
        if (target) {{
          var btn = target.querySelector('.service-trigger');
          if (btn && !target.classList.contains('is-open')) btn.click();
          setTimeout(function(){{ target.scrollIntoView({{ behavior: 'smooth', block: 'start' }}); }}, 80);
        }}
      }}
    }}
    window.addEventListener('hashchange', applySpaRoute);
    applySpaRoute();
  }})();
  </script>
</body>
</html>
"""
    preview_out = ROOT / "Lumiere-Preview.html"
    preview_out.write_text(spa_html, encoding="utf-8")

    handoff_html = ROOT / "lumiere-australia-handoff" / "lumiere-australia.html"
    if handoff_html.parent.exists():
        handoff_html.write_text(spa_html, encoding="utf-8")

    return preview_out


def main() -> None:
    cfg = load_config()
    routes = build_multi_page(cfg)
    preview = build_single_file_preview(cfg)
    print(f"Built {len(routes)} bilingual static routes in {DIST}/")
    print(f"Built self-contained offline preview at {preview.name} ({preview.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
