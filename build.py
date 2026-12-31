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

from src.content import BRANDS, CONTENT, PAGES, SERVICE_DETAILS, CHANTMILY_STORY
from src.case_studies import CASE_STUDIES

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
    if page_key == "service" and slug:
        return f"{prefix}services/{slug}/"
    for k, sub, _, _ in PAGES:
        if k == page_key:
            return f"{prefix}{sub}"
    return prefix


def rel_asset(route: str, asset_rel: str) -> str:
    # Production pages are served from the domain root, even when a CDN
    # rewrites a directory URL to its index file.
    return f"/assets/{asset_rel}"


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
        # Keep portrait and landscape source files as separate slides so both
        # are visible in the carousel on every viewport and browser.
        video_slides = (
            ("hero-light-landscape.mp4", "Lumière Australia landscape atmosphere film"),
            ("hero-light-portrait.mp4", "Lumière Australia portrait atmosphere film"),
        )
        for video_index, (video_name, video_alt) in enumerate(video_slides):
            active = " is-active" if video_index == 0 else ""
            slides_html.append(
                f'<div class="hero-slide{active}">'
                f'<video muted loop playsinline webkit-playsinline{" autoplay" if video_index == 0 else ""} preload="{"auto" if video_index == 0 else "none"}" poster="{asset_fn("images/atmosphere-01-flower.jpg")}" aria-label="{video_alt}">'
                f'<source src="{asset_fn("images/" + video_name)}" type="video/mp4">'
                "</video></div>"
            )
            dots_html.append(
                f'<button type="button" class="{"is-active" if video_index == 0 else ""}" '
                f'aria-label="Slide {video_index + 1}" aria-pressed="{"true" if video_index == 0 else "false"}"><span></span></button>'
            )
        offset = len(video_slides)
    for idx_img, (img_name, alt_en, alt_zh) in enumerate(HERO_SLIDES):
        i = idx_img + offset
        active = " is-active" if i == 0 else ""
        prio = ' fetchpriority="high"' if i == 0 else ' loading="lazy"'
        alt = alt_en if lang == "en" else alt_zh
        if img_name == "atmosphere-05-figures.jpg":
            slides_html.append(
                f'<div class="hero-slide{active}">'
                f'<video muted loop playsinline webkit-playsinline preload="none" '
                f'poster="{asset_fn("images/" + img_name)}" aria-label="{escape(alt)}">'
                f'<source src="{asset_fn("images/hero-figures-silent.mp4")}" type="video/mp4"></video></div>'
            )
        else:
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

    # Authorized brand wordmarks row retained as a continuous collaboration marquee
    brands_block = ""
    if cfg.get("show_authorized_brands", True):
        brand_links = "".join(
            f'<a class="{b["font_class"]}" href="{escape(href_fn(route_path("case", lang, b["slug"])))}">{escape(b["name"])}</a>'
            for b in BRANDS
        )
        brands_block = (
            f'<div class="why-brands">'
            f'<div class="eyebrow">{escape(t["why_brands_kicker"])}</div>'
            f'<div class="brand-strip" aria-label="{escape(t["why_brands_kicker"])}">'
            f'<div class="brand-strip-track">'
            f'<div class="brand-strip-group">{brand_links}</div>'
            f'<div class="brand-strip-group" aria-hidden="true">{brand_links}</div>'
            f'</div></div>'
            f"</div>"
        )

    hero_tag = t["hero_tag"]
    comma = "，" if lang == "zh" else ","
    before, separator, after = hero_tag.partition(comma)
    hero_title = (f'<span class="hero-clause">{escape(before + separator)}</span>'
                  f'{" " if lang == "en" else ""}<span class="hero-clause">{escape(after.strip())}</span>') if separator else escape(hero_tag)
    home_html = f"""
<section class="hero" aria-label="Lumière Australia">
  <div class="hero-slides">{''.join(slides_html)}</div>
  <div class="hero-center">
    {render_brand_logo(asset_fn, white=True, extra_cls="hero-logo")}
    <div class="hero-message">
      <h1 class="hero-title">{hero_title}</h1>
      <p class="hero-positioning-detail">{'中澳 · 品牌与市场顾问' if lang == 'zh' else 'Brand &amp; Market Consultancy · China &amp; Australia'}</p>
    </div>
  </div>
  <div class="hero-foot">
    <div class="hero-dots" role="group" aria-label="Hero slides">{''.join(dots_html)}</div>
    <button type="button" class="hero-scroll-hint" data-home-next>{escape(t["hero_scroll"])}</button>
    <div class="hero-lang-switch" role="group" aria-label="{escape(t["lang_switch_label"])}">
      <a href="{escape(href_fn(route_path("home", "en")))}" lang="en" class="{"is-active" if lang == "en" else ""}"{aria_cur(lang == "en", "true")}>EN</a>
      <span aria-hidden="true">/</span>
      <a href="{escape(href_fn(route_path("home", "zh")))}" lang="zh-Hans" class="{"is-active" if lang == "zh" else ""}"{aria_cur(lang == "zh", "true")}>中文</a>
    </div>
  </div>
</section>

<div class="home-sheet">
  <section class="intro-section">
    <div class="wrap intro-grid">
      <div class="intro-left">
        <div class="eyebrow">{escape(t["home_intro_kicker"])}</div>
        <h2>{escape(t["home_intro_h2"])}</h2>
        <p class="intro-lede">{escape(t["home_lede"])}</p>
        <a class="tlink home-section-link" href="{escape(href_fn(route_path("about", lang)))}">{escape(t["home_about_link"])} <span aria-hidden="true">→</span></a>
      </div>
      <div class="intro-right">
        <div class="intro-image">
          <img src="{asset_fn("images/home-about-light.webp")}" alt="" loading="lazy">
        </div>
      </div>
    </div>
  </section>

  <section class="home-expertise">
    <div class="wrap">
      <div class="expertise-heading"><h2>{escape(t["home_expertise_kicker"])}</h2></div>
      <p class="expertise-intro">{escape(t["home_expertise_intro"])}</p>
      <div class="services-list home-service-list">
        {''.join(render_home_service_row(s) for s in t["services"])}
      </div>
      <a class="tlink home-services-link" href="{escape(href_fn(route_path("services", lang)))}">{"探索更多服务" if lang == "zh" else "Explore all services"} <span aria-hidden="true">→</span></a>
    </div>
  </section>
  {f'''<section class="home-work"><div class="wrap">
    <div class="expertise-heading"><h2>{escape(t["home_work_kicker"])}</h2>
      <a class="tlink" href="{escape(href_fn(route_path("work", lang)))}">{"查看全部项目" if lang == "zh" else "View all projects"} <span aria-hidden="true">→</span></a></div>
    <p class="expertise-intro">{escape(t["home_work_intro"])}</p>
    <div class="home-work-grid">
      {''.join(f'<a class="home-work-card" href="{escape(href_fn(route_path("case", lang, b["slug"])))}"><img src="{asset_fn("images/" + b["image"])}" alt="" loading="lazy"><div><span class="eyebrow">{escape(b[lang]["scope"])}</span><h3>{escape(b["name"])} <span aria-hidden="true">→</span></h3><p>{escape(b[lang]["summary"])}</p></div></a>' for b in BRANDS[:2])}
    </div></div></section>''' if cfg.get("show_authorized_brands", True) else ""}
  <section class="why-section brand-only">
    <div class="wrap">
      {brands_block}
    </div>
  </section>
</div>
"""
    if cfg.get("home_mode") == "directory":
        labels = ("导航", "首页", "关于我们", "服务", "合作案例", "联系我们", "返回首页") if lang == "zh" else ("Navigation", "Home", "About us", "Services", "Selected work", "Contact", "Back to home")
        links = "".join(
            f'<a class="directory-link" href="{escape(href_fn(route_path(key, lang)))}">{escape(label)}</a>'
            for key, label in zip(("about", "services", "work", "contact"), labels[2:6])
        )
        directory = f"""
<section class="home-directory" aria-label="{labels[0]}" aria-hidden="true" inert>
  <div class="directory-backdrop" aria-hidden="true"></div>
  <div class="directory-inner">
    <div class="directory-language" role="group" aria-label="{escape(t["lang_switch_label"])}">
      <a data-directory-lang href="{escape(href_fn(route_path("home", "en")))}" lang="en" class="{"is-active" if lang == "en" else ""}"{aria_cur(lang == "en", "true")}>EN</a>
      <span aria-hidden="true">/</span>
      <a data-directory-lang href="{escape(href_fn(route_path("home", "zh")))}" lang="zh-Hans" class="{"is-active" if lang == "zh" else ""}"{aria_cur(lang == "zh", "true")}>中文</a>
    </div>
    <nav class="directory-links" aria-label="{labels[0]}">
      {links}
    </nav>
    <p class="directory-services">{escape(" · ".join(("商业战略", "品牌增长", "市场拓展") if lang == "zh" else ("BUSINESS STRATEGY", "BRAND GROWTH", "MARKET EXPANSION")))}</p>
  </div>
</section>"""
        return home_html.split('<div class="home-sheet">', 1)[0] + directory
    return home_html


def render_about(lang: str, route: str, asset_fn, href_fn, cfg: dict) -> str:
    t = CONTENT[lang]
    title = "关于我们" if lang == "zh" else "About Us"
    sections = "".join(
        f'<article class="profile-card" tabindex="0" id="profile-{lang}-{escape(num)}">'
        f'<div class="profile-card-media"><img draggable="false" src="{asset_fn("images/" + image)}" alt="" loading="lazy"></div>'
        f'<h3 class="profile-card-trigger">'
        f'<span class="profile-card-number">{escape(num)}</span>'
        f'<span class="profile-card-title">{escape(heading)}</span></h3>'
        f'<div class="profile-card-copy" id="profile-copy-{lang}-{escape(num)}"><p>{escape(copy)}</p></div>'
        f'</article>'
        for num, heading, copy, image in t["about_cards"]
    )
    intro_paragraphs = "".join(f"<p>{escape(paragraph)}</p>" for paragraph in t["about_intro"].splitlines() if paragraph.strip())
    return f"""
<article class="profile-page">
  <div class="profile-container">
    <div class="profile-overview">
      <div class="profile-overview-copy">
        <h1 class="profile-title">{title}</h1>
        <blockquote class="profile-quote"><p>{escape(t["about_quote"])}</p></blockquote>
        <div class="profile-intro">{intro_paragraphs}</div>
      </div>
      <figure class="profile-image">
        <img src="{asset_fn("images/atmosphere-04-bokeh.jpg")}" alt="" loading="eager">
      </figure>
    </div>
    <section class="profile-sections" aria-label="{escape(t["how_h2"])}">
      <div class="profile-chapter-label">{'协作理念' if lang == 'zh' else 'Our Approach'}</div>
      <h2 class="profile-sections-title">{escape(t["how_h2"])}</h2>
      <div class="profile-cards">{sections}</div>
    </section>
    <div class="cta-row profile-cta">
      <a class="tlink" href="{escape(href_fn(route_path("services", lang)))}">{escape(t["cta_services"])} <span aria-hidden="true">→</span></a>
    </div>
  </div>
</article>
"""


def render_home_service_row(svc: dict) -> str:
    return (
        f'<article class="home-service-row">'
        f'<h3>{escape(svc["title"])}</h3><span class="num">{escape(svc["num"])}</span>'
        f'</article>'
    )


def render_services(lang: str, route: str, asset_fn, href_fn, cfg: dict) -> str:
    t = CONTENT[lang]
    intro = ("围绕品牌在澳洲市场的实际需求，我们结合商业判断与本地执行经验，提供可独立开展或灵活组合的服务。"
             if lang == "zh" else
             "We bring commercial perspective and local experience to the needs of brands in Australia. Our services can be commissioned individually or combined around a shared goal.")
    images = {
        "market-entry": "atmosphere-05-figures.jpg",
        "brand-incubation": "atmosphere-01-flower.jpg",
        "integrated-marketing": "atmosphere-02-silk.jpg",
        "creator-campaigns": "atmosphere-03-veil.jpg",
    }
    sections, visuals = [], []
    for i, svc in enumerate(t["services"]):
        slug = svc["id"]
        panel_id = f"service-panel-{lang}-{slug}"
        detail = SERVICE_DETAILS[lang][slug]
        scope_label = "服务范围" if lang == "zh" else "Scope"
        output_label = "交付成果" if lang == "zh" else "What you receive"
        scope_items = "".join(f'<li>{escape(tag)}</li>' for tag in svc["tags"])
        sections.append(
            f'<section class="service-item {"is-open" if i == 0 else ""}" id="{escape(slug)}">'
            f'<h2 class="service-heading"><button type="button" class="service-trigger" aria-expanded="{"true" if i == 0 else "false"}" aria-controls="{panel_id}">'
            f'<span class="num">{escape(svc["num"])}</span><span class="service-name"><small class="service-category">{escape(svc["kicker"])}</small>{escape(svc["title"])}</span>'
            f'<span class="icon" aria-hidden="true">+</span></button></h2>'
            f'<div class="service-panel" id="{panel_id}" {"inert" if i else ""}><div class="service-panel-inner">'
            f'<p class="service-tagline"><em>{escape(svc["tagline"])}</em></p>'
            f'<p class="service-summary">{escape(svc["body"])}</p>'
            f'<div class="service-scope"><h3>{scope_label}</h3><ul>{scope_items}</ul></div>'
            f'<div class="service-deliverable"><h3>{output_label}</h3><p>{escape(detail["output"])}</p></div>'
            f'<figure class="service-mobile-visual"><img src="{asset_fn("images/" + images[slug])}" alt="" loading="lazy"></figure>'
            f'</div></div></section>'
        )
        visuals.append(
            f'<figure class="editorial-service-image {"is-active" if i == 0 else ""}" data-service-visual="{escape(slug)}" aria-hidden="true">'
            f'<img src="{asset_fn("images/" + images[slug])}" alt="" loading="{"eager" if i == 0 else "lazy"}"></figure>'
        )
    return f"""
<div class="services-editorial"><div class="wrap">
  <header class="services-editorial-intro"><h1>{escape(t["svc_h1"])}</h1><p>{escape(intro)}</p></header>
  <div class="services-editorial-layout">
    <div class="services-list">{''.join(sections)}</div>
    <div class="editorial-service-visuals">{''.join(visuals)}</div>
  </div>
  <div class="services-editorial-end"><a class="tlink" href="{escape(href_fn(route_path("work", lang)))}">{"我们的合作案例" if lang == "zh" else "Our selected work"} <span aria-hidden="true">→</span></a></div>
</div></div>
"""


def render_service_detail(lang: str, slug: str, asset_fn, href_fn, cfg: dict) -> str:
    svc = next(s for s in CONTENT[lang]["services"] if s["id"] == slug)
    detail = SERVICE_DETAILS[lang][slug]
    labels = (
        ("服务范围", "预期交付", "返回服务", "聊聊你的项目")
        if lang == "zh" else
        ("Scope of work", "Indicative deliverables", "Back to services", "Discuss your project")
    )
    scope = "".join(
        f'<article class="detail-scope-item"><h3>{escape(title)}</h3>{f"<p>{escape(copy)}</p>" if copy else ""}</article>'
        for title, copy in detail["scope"]
    )
    return f"""
<section class="page-hero service-detail-hero"><div class="wrap">
  <a class="tlink" href="{escape(href_fn(route_path("services", lang)))}">← {labels[2]}</a>
  <div class="eyebrow">{escape(svc["num"])} · {escape(CONTENT[lang]["svc_kicker"])}</div>
  <h1>{escape(svc["title"])}</h1>
  <p class="page-standfirst">{escape(svc["body"])}</p>
</div></section>
<section class="service-detail-scope"><div class="wrap">
  <h2>{labels[0]}</h2><div class="detail-scope-grid">{scope}</div>
  <div class="detail-output"><h2>{labels[1]}</h2><p>{escape(detail["output"])}</p></div>
  <a class="tlink" href="{escape(href_fn(route_path("contact", lang)))}">{labels[3]} <span aria-hidden="true">→</span></a>
</div></section>
"""


def render_work(lang: str, route: str, asset_fn, href_fn, cfg: dict) -> str:
    t = CONTENT[lang]
    quad_block = ""
    if cfg.get("show_authorized_brands", True):
        cards = []
        panels = []
        language = 1 if lang == "zh" else 0
        for i, brand in enumerate(BRANDS):
            thumbnail = (f'<img src="{asset_fn("images/" + brand["image"])}" alt="" loading="lazy" draggable="false">'
                         if brand.get("image") else '<div class="portfolio-placeholder" aria-hidden="true"></div>')
            if brand["slug"] == "bowwloo":
                thumbnail += f'<i class="bowwloo-mark" aria-hidden="true"><img src="{asset_fn("images/bowwloo-mark.png")}" alt="" draggable="false"></i>'
            active = " is-active" if i == 0 else ""
            cards.append(
                f'<button type="button" class="portfolio-card{active}" data-project="{escape(brand["slug"])}" '
                f'aria-label="{escape(brand["name"])}" aria-pressed="{str(i == 0).lower()}">{thumbnail}<span>{escape(brand["name"])}</span></button>'
            )
            study = CASE_STUDIES.get(brand["slug"])
            if study:
                category = study["category"][language]
                intro = study["intro"][language]
                sections = study["sections"]
                details = "".join(f'<div><h4>{escape(title[language])}</h4><p>{escape(body[language])}</p></div>'
                                  for title, body in sections)
            else:
                category = brand[lang]["scope"]
                intro = brand[lang]["summary"]
                details = "".join(f'<div><h4>{escape(title)}</h4><p>{escape(body)}</p></div>'
                                  for title, body in brand[lang]["quad"][1:3])
            detail_image = brand.get("detail_image") or brand.get("image")
            visual = (f'<img src="{asset_fn("images/" + detail_image)}" alt="" loading="lazy">'
                      if detail_image else '<div class="portfolio-placeholder" aria-hidden="true"></div>')
            panels.append(
                f'<section class="portfolio-panel" data-project="{escape(brand["slug"])}" {"hidden" if i else ""}>'
                f'<div class="portfolio-panel-copy"><div class="eyebrow">{escape(category)}</div>'
                f'<h2>{escape(brand["name"])}</h2><p>{escape(intro)}</p>'
                f'<div class="portfolio-panel-details">{details}</div></div>'
                f'<figure class="portfolio-panel-image">{visual}</figure></section>'
            )
        quad_block = (
            f'<div class="portfolio-gallery"><div class="portfolio-track" aria-label="{escape(t["work_grid_kicker"])}">'
            f'{"".join(cards)}</div><div class="portfolio-panels">{"".join(panels)}</div></div>'
        )

    return f"""
<div class="work-overview">
<section class="page-hero work-hero">
  <div class="wrap work-hero-grid">
    <h1>{escape(t["work_h1"])}</h1>
    <div class="work-hero-copy">
      <p class="page-standfirst">{escape(t["work_intro"])}</p>
      <a class="work-hero-action" href="{escape(href_fn(route_path("contact", lang)))}">{escape(t["work_cta"])} <span aria-hidden="true">→</span></a>
    </div>
  </div>
</section>

<section class="work-section portfolio-section">
  <div class="wrap">
    {quad_block}
  </div>
</section>
</div>
"""


def render_editorial_case(lang: str, brand_idx: int, asset_fn, href_fn) -> str:
    brand = BRANDS[brand_idx]
    bl = brand[lang]
    next_brand = BRANDS[(brand_idx + 1) % len(BRANDS)]
    t = CONTENT[lang]
    label = "氛围示意" if lang == "zh" else "Visual study"
    draft = "项目介绍草稿 · 待项目团队核实" if lang == "zh" else "Editorial draft · Pending project-team review"
    if brand["slug"] in CASE_STUDIES:
        study = CASE_STUDIES[brand["slug"]]
        language = 1 if lang == "zh" else 0
        intro_title = "项目背景" if lang == "zh" else "Project context"
        deck = CHANTMILY_STORY[lang]["deck"] if brand["slug"] == "chantmily" else bl["summary"]
        story = {
            "deck": deck,
            "sections": [(intro_title, [study["intro"][language]])] +
                        [(title[language], [body[language]]) for title, body in study["sections"]]
        }
    else:
        context, challenge, strategy, execution = [body for _, body in bl["quad"]]
        titles = ("品牌与市场背景", "策略与执行范围", "项目交付与成效") if lang == "zh" else (
            "Brand & Market Context", "Strategy & Scope of Work", "Deliverables & Outcomes"
        )
        pending = "实际交付与项目成效待项目团队确认。" if lang == "zh" else "Final deliverables and results are subject to project-team confirmation."
        story = {
            "deck": bl["summary"],
            "sections": [(titles[0], [context, challenge]), (titles[1], [strategy]), (titles[2], [execution, pending])]
        }
    sections = []
    for i, (title, paragraphs) in enumerate(story["sections"]):
        copy = "".join(f"<p>{escape(paragraph)}</p>" for paragraph in paragraphs)
        image = brand.get("detail_image") or BRANDS[(brand_idx + i + 1) % 5]["image"]
        sections.append(
            f'<section class="chantmily-chapter"><div class="chantmily-copy"><h2>{escape(title)}</h2>{copy}</div>'
            f'<figure class="chantmily-figure"><img src="{asset_fn("images/" + image)}" alt="" loading="lazy">'
            f'<figcaption>{label}</figcaption></figure></section>'
        )
    return f"""
<article class="chantmily-editorial">
  <header class="chantmily-cover wrap">
    <figure class="chantmily-cover-image">
      {('<img src="' + asset_fn("images/" + brand["image"]) + '" alt="" loading="eager">') if brand.get("image") else '<span class="portfolio-placeholder"></span>'}
      <figcaption>{label}</figcaption>
    </figure>
    <a class="case-back" href="{escape(href_fn(route_path("work", lang)))}"><span aria-hidden="true">←</span> {escape(t["work_back"])}</a>
    <div class="chantmily-cover-grid">
      <div class="chantmily-heading">
        <div class="eyebrow">{escape(bl["scope"])}</div>
        <h1>{escape(brand["name"])}</h1>
        <p>{escape(story["deck"])}</p>
      </div>
    </div>
  </header>
  <div class="chantmily-chapters wrap">{"".join(sections)}
    <p class="chantmily-draft">{draft}</p>
  </div>
</article>
<a class="case-next-banner" href="{escape(href_fn(route_path("case", lang, next_brand["slug"])))}">
  <div class="wrap"><div class="eyebrow">{escape(t["work_next_case"])}</div>
  <div class="case-next-name">{escape(next_brand["name"])}</div>
  <span class="case-next-go">{escape(t["work_open_case"])} →</span></div>
</a>
"""


def render_case(lang: str, brand_idx: int, route: str, asset_fn, href_fn, cfg: dict) -> str:
    return render_editorial_case(lang, brand_idx, asset_fn, href_fn)


def render_contact(lang: str, route: str, asset_fn, href_fn, cfg: dict) -> str:
    t = CONTENT[lang]
    f = t["form_fields"]
    ph = t["form_placeholders"]
    form_mode = "netlify_forms" if cfg.get("netlify_forms") else ("endpoint" if cfg.get("form_endpoint") else cfg.get("form_mode", "preview_download"))
    endpoint = cfg.get("form_endpoint") or ""
    netlify_attr = ' data-netlify="true" name="lumiere-enquiry"' if cfg.get("netlify_forms") else ""
    netlify_hidden = '<input type="hidden" name="form-name" value="lumiere-enquiry">' if cfg.get("netlify_forms") else ""
    preview_notice = f'<div class="form-notice">{escape(t["form_preview_notice"])}</div>' if form_mode == "preview_download" else ""

    return f"""
<section class="contact-hero">
  <div class="contact-hero-media" aria-hidden="true">
    <img src="{asset_fn("images/atmosphere-01-flower.jpg")}" alt="">
  </div>
  <div class="wrap contact-hero-grid">
    <div class="contact-hero-copy"><h1>{escape(t["contact_h1"])}</h1><p class="contact-hero-subtitle">{escape(t["contact_body"])}</p></div>
  </div>
</section>

<section class="contact-form-section" id="enquiry-section">
  <div class="wrap contact-grid">
    <aside class="contact-direct">
      <h2>{"联系方式" if lang == "zh" else "Contact"}</h2>
      <div class="contact-direct-links">
        <a href="tel:+61492951333">+61 492 951 333</a>
        <!--email_off--><a href="mailto:lyn@lumiereaustralia.com.au">lyn@lumiereaustralia.com.au</a><!--/email_off-->
      </div>
      <div class="contact-socials">{social_links()}</div>
    </aside>
    <form class="enquiry-form" novalidate
      data-mode="{escape(form_mode)}"
      data-endpoint="{escape(endpoint)}"
      data-msg-error="{escape(t["form_error"])}"
      data-msg-success="{escape(t["form_success"])}"
      data-msg-preview-ready="{escape(t["form_preview_ready"])}"{netlify_attr}>
      {netlify_hidden}
      <input type="text" name="_honey" class="hp-field" tabindex="-1" autocomplete="off" aria-hidden="true">
      <input type="hidden" name="_subject" value="New Website Enquiry — Lumière Australia">
      <input type="hidden" name="website" value="">
      <input type="hidden" name="_template" value="table">
      <input type="hidden" name="_captcha" value="false">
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
          <label for="f-website-{lang}">{"电话（选填）" if lang == "zh" else "Phone number (optional)"}</label>
          <input id="f-website-{lang}" name="phone" type="tel" autocomplete="tel" maxlength="60" placeholder="+61">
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


def social_links() -> str:
    return '''
  <div class="footer-socials" aria-label="Social links">
    <a href="https://www.instagram.com/" target="_blank" rel="noopener noreferrer" aria-label="Instagram"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg></a>
    <a href="https://www.linkedin.com/" target="_blank" rel="noopener noreferrer" aria-label="LinkedIn"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M4 9h3v12H4zM5.5 3a1.8 1.8 0 1 0 0 3.6 1.8 1.8 0 0 0 0-3.6zM10 9h3v1.7c.7-1.2 2-2 3.8-2 3.1 0 4.2 2 4.2 5.4V21h-3v-6.1c0-1.9-.4-3.2-2.3-3.2-2 0-2.7 1.5-2.7 3.4V21h-3z"/></svg></a>
    <a href="https://weixin.qq.com/" target="_blank" rel="noopener noreferrer" aria-label="WeChat"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M10 3C5 3 1.5 6.2 1.5 10c0 2.3 1.3 4.3 3.5 5.6L4 19l3.6-2.1c.8.2 1.5.3 2.4.3h.7a6.8 6.8 0 0 1-.5-2.5c0-4.2 4-7.4 8.6-7.4C17.4 4.7 14 3 10 3z"/><path d="M17 8.5c-3.8 0-6.7 2.7-6.7 6s2.9 5.9 6.7 5.9l1.7-.2 2.8 1.5-.7-2.5c1.6-1.1 2.5-2.7 2.5-4.7 0-3.3-2.8-6-6.3-6z"/></svg></a>
  </div>
'''


def footer_details(lang: str) -> str:
    location = "中国 · 澳大利亚" if lang == "zh" else "China · Australia"
    return f"""
<div class="footer-details">
  <p class="footer-address" id="footer-tagline">{location}</p>
  <div class="footer-contact">
    <a href="tel:+61492951333">+61 492 951 333</a>
    <!--email_off--><a href="mailto:lyn@lumiereaustralia.com.au">lyn@lumiereaustralia.com.au</a><!--/email_off-->
  </div>
  {social_links()}
</div>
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

    if page_key == "service" and slug:
        svc = next(s for s in t["services"] if s["id"] == slug)
        title = f'{svc["title"]} — Lumière Australia'
        desc = svc["body"]
        og_img_name = "atmosphere-01-flower.jpg"
        og_img_alt = "Lumière Australia"
    elif page_key == "case" and slug:
        brand = next(b for b in BRANDS if b["slug"] == slug)
        title = f'{brand["name"]} — {t["titles"]["work"]}'
        desc = brand[lang]["summary"]
        og_img_name = brand["image"] or "atmosphere-01-flower.jpg"
        og_img_alt = f'{brand["name"]} — Lumière Australia'
    else:
        title = t["titles"][page_key]
        desc = t["descriptions"][page_key]
        og_img_name = "atmosphere-01-flower.jpg"
        og_img_alt = "Lumière Australia — Melbourne brand consultancy"

    og_img_url = f"{site_url}/assets/images/{og_img_name}"
    robots = "index,follow" if cfg.get("allow_indexing") else "noindex,nofollow"
    asset_fn = lambda rel: rel_asset(route, rel)
    active_nav_key = "work" if page_key == "case" else ("services" if page_key == "service" else page_key)
    # Keep the layout and behavior with the document so a stale or blocked
    # asset request cannot leave the production page partially styled.
    page_css = (SRC_DIR / "styles.css").read_text(encoding="utf-8")
    page_js = (SRC_DIR / "app.js").read_text(encoding="utf-8").replace("</script", "<\\/script")
    menu_media = ""
    if page_key != "home":
        slides = []
        for name in ("hero-light-landscape.mp4", "hero-light-portrait.mp4"):
            slides.append(
                f'<div class="hero-slide"><video muted loop playsinline webkit-playsinline preload="none" '
                f'poster="{asset_fn("images/atmosphere-01-flower.jpg")}">'
                f'<source src="{asset_fn("images/" + name)}" type="video/mp4"></video></div>'
            )
        for name, _, _ in HERO_SLIDES:
            if name == "atmosphere-05-figures.jpg":
                slides.append(
                    f'<div class="hero-slide"><video muted loop playsinline webkit-playsinline preload="none" '
                    f'poster="{asset_fn("images/" + name)}"><source src="{asset_fn("images/hero-figures-silent.mp4")}" '
                    f'type="video/mp4"></video></div>'
                )
            else:
                slides.append(f'<div class="hero-slide"><img data-src="{asset_fn("images/" + name)}" alt=""></div>')
        menu_media = '<template id="menu-media-template"><div class="hero-slides">' + "".join(slides) + '</div></template>'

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
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500&family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Noto+Sans+SC:wght@300;400;500&family=Noto+Serif+SC:wght@400;500;600&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
  <style>{page_css}</style>{json_ld}
</head>
<body class="{body_cls}" data-page="{page_key}">
  <a class="skip-link" href="#main-content">{escape(t["skip"])}</a>

  <header class="{header_cls}" id="site-header">
    <div class="nav-bar">
      <a id="header-home-link" href="{escape(route_path("home", lang))}" aria-label="Lumière Australia — {escape(page_map["home"])}">
        {render_brand_logo(asset_fn)}
      </a>
      <nav class="primary-nav" id="primary-nav" aria-label="{escape(t["nav_label"])}">
        {''.join(nav_links)}
      </nav>
      <div class="nav-right">
        <div class="lang-switch" role="group" aria-label="{escape(t["lang_switch_label"])}">
          <a href="{escape(en_route)}" lang="en" class="{"is-active" if lang == "en" else ""}"{aria_cur(lang == "en", "true")}>EN</a>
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
          <a href="{escape(route_path("home", lang))}" aria-label="Lumière Australia">{render_brand_logo(asset_fn, white=True)}</a>
        </div>
        {footer_details(lang)}
      </div>
      <nav class="footer-navigation" aria-label="{escape(t["footer_nav_heading"])}">{f_pages}</nav>
      <div class="footer-bottom">
        <span>© 2026 Lumière Australia</span>

        <a class="back-top" href="#main-content"><span>{escape(t["footer_top"])}</span> <span class="chevron" aria-hidden="true">↑</span></a>
      </div>
    </div>
  </footer>

  {menu_media}
  <script>{page_js}</script>
</body>
</html>
"""


def write_page(route: str, html_str: str) -> None:
    rel = route.strip("/")
    out_dir = DIST / rel if rel else DIST
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text("\n".join(line.rstrip() for line in html_str.split("\n")), encoding="utf-8")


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
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500&family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Noto+Sans+SC:wght@300;400;500&family=Noto+Serif+SC:wght@400;500;600&display=swap" rel="stylesheet">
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
    for img in (p for p in (ASSETS_SRC / "images").iterdir() if p.suffix.lower() in {".jpg", ".webp", ".png"}):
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
    mime = {".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".mp4": "video/mp4"}.get(ext, "image/jpeg")
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build_single_file_preview(cfg: dict) -> Path:
    uri_cache: dict[str, str] = {
        "logo-black.svg": data_uri(ASSETS_SRC / "logo-black.svg"),
        "logo-white.svg": data_uri(ASSETS_SRC / "logo-white.svg"),
        "favicon.svg": data_uri(ASSETS_SRC / "favicon.svg"),
    }
    for img in (p for p in (ASSETS_SRC / "images").iterdir() if p.suffix.lower() in {".jpg", ".webp", ".png"}):
        uri_cache[f"images/{img.name}"] = data_uri(img)
    for vid in (ASSETS_SRC / "images").glob("*.mp4"):
        uri_cache[f"images/{vid.name}"] = data_uri(vid)

    asset_fn = lambda rel: f"__ASSET__:{rel}"
    href_fn = lambda target: rel_href("/", target, spa=True)

    renderers = {
        "home": lambda l, r, af, hf, c: render_home(l, r, af, hf, c, include_video=True),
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
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500&family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Noto+Sans+SC:wght@300;400;500&family=Noto+Serif+SC:wght@400;500;600&display=swap" rel="stylesheet">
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
          <a href="#/" id="lang-en" lang="en" class="is-active" aria-current="true">EN</a>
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
          <a href="#/" id="footer-home-link" aria-label="Lumière Australia">{render_brand_logo(asset_fn, white=True)}</a>
        </div>
        {footer_details("en")}
      </div>
      <nav class="footer-navigation" aria-label="Navigation">{ "".join(f'<a href="#{route_path(k, "en")}" data-footer-page="{k}">{escape(label_en)}</a>' for k, _, label_en, _ in PAGES) }</nav>
      <div class="footer-bottom">
        <span id="footer-copy">© 2026 Lumière Australia</span>

        <a class="back-top" href="#main-content"><span id="footer-top-label">{escape(t_en["footer_top"])}</span> <span class="chevron" aria-hidden="true">↑</span></a>
      </div>
    </div>
  </footer>

  <script>{js}</script>
  <script>
  (function(){{
    var ASSETS = {json.dumps(uri_cache, ensure_ascii=False)};
    var assetNodes = document.querySelectorAll('[src^="__ASSET__:"], [poster^="__ASSET__:"]');
    for (var m = 0; m < assetNodes.length; m++) {{
      ['src', 'poster'].forEach(function(attr) {{
        var value = assetNodes[m].getAttribute(attr);
        if (value && value.indexOf('__ASSET__:') === 0) {{
          var key = value.slice(10);
          if (ASSETS[key]) assetNodes[m].setAttribute(attr, ASSETS[key]);
        }}
      }});
    }}
    document.querySelectorAll('video').forEach(function(video) {{
      video.load();
      if (video.closest('.hero-slide.is-active')) {{
        var playPromise = video.play();
        if (playPromise && playPromise.catch) playPromise.catch(function() {{}});
      }}
    }});
    var META = {json.dumps(meta_map, ensure_ascii=False)};
    var NAV = {json.dumps(nav_labels, ensure_ascii=False)};
    var currentRoute = null;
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
      var siteHeader = document.getElementById('site-header');
      var menuWasOpen = !!(siteHeader && siteHeader.classList.contains('menu-open'));
      var parsed = normalizeHash();
      var r = parsed.route, info = META[r];
      var previousInfo = currentRoute ? META[currentRoute] : null;
      var keepViewport = !!(previousInfo && previousInfo.page === info.page && previousInfo.lang !== info.lang);
      var previousScrollY = window.scrollY || window.pageYOffset || 0;
      var oldView = document.querySelector('.spa-view.is-active');
      var languageState = keepViewport && oldView && window.LumiereLanguageState
        ? window.LumiereLanguageState.capture(oldView) : null;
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
      document.querySelectorAll('[data-footer-page]').forEach(function(link) {{
        var key = link.getAttribute('data-footer-page');
        var routes = {{home:'', about:'about/', services:'services/', work:'selected-work/', contact:'contact/'}};
        var labels = lang === 'zh' ? {{home:'首页',about:'关于我们',services:'服务',work:'合作案例',contact:'联系我们'}} : {{home:'Home',about:'About',services:'Services',work:'Selected Work',contact:'Contact'}};
        link.setAttribute('href', '#/' + (lang === 'zh' ? 'zh/' : '') + routes[key]);
        link.textContent = labels[key];
      }});

      var enBtn = document.getElementById('lang-en'), zhBtn = document.getElementById('lang-zh');
      enBtn.setAttribute('href', info.enRoute);
      zhBtn.setAttribute('href', info.zhRoute);
      enBtn.classList.toggle('is-active', lang === 'en');
      zhBtn.classList.toggle('is-active', lang === 'zh');

      var toggle = document.getElementById('menu-toggle');
      toggle.dataset.menuLabel = ch.menu;
      toggle.dataset.closeLabel = ch.close;
      toggle.textContent = ch.menu;

      document.getElementById('footer-tagline').textContent = lang === 'zh' ? '中国 · 澳大利亚' : 'China · Australia';
      document.getElementById('footer-top-label').textContent = ch.top;

      if (!keepViewport) window.scrollTo({{ top: 0, left: 0, behavior: 'instant' }});
      if (window.LumiereInit) window.LumiereInit(activeView || document);
      if (menuWasOpen && siteHeader && previousInfo && previousInfo.page === info.page && previousInfo.lang !== info.lang) {{
        siteHeader.classList.add('menu-open');
        toggle.setAttribute('aria-expanded', 'true');
        toggle.textContent = toggle.dataset.closeLabel || ch.close;
        document.body.style.overflow = 'hidden';
      }}
      currentRoute = r;
      if (window.lumiereKeepDirectory && info.page === 'home') {{
        window.lumiereKeepDirectory = false;
        var directory = activeView && activeView.querySelector('.home-directory');
        if (directory && directory.openMenu) {{
          directory.classList.add('is-swapping');
          directory.openMenu();
          setTimeout(function () {{ directory.classList.remove('is-swapping'); }}, 320);
        }}
      }}
      if (languageState && window.LumiereLanguageState) {{
        window.LumiereLanguageState.restore(activeView, languageState);
      }} else if (keepViewport) window.scrollTo({{ top: previousScrollY, left: 0, behavior: 'instant' }});

      if (parsed.anchor && activeView) {{
        var target = Array.prototype.find.call(activeView.querySelectorAll('[id], [data-service-id]'), function (el) {{ return el.id === parsed.anchor || el.dataset.serviceId === parsed.anchor; }});
        if (target) {{
          var btn = target.querySelector('.service-trigger');
          if (btn && !target.classList.contains('is-open')) btn.click();
          setTimeout(function(){{ target.scrollIntoView({{ behavior: 'instant', block: 'start' }}); }}, 80);
        }}
      }}
    }}
    window.LumiereNavigate = function (href) {{
      history.pushState(null, '', href);
      applySpaRoute();
    }};
    window.LumiereSwitchDirectoryLanguage = window.LumiereNavigate;
    document.addEventListener('click', function (event) {{
      var link = event.target.closest('.lang-switch a, .hero-lang-switch a, [data-directory-lang]');
      if (!link || event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      if (!link.classList.contains('is-active')) window.LumiereNavigate(link.getAttribute('href'));
    }});
    window.addEventListener('hashchange', applySpaRoute);
    applySpaRoute();
  }})();
  </script>
</body>
</html>
"""
    preview_out = ROOT / "Lumiere-Preview.html"
    spa_html = "\n".join(line.rstrip() for line in spa_html.split("\n"))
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
