# -*- coding: utf-8 -*-
"""
Lumière Australia — Bilingual Content & Metadata Schema
Strictly aligned word-for-word with《Lumière Australia 官网交接包》(Dec 2026)
and visual interaction specifications from 网页参考.html.
"""

PAGES = [
    ("home", "", "Home", "首页"),
    ("about", "about/", "About", "关于我们"),
    ("services", "services/", "Services", "服务"),
    ("work", "selected-work/", "Selected Work", "合作案例"),
    ("contact", "contact/", "Contact", "联系我们"),
]

# Editorial draft for the Chantmily case study. Confirm scope and outcomes
# with the project team before publishing as a factual client case study.
CHANTMILY_STORY = {
    "zh": {
        "deck": "围绕品牌定位、产品规划与渠道增长，明确下一阶段的商业方向。",
        "sections": [
            ("品牌与市场背景", [
                "Chantmily 的项目以成长型消费品牌的商业规划为出发点。随着品牌进入新的增长阶段，产品如何被理解、面向哪些顾客，以及优先在哪些渠道建立连接，成为需要共同梳理的方向。",
                "项目围绕品牌价值与市场需求之间的关系展开，希望形成一套能够同时支持产品规划、价格沟通与渠道选择的思路。"
            ]),
            ("策略与执行范围", [
                "品牌定位方面，我们围绕目标客群、使用场景与竞争环境梳理品牌的核心价值，明确哪些特点值得在产品和传播中持续表达。",
                "产品与销售方案方面，工作重点包括产品组合、价格带与购买理由。结合不同渠道的展示方式和运营投入，梳理各个触点在认知建立与销售转化中的角色。",
                "在增长规划中，我们将优先事项拆分为阶段目标，整理渠道选择、验证问题与复盘节点，为后续执行提供共同的工作框架。"
            ]),
            ("项目交付与成效", [
                "项目的预期交付包括品牌定位与产品方案框架、渠道优先级建议，以及分阶段增长路线图。路线图用于明确下一步的工作重点和需要验证的假设。",
                "具体交付范围、落地进展及销售或传播数据仍待项目团队确认。"
            ])
        ]
    },
    "en": {
        "deck": "From brand positioning to channel growth, shaping the next commercial direction for a consumer brand.",
        "sections": [
            ("Brand & Market Context", [
                "The Chantmily project takes the commercial planning needs of a growing consumer brand as its starting point. As the brand considers its next stage, the work centres on how the product is understood, whom it serves and where to build customer relationships first.",
                "The project explores the relationship between brand value and market demand, with the aim of bringing product planning, pricing communication and channel choices into a shared framework."
            ]),
            ("Strategy & Scope of Work", [
                "For brand positioning, the focus is on audiences, usage occasions and the competitive landscape. This helps identify which aspects of the brand’s value can be expressed consistently across product and communications.",
                "Product and sales planning considers assortment, price bands and reasons to buy. Channel presentation and operating investment help shape the role of each touchpoint in building awareness or supporting purchase.",
                "The growth plan organises priorities into phases, setting out channel choices, questions to validate and review points for the team’s subsequent work."
            ]),
            ("Deliverables & Outcomes", [
                "Expected deliverables include a positioning and product framework, channel-priority recommendations and a phased growth roadmap. The roadmap sets out the next priorities and assumptions to test.",
                "Final deliverables, implementation progress and any sales or communications results remain subject to confirmation by the project team."
            ])
        ]
    }
}

BRANDS = [
    {
        "slug": "chantmily",
        "name": "Chantmily",
        "font_class": "f-serif",
        "image": "atmosphere-01-flower.jpg",
        "en": {
            "scope": "Brand incubation & growth",
            "tags": ["Positioning", "Product & offer", "Channel roadmap"],
            "summary": "Positioning, product and channels in one growth plan.",
            "quad": [
                ("Context", "An emerging consumer brand shaping its commercial foundation and next stage of growth across Australia and Asia."),
                ("Challenge", "Clarifying who the product is for, how the offer should be priced and structured, and which channels deserve focus first."),
                ("Strategy", "Align positioning, product and offer design with channel economics before committing wider marketing spend."),
                ("Execution", "A single growth roadmap with clear milestones, channel priorities, owners and review points."),
            ],
        },
        "zh": {
            "scope": "品牌孵化与增长",
            "tags": ["品牌定位", "产品与销售方案", "渠道增长路线"],
            "summary": "以品牌定位为起点，统筹产品规划与渠道增长。",
            "quad": [
                ("项目背景", "在澳洲和亚洲做消费品牌，想把下一步想清楚的团队。"),
                ("核心挑战", "卖给谁，卖多少钱，哪个渠道先做。"),
                ("策略思路", "定位、产品、获客成本算明白了，推广的钱才花得值。"),
                ("执行推进", "给你一张清楚的路线图：先做什么、谁负责、怎么验证。"),
            ],
        },
    },
    {
        "slug": "busana-studios",
        "name": "Busana Studios",
        "font_class": "f-serif",
        "image": "atmosphere-02-silk.jpg",
        "en": {
            "scope": "Australia market entry",
            "tags": ["Category demand", "Price benchmark", "Pilot design"],
            "summary": "Research to a focused pilot, before you commit.",
            "quad": [
                ("Context", "A lifestyle label evaluating whether and how to enter the Australian market."),
                ("Challenge", "Testing local category demand, competitor positioning and channel fit without over-committing inventory upfront."),
                ("Strategy", "Assess demand, compare shelf price and positioning, and shortlist the channels worth testing first."),
                ("Execution", "A market entry recommendation paired with a practical first pilot designed to test key commercial assumptions."),
            ],
        },
        "zh": {
            "scope": "澳洲市场进入评估",
            "tags": ["品类需求梳理", "竞品定价对照", "首轮试点方案"],
            "summary": "以市场调研和小规模试点评估澳洲市场机会。",
            "quad": [
                ("项目背景", "品牌正在评估进入澳洲市场的可行性。"),
                ("核心挑战", "在投入库存与推广预算前，厘清本地需求、竞争格局及渠道适配度。"),
                ("策略思路", "比较品类需求、竞品定位与价格带，筛选优先验证的渠道。"),
                ("执行推进", "形成市场进入建议，并通过小规模试点收集反馈，支持后续决策。"),
            ],
        },
    },
    {
        "slug": "bowwloo",
        "name": "Bowwloo",
        "font_class": "f-serif",
        "image": "atmosphere-03-veil.jpg",
        "en": {
            "scope": "Creator campaigns & PR",
            "tags": ["Creator fit", "Content briefs", "Instagram & RedNote"],
            "summary": "The right creators, briefs that deliver.",
            "quad": [
                ("Context", "A growing lifestyle brand building credible creator collaborations across Instagram and Xiaohongshu."),
                ("Challenge", "Moving beyond vanity reach to find creators who genuinely fit the audience and can deliver usable content."),
                ("Strategy", "Settle the target audience and core message first, then match creators to the brief rather than follower count alone."),
                ("Execution", "Structured content briefs, creator shortlisting, collaboration scheduling and agreed deliverables and measures."),
            ],
        },
        "zh": {
            "scope": "达人合作与品牌传播",
            "tags": ["受众达人匹配", "内容 Brief", "Instagram & 小红书"],
            "summary": "围绕品牌受众匹配创作者，明确内容与交付标准。",
            "quad": [
                ("项目背景", "品牌希望通过 Instagram 和小红书建立与目标受众的连接。"),
                ("核心挑战", "结合受众契合度、内容风格与交付能力评估创作者。"),
                ("策略思路", "明确目标受众与核心信息，据此筛选创作者并约定内容标准。"),
                ("执行推进", "统筹创作者筛选、内容简报、合作排期与效果复盘。"),
            ],
        },
    },
    {
        "slug": "amo-lumie",
        "name": "Amo Lumie",
        "font_class": "f-serif",
        "image": "atmosphere-04-bokeh.jpg",
        "en": {
            "scope": "Integrated marketing",
            "tags": ["Customer journey", "Channel sync", "Local touchpoints"],
            "summary": "Online and on-site, around one goal.",
            "quad": [
                ("Context", "A consumer brand ready to reach customers across both online channels and local in-person touchpoints."),
                ("Challenge", "Keeping digital campaigns, content and local activations pulling in the same direction instead of running in silos."),
                ("Strategy", "Map the customer journey around a single shared goal before booking channels or production."),
                ("Execution", "Integrated touchpoint planning, channel sequencing, delivery coordination and post-campaign follow-up."),
            ],
        },
        "zh": {
            "scope": "整合营销与本地执行",
            "tags": ["顾客转化路径", "线上线下安排", "活动跟进衡量"],
            "summary": "将快闪、零售与社交媒体纳入统一的营销计划。",
            "quad": [
                ("项目背景", "品牌希望在线上渠道与本地线下场景中建立连贯的顾客体验。"),
                ("核心挑战", "协调社交媒体、数字推广与线下活动，使各触点围绕同一目标推进。"),
                ("策略思路", "梳理顾客发现、了解及购买品牌的路径，再确定渠道组合与资源安排。"),
                ("执行推进", "统筹活动排期、执行协调与后续跟进。"),
            ],
        },
    },
    {
        "slug": "chadstone",
        "name": "Chadstone",
        "font_class": "f-serif",
        "image": "atmosphere-05-figures.jpg",
        "en": {
            "scope": "Retail & local activation",
            "tags": ["Spatial flow", "Sales & audience goals", "Post-event retention"],
            "summary": "An activation that works beyond the day.",
            "quad": [
                ("Context", "A local retail activation situated within Melbourne's premier shopping destination."),
                ("Challenge", "Turning foot traffic into meaningful brand trial, sales conversations and post-visit retention."),
                ("Strategy", "Design the spatial experience around visitor flow, set explicit sales and audience goals, and build follow-up in early."),
                ("Execution", "On-site journey planning, target setting, local partner alignment and post-activation customer follow-up."),
            ],
        },
        "zh": {
            "scope": "零售活动与本地快闪",
            "tags": ["现场动线体验", "销售与顾客目标", "活动后留存跟进"],
            "summary": "围绕现场体验，规划零售活动与后续顾客跟进。",
            "quad": [
                ("项目背景", "项目聚焦墨尔本的线下零售与快闪活动。"),
                ("核心挑战", "将现场到访转化为产品体验、销售沟通与持续的顾客关系。"),
                ("策略思路", "结合客流动线设计现场体验，提前明确活动目标与跟进安排。"),
                ("执行推进", "协调现场体验、中英文团队协作与活动后的顾客跟进。"),
            ],
        },
    },
]

CONTENT = {
    "en": {
        "html_lang": "en",
        "og_locale": "en_AU",
        "skip": "Skip to main content",
        "nav_label": "Main navigation",
        "lang_switch_label": "Language switcher",
        "menu": "Menu",
        "close": "Close",
        "preview_badge": "Preview build · Search indexing paused",
        "titles": {
            "home": "Lumière Australia — Brand Incubation, Market Strategy & Integrated Marketing",
            "about": "About — Lumière Australia",
            "services": "Services — Lumière Australia",
            "work": "Selected Work — Lumière Australia",
            "contact": "Contact — Lumière Australia",
        },
        "descriptions": {
            "home": "Lumière Australia is a Melbourne-based consultancy for consumer and lifestyle brands across Australia and Asia, bringing together brand incubation, market strategy and integrated marketing.",
            "about": "Commercial thinking. Local execution. Based in Melbourne, we work across Australia and Asia in English and Chinese from planning through to delivery.",
            "services": "Choose the support that fits your next decision: Australia market entry feasibility, brand incubation & growth, integrated marketing & local activation, and creator campaigns.",
            "work": "What the work looks like across brand incubation, market entry, retail activation and creator campaigns for consumer and lifestyle brands.",
            "contact": "Tell Lumière Australia what you’re working on. Based in Melbourne, welcoming enquiries in English or Chinese.",
        },
        # HOME
        "hero_tag": "From brand development to market growth, we put strategy into action.",
        "hero_services": ("Brand development", "Market entry", "Integrated marketing"),
        "hero_sub": "Melbourne · Australia & Asia",
        "hero_scroll": "Scroll to explore",
        "hero_pause": "Pause",
        "hero_play": "Play",
        "home_intro_kicker": "About Us",
        "home_expertise_kicker": "Our Expertise",
        "home_about_link": "About us",
        "home_work_kicker": "Selected Work",
        "home_work_intro": "Explore selected collaborations and the commercial thinking behind them.",
        "home_expertise_intro": "Four areas of expertise to help consumer and lifestyle brands enter markets, build their brands and reach customers.",
        "home_vision_kicker": "Our Vision",
        "home_intro_h2": "From the first market decision to the next stage of growth",
        "home_lede": "Lumière Australia is a Melbourne-based consultancy for consumer and lifestyle brands. We partner with emerging and growing businesses across Australia and Asia, bringing together brand incubation, market strategy and integrated marketing.",
        "home_p2": "Whether you’re entering a new market, building a brand from scratch or finding better ways to reach customers, we help you decide what to do first and put that decision into practice.",
        "cta_services": "Explore our services",
        "cta_services_view": "View services",
        "cta_work": "View selected work",
        "cta_contact": "Discuss your project",
        # HOME — What we do (Mother Design underlined keyword interaction)
        "what_kicker": "What we do",
        "what_sentence": [
            ("text", "We help consumer and lifestyle brands navigate "),
            ("kw", 0, "market entry"),
            ("text", ", shape "),
            ("kw", 1, "brand incubation & growth"),
            ("text", ", coordinate "),
            ("kw", 2, "integrated marketing"),
            ("text", ", and run "),
            ("kw", 3, "creator campaigns"),
            ("text", "."),
        ],
        "keywords": [
            {
                "id": "market-entry",
                "title": "01 · Australia Market Entry Feasibility",
                "desc": "Demand, competitors, pricing, channels — and a first test.",
                "image": "atmosphere-05-figures.jpg",
            },
            {
                "id": "brand-incubation",
                "title": "02 · Brand Incubation & Growth",
                "desc": "Positioning, product and channels, with clear milestones.",
                "image": "atmosphere-01-flower.jpg",
            },
            {
                "id": "integrated-marketing",
                "title": "03 · Integrated Marketing & Local Activation",
                "desc": "Pop-ups, retail and digital, around one goal.",
                "image": "atmosphere-02-silk.jpg",
            },
            {
                "id": "creator-campaigns",
                "title": "04 · KOL/KOC, Influencer PR & Campaigns",
                "desc": "Creators matched to your audience, on Instagram and Xiaohongshu.",
                "image": "atmosphere-03-veil.jpg",
            },
        ],
        # HOME — Why we do it (Mother Design whitespace + brand names)
        "why_kicker": "Why we do it",
        "why_html": "Who is the product for? Where will they buy it? What will it cost to reach them? <em>We start with those questions</em> before recommending a campaign or a channel.",
        "why_brands_kicker": "Selected collaborations",
        # HOME — Impact & Services (COLLINS scroll-illuminated results + Page 3 exact 4 service titles)
        "impact_kicker": "Services · Impact",
        "impact_h2": "Decisions made clearer. Plans built to run.",
        "impact_items": [
            {
                "num": "01",
                "id": "market-entry",
                "service_title": "Australia Market Entry Feasibility",
                "outcome": "Know whether Australia is the right next market — and test it practically before committing stock or marketing spend.",
            },
            {
                "num": "02",
                "id": "brand-incubation",
                "service_title": "Brand Incubation & Growth",
                "outcome": "Connect positioning, product and offer design, sales channels and commercial priorities in one growth plan.",
            },
            {
                "num": "03",
                "id": "integrated-marketing",
                "service_title": "Integrated Marketing & Local Activation",
                "outcome": "Bring pop-ups, trade shows, retail activations and digital campaigns together around a single shared goal.",
            },
            {
                "num": "04",
                "id": "creator-campaigns",
                "service_title": "KOL/KOC, Influencer PR & Campaigns",
                "outcome": "Match the right creators to your audience with clear briefs, deliverables and measures agreed upfront.",
            },
        ],
        "home_closer_h2": "Tell us what you’re working on.",
        # ABOUT
        "about_quote": "We believe a small, focused consultancy with a clear point of view can support brands across strategy, development and local execution.",
        "about_intro": "Lumière Australia is a Melbourne-based consultancy for consumer and lifestyle brands. We work with emerging and growing businesses across Australia and Asia, bringing brand development, market strategy and integrated marketing into one growth plan. Working in English and Chinese, we connect brand teams with local partners from planning through to delivery.",
        "about_kicker": "About",
        "about_h1": "Commercial thinking. Local execution.",
        "about_cards": [
            ("01", "Our Role & Collaboration Scope", "Based in Melbourne, we work in English and Chinese with brand teams and local partners across Australia and Asia, aligning strategy and delivery.", "about-question-01.jpg"),
            ("02", "Commercial Decision-Making Approach", "We clarify the customer, buying context and cost to reach them, then use market and customer insight to set priorities before recommending activity.", "about-question-02.jpg"),
            ("03", "Project Collaboration Process", "We agree on scope, test key assumptions and set clear responsibilities. As the work progresses, we adapt to feedback and review each stage together.", "about-question-03.jpg"),
        ],
        "about_main": "We start with those questions before recommending a campaign or a channel.",
        "about_context": "Based in Melbourne, we work across Australia and Asia in English and Chinese, helping brand teams and local partners stay aligned from planning through to delivery.",
        "about_sub": "From commercial thinking to getting things done.",
        "about_qs_kicker": "First principles",
        "about_qs_h2": "Three commercial questions before any channel.",
        "about_qs": [
            ("01", "Who is the product for?", "about-question-01.jpg"),
            ("02", "Where will they buy it?", "about-question-02.jpg"),
            ("03", "What will it cost to reach them?", "about-question-03.jpg"),
        ],
        "how_kicker": "How we work",
        "how_h2": "How We Shape a Partnership",
        "how_lead": "Define the decision, test the assumptions, and build a plan with clear owners and review points.",
        "how_hint": "Hover or select each stage to read how a project moves.",
        "how_steps": [
            ("01", "Define the decision", "Clarify the commercial decision in front of you — market fit, target customer, pricing or channel economics — before committing activity.", "Focus · Commercial priority & scope"),
            ("02", "Test the assumptions", "Use market evidence, competitor benchmarks and customer feedback to validate key assumptions before scaling spend.", "Focus · Evidence & pilot validation"),
            ("03", "Build the plan", "Sequence priorities, deliverables, clear owners across brand and local partners, and agreed milestones.", "Focus · Roadmap & clear ownership"),
            ("04", "Review & adapt", "Track execution against explicit review points so the team knows what is working and what to adjust next.", "Focus · Measured outcomes & next step"),
        ],
        # SERVICES
        "svc_kicker": "Services",
        "svc_h1": "Our Services",
        "svc_intro": "Four areas of expertise, available individually or together to suit the scope of a project.",
        "services": [
            {
                "num": "01",
                "id": "market-entry",
                "title": "Australia Market Entry Feasibility",
                "body": "For teams considering Australia, we assess demand, competitors, pricing and channels, then shape a focused pilot to test the opportunity.",
                "tags": ["Demand & category", "Competitors & pricing", "Channel shortlist", "First pilot design"],
            },
            {
                "num": "02",
                "id": "brand-incubation",
                "title": "Brand Incubation & Growth",
                "body": "For emerging and growing brands, we connect positioning, product offers and sales channels in a practical launch or growth roadmap.",
                "tags": ["Positioning", "Product & offer design", "Sales channels", "Growth milestones"],
            },
            {
                "num": "03",
                "id": "integrated-marketing",
                "title": "Integrated Marketing & Local Activation",
                "body": "We bring pop-ups, trade shows, retail activations and digital campaigns together around a shared objective, from the customer experience to follow-up.",
                "tags": ["Pop-ups & trade shows", "Retail activations", "Digital campaigns", "Follow-up & review"],
            },
            {
                "num": "04",
                "id": "creator-campaigns",
                "title": "KOL/KOC, Influencer PR & Campaigns",
                "body": "We match creators to your audience and campaign goals on Instagram and Xiaohongshu, with clear briefs, delivery schedules and evaluation criteria.",
                "tags": ["Creator matching", "Content briefs", "Instagram & Xiaohongshu", "Deliverables & measures"],
            },
        ],
        "svc_cta": "Discuss the right scope",
        # SELECTED WORK
        "work_kicker": "Portfolio",
        "work_h1": "Selected Work",
        "work_intro": "Lumière Australia combines commercial insight, brand strategy and local execution to shape growth plans for consumer and lifestyle brands. By understanding each brand’s positioning, audience and market context, we bring together the right expertise to build a distinctive presence and meaningful customer connections across markets.",
        "work_grid_kicker": "Collaborations & Practice",
        "work_open_case": "View project",
        "work_back": "Back to Selected Work",
        "work_case_how_kicker": "Project Framework",
        "work_case_how_h2": "From commercial context to local delivery.",
        "work_case_note": "Client metrics, imagery and quotes are published only after item-by-item verification and written sign-off.",
        "work_next_case": "Next project",
        "briefs_kicker": "Types of Briefs",
        "briefs_h2": "Here are three types of briefs we help teams tackle, and what we focus on in each.",
        "briefs": [
            (
                "01",
                "Market entry",
                "From research to a focused pilot.",
                "Assess the category, compare price and positioning, and shortlist channels before committing more resources.",
            ),
            (
                "02",
                "Retail activation",
                "Make the event work beyond the day.",
                "Design the on-site experience, define sales and audience goals, and plan what happens after the pop-up or trade show.",
            ),
            (
                "03",
                "Creator campaigns",
                "Make the brief easy to execute.",
                "Select a clear audience and message, match creators to the brief, and agree on deliverables and measurement.",
            ),
        ],
        "work_cta": "Discuss a collaboration",
        # CONTACT
        "contact_kicker": "Project Enquiries",
        "contact_stage_eyebrow": "Melbourne · Australia & Asia",
        "contact_h1": "Tell us about your project.",
        "contact_btn": "Contact",
        "contact_body": "Send us a short note about your goals and requirements. We’ll suggest an approach and delivery plan suited to your project.",
        "contact_loc": "Melbourne, Australia. Enquiries in English or Chinese.",
        "form_fields": {
            "name": "Name",
            "email": "Work email",
            "company": "Brand or company",
            "website": "Website (optional)",
            "message": "What you’d like help with",
        },
        "form_placeholders": {
            "name": "Your name",
            "email": "name@company.com",
            "company": "Brand or company name",
            "website": "https://",
            "message": "Your brand, current stage, target market and what you want to do next…",
        },
        "form_submit": "Send an enquiry",
        "form_download": "Download enquiry brief (.txt)",
        "form_success": "Thanks for getting in touch. We’ve received your enquiry.",
        "form_preview_notice": "Preview mode: inbox routing is being verified ahead of launch, so submitting will not send an email yet. You can validate your details below and download a local enquiry brief (.txt).",
        "form_preview_ready": "Enquiry brief validated (not transmitted in preview). Use “Download enquiry brief (.txt)” below to save a copy.",
        "form_error": "Please enter your name, a valid work email, your brand or company, and what you’d like help with.",
        # FOOTER
        "footer_tagline": "A Melbourne-based consultancy for consumer and lifestyle brands across Australia and Asia.",
        "footer_nav_heading": "Navigation",
        "footer_svc_heading": "Capabilities",
        "footer_wwu": "Work with us",
        "footer_wwu_hover_fallback": "Start an enquiry →",
        "footer_loc": "Melbourne, Australia · English & 中文",
        "footer_top": "Back to top",
    },
    "zh": {
        "html_lang": "zh-Hans",
        "og_locale": "zh_CN",
        "skip": "跳至正文内容",
        "nav_label": "主导航",
        "lang_switch_label": "语言切换",
        "menu": "菜单",
        "close": "关闭",
        "preview_badge": "预览环境 · 搜索索引暂未开启",
        "titles": {
            "home": "Lumière Australia — 品牌孵化、市场策略与整合营销",
            "about": "关于我们 — Lumière Australia",
            "services": "服务 — Lumière Australia",
            "work": "合作案例 — Lumière Australia",
            "contact": "联系我们 — Lumière Australia",
        },
        "descriptions": {
            "home": "立足墨尔本，服务澳洲与亚洲的消费与生活方式品牌。",
            "about": "我们做市场判断、品牌定位和营销执行。我们在墨尔本，中英文都能工作。",
            "services": "四项服务：市场评估、品牌孵化、整合营销、达人合作。",
            "work": "项目怎么做",
            "contact": "聊聊你想推进的项目。澳大利亚墨尔本，欢迎中英文咨询。",
        },
        # HOME
        "hero_tag": "让品牌策略转化为市场增长。",
        "hero_services": ("品牌发展", "市场进入", "整合营销"),
        "hero_sub": "墨尔本 · 澳洲与亚洲市场",
        "hero_scroll": "向下滚动",
        "hero_pause": "暂停",
        "hero_play": "播放",
        "home_intro_kicker": "关于我们",
        "home_expertise_kicker": "我们的专业能力",
        "home_about_link": "更多关于我们",
        "home_work_kicker": "合作案例",
        "home_work_intro": "通过精选合作，了解品牌策略如何回应具体的市场需求。",
        "home_expertise_intro": "围绕消费与生活方式品牌的增长需求，我们提供四个领域的服务，支持品牌进入市场、建立定位并触达顾客。",
        "home_vision_kicker": "我们的愿景",
        "home_intro_h2": "识别市场机会，推动品牌增长",
        "home_lede": "Lumière Australia 是一家立足墨尔本的商业与品牌顾问公司，专注消费与生活方式领域。我们与澳洲及亚洲的新兴和成长型品牌合作，把品牌孵化、市场策略和整合营销放在同一套增长计划里。",
        "home_p2": "无论是进入新市场、从零搭建品牌，还是寻找更有效的获客方式，我们先帮你决定哪一步最值得做，再把它变成团队能执行的计划。",
        "cta_services": "探索服务",
        "cta_services_view": "查看服务",
        "cta_work": "查看合作案例",
        "cta_contact": "聊聊你的项目",
        # HOME — What we do
        "what_kicker": "核心业务",
        "what_sentence": [
            ("text", "我们帮消费与生活方式品牌做这几件事："),
            ("kw", 0, "澳洲市场进入评估"),
            ("text", "、"),
            ("kw", 1, "品牌孵化与增长"),
            ("text", "、"),
            ("kw", 2, "整合营销与本地执行"),
            ("text", "以及"),
            ("kw", 3, "达人合作与品牌传播"),
            ("text", "。"),
        ],
        "keywords": [
            {
                "id": "market-entry",
                "title": "01 · 澳洲市场进入评估",
                "desc": "需求、竞品、定价、渠道，我们给出判断和首轮验证。",
                "image": "atmosphere-05-figures.jpg",
            },
            {
                "id": "brand-incubation",
                "title": "02 · 品牌孵化与增长",
                "desc": "定位、产品、渠道，一张路线图。",
                "image": "atmosphere-01-flower.jpg",
            },
            {
                "id": "integrated-marketing",
                "title": "03 · 整合营销与本地执行",
                "desc": "快闪、零售、线上推广，同一套计划。",
                "image": "atmosphere-02-silk.jpg",
            },
            {
                "id": "creator-campaigns",
                "title": "04 · 达人合作与品牌传播",
                "desc": "按受众匹配达人，Instagram 与小红书。",
                "image": "atmosphere-03-veil.jpg",
            },
        ],
        # HOME — Why we do it
        "why_kicker": "商业起点",
        "why_html": "卖给谁，在哪买，获客花多少——这三件事想清楚了，投放才有方向。",
        "why_brands_kicker": "合作与实践品牌",
        # HOME — Impact & Services
        "impact_kicker": "服务 · 交付结果",
        "impact_h2": "四项服务，每项都有明确交付。",
        "impact_items": [
            {
                "num": "01",
                "id": "market-entry",
                "service_title": "澳洲市场进入评估",
                "outcome": "澳洲值不值得进，怎么低成本试，备货推广之前要看清。",
            },
            {
                "num": "02",
                "id": "brand-incubation",
                "service_title": "品牌孵化与增长",
                "outcome": "定位、产品、渠道放一张图里，先做什么很清楚。",
            },
            {
                "num": "03",
                "id": "integrated-marketing",
                "service_title": "整合营销与本地执行",
                "outcome": "快闪、展会、零售、线上推广，同一套计划。",
            },
            {
                "num": "04",
                "id": "creator-campaigns",
                "service_title": "达人合作与品牌传播",
                "outcome": "为受众找对人，不只看曝光，标准提前说清。",
            },
        ],
        "home_closer_h2": "聊聊你想推进的项目。",
        # ABOUT
        "about_quote": "我们希望以小而精的团队，秉持鲜明的审美判断，为品牌提供贯穿策略、发展与本地执行的管理支持。",
        "about_intro": "Lumière Australia 是一家立足墨尔本的商业与品牌顾问公司，专注消费与生活方式领域。我们与澳洲及亚洲的新兴和成长型品牌合作，将品牌发展、市场策略与整合营销纳入同一套增长计划。团队以中英文连接品牌团队与本地伙伴，在规划与执行阶段持续对齐目标和重点。",
        "about_kicker": "关于我们",
        "about_h1": "以商业判断引导本地执行。",
        "about_cards": [
            ("01", "团队定位与协作范围", "团队立足墨尔本，以中英文与澳洲及亚洲的品牌团队和本地伙伴协作。我们结合市场判断、品牌规划与本地执行，帮助各方对齐目标、同步信息。", "about-question-01.jpg"),
            ("02", "商业判断方法", "我们先弄清产品面向谁、顾客会在哪里购买，以及触达他们需要多少投入。再结合市场、竞品与顾客反馈，判断机会是否成立、优先解决什么，避免方向未明时就急着投放。", "about-question-02.jpg"),
            ("03", "项目合作流程", "合作初期，双方共同明确目标与范围。我们一起确认关键假设，制定分阶段计划与责任分工；推进过程中根据市场反馈调整，并在每个阶段复盘结果、确定下一步。", "about-question-03.jpg"),
        ],
        "about_main": "在推荐一次投放或一个渠道之前，我们先把这些问题想清楚。",
        "about_context": "团队立足墨尔本，以中英文在澳洲和亚洲协作，协助品牌团队与本地伙伴协调方案及执行重点。",
        "about_sub": "以商业判断引导本地执行。",
        "about_qs_kicker": "判断前提",
        "about_qs_h2": "投放之前，有三个问题要回答。",
        "about_qs": [
            ("01", "产品卖给谁？", "about-question-01.jpg"),
            ("02", "顾客会在哪买？", "about-question-02.jpg"),
            ("03", "获客需要投入多少？", "about-question-03.jpg"),
        ],
        "how_kicker": "我们如何开展项目",
        "how_h2": "我们如何推进合作",
        "how_lead": "明确要做的决定，用市场和顾客反馈验证假设，再排出优先级、责任人与复盘节点。",
        "how_hint": "点每一步看细节。",
        "how_steps": [
            ("01", "明确要做的决定", "进哪个市场，卖给谁，怎么定价，怎么选渠道。", "重点 · 把问题说清"),
            ("02", "验证关键假设", "预算和备货之前，用数据和真实反馈验一验。", "重点 · 小步验证"),
            ("03", "排出执行计划", "优先级、交付物、谁负责、时间点，都对齐。", "重点 · 对齐分工"),
            ("04", "跟进与复盘节点", "看实际结果，决定下一步放大什么、改什么。", "重点 · 复盘决定"),
        ],
        # SERVICES
        "svc_kicker": "服务",
        "svc_h1": "我们的服务",
        "svc_intro": "四项服务可独立开展，也可根据项目目标组合协作。",
        "services": [
            {
                "num": "01",
                "id": "market-entry",
                "title": "澳洲市场进入评估",
                "body": "面向正在评估澳洲市场的团队。我们梳理需求、竞品、定价与渠道，判断进入机会，并设计小范围试点来验证关键假设。",
                "tags": ["需求与品类梳理", "竞品与定价对照", "渠道选择", "首轮验证方案"],
            },
            {
                "num": "02",
                "id": "brand-incubation",
                "title": "品牌孵化与增长",
                "body": "为初创及成长型品牌梳理定位、产品与销售渠道，把上市计划或下一阶段增长目标落实为分阶段路线图。",
                "tags": ["品牌定位", "产品与销售方案", "渠道与上市节奏", "增长路线图"],
            },
            {
                "num": "03",
                "id": "integrated-marketing",
                "title": "整合营销与本地执行",
                "body": "围绕共同目标统筹快闪、展会、零售活动与线上推广，提前规划现场体验、线索跟进与活动复盘。",
                "tags": ["快闪与展会", "零售活动", "线上推广安排", "活动跟进与衡量"],
            },
            {
                "num": "04",
                "id": "creator-campaigns",
                "title": "达人合作与品牌传播",
                "body": "根据目标受众与传播目标筛选 Instagram、小红书达人，提前明确内容要求、交付排期与效果评估方式。",
                "tags": ["达人筛选匹配", "内容 brief", "Instagram & 小红书", "交付与评估标准"],
            },
        ],
        "svc_cta": "咨询合作范围",
        # SELECTED WORK
        "work_kicker": "品牌合作",
        "work_h1": "合作案例",
        "work_intro": "Lumière Australia 结合商业洞察、品牌策略与本地执行能力，为消费与生活方式品牌制定贴合自身需求的增长方案。我们深入理解品牌定位、目标客群与市场环境，整合合适的专业资源，让品牌在不同市场建立清晰的价值表达与持续的商业连接。",
        "work_grid_kicker": "合作品牌",
        "work_open_case": "查看项目详情",
        "work_back": "返回合作案例",
        "work_case_how_kicker": "推进结构",
        "work_case_how_h2": "项目规划与执行",
        "work_case_note": "案例数据与图片经授权后发布。",
        "work_next_case": "下一个项目",
        "briefs_kicker": "三类项目方向",
        "briefs_h2": "三类项目，看我们怎么把需求拆成具体工作。",
        "briefs": [
            (
                "01",
                "市场进入",
                "调研之后，小范围试点。",
                "看机会、比价位，挑值得先试的渠道。",
            ),
            (
                "02",
                "零售活动",
                "活动之后，还有跟进。",
                "设计现场，定好目标，跟进提前安排。",
            ),
            (
                "03",
                "达人合作",
                "达人内容，按 brief 交付",
                "受众定下来，选人，标准提前说清。",
            ),
        ],
        "work_cta": "合作咨询",
        # CONTACT
        "contact_kicker": "项目咨询",
        "contact_stage_eyebrow": "墨尔本 · 澳洲与亚洲市场",
        "contact_h1": "介绍一下你的项目。",
        "contact_btn": "联系我们",
        "contact_body": "给我们留一段简短的项目介绍，告诉我们你的目标与需求。我们会据此建议合适的合作方式与执行计划。",
        "contact_loc": "澳大利亚墨尔本，欢迎中英文咨询。",
        "form_fields": {
            "name": "姓名",
            "email": "工作邮箱",
            "company": "品牌或公司",
            "website": "官网（选填）",
            "message": "希望我们协助的事项",
        },
        "form_placeholders": {
            "name": "你的姓名",
            "email": "name@company.com",
            "company": "品牌或公司名称",
            "website": "https://",
            "message": "简单说说你的品牌和想推进的事……",
        },
        "form_submit": "提交项目咨询",
        "form_download": "下载项目咨询简报 (.txt)",
        "form_success": "谢谢你的联系，我们已收到你的项目咨询。",
        "form_preview_notice": "预览提示：正式收件邮箱正在上线前核验中，当前提交不会直接发送邮件。你可在此核对填写内容，并一键下载本地咨询简报 (.txt)。",
        "form_preview_ready": "咨询信息已核对通过（预览环境未发送至服务器）。可点击下方“下载项目咨询简报 (.txt)”保存留档。",
        "form_error": "请完整填写姓名、有效的工作邮箱、品牌或公司，以及希望我们协助的事项。",
        # FOOTER
        "footer_tagline": "立足墨尔本的商业与品牌顾问，专注消费与生活方式品牌。",
        "footer_nav_heading": "页面导航",
        "footer_svc_heading": "核心服务",
        "footer_wwu": "洽谈合作",
        "footer_wwu_hover_fallback": "聊聊项目 →",
        "footer_loc": "澳大利亚墨尔本 · English & 中文",
        "footer_top": "回到顶部",
    },
}

# Service detail scope. Deliverables are agreed with each client at scoping.
SERVICE_DETAILS = {
    "en": {
        "market-entry": {
            "scope": [
                ("Category & demand", "Review category demand, customer segments and the signals that support an initial market opportunity."),
                ("Competitors & pricing", "Compare relevant brands, price points, positioning and routes to market."),
                ("Channel options", "Shortlist retail, distribution and online channels against the brand's resources and objectives."),
                ("First pilot", "Define a focused test, the assumptions to validate and the feedback needed for the next decision."),
            ],
            "output": "A market assessment, channel shortlist and proposed first-pilot plan.",
        },
        "brand-incubation": {
            "scope": [
                ("Positioning", "Clarify the audience, brand proposition and competitive context."),
                ("Product & offer", "Review the product offer, pricing considerations and the reasons customers might choose it."),
                ("Channel roadmap", "Prioritise routes to customers and outline the sequence for launch or growth."),
                ("Milestones", "Set practical priorities, responsibilities and review points for the roadmap."),
            ],
            "output": "A positioning and offer framework with a phased growth roadmap.",
        },
        "integrated-marketing": {
            "scope": [
                ("Campaign direction", "Define the commercial objective, audience and message across relevant touchpoints."),
                ("Pop-ups & retail", "Plan the customer experience for pop-ups, trade shows or retail activations."),
                ("Digital coordination", "Align digital promotion with the on-site experience and campaign schedule."),
                ("Follow-up & review", "Agree on measures and plan how enquiries and campaign feedback will be followed up."),
            ],
            "output": "An integrated campaign plan covering channels, delivery timing and review measures.",
        },
        "creator-campaigns": {
            "scope": [
                ("Audience & message", "Define who the campaign needs to reach and what creators should communicate."),
                ("Creator selection", "Assess audience fit, content style and relevant platform experience."),
                ("Brief & delivery", "Agree on content requirements, timelines and review points with selected creators."),
                ("Measurement", "Set deliverables and evaluation criteria before launch, then review available campaign data."),
            ],
            "output": "A creator shortlist, content brief, delivery schedule and evaluation framework.",
        },
    },
    "zh": {
        "market-entry": {
            "scope": [
                ("品类与需求", "梳理品类需求、目标客群及支持市场机会判断的初步信号。"),
                ("竞品与定价", "比较相关品牌的定位、价格带和销售渠道。"),
                ("渠道选择", "结合品牌资源与目标，筛选零售、分销及线上渠道。"),
                ("首轮试点", "明确试点范围、需要验证的假设及下一步决策所需的反馈。"),
            ],
            "output": "市场评估、渠道候选清单及首轮试点建议。",
        },
        "brand-incubation": {
            "scope": [
                ("品牌定位", "明确目标客群、品牌主张与竞争环境。"),
                ("产品与销售方案", "梳理产品组合、定价考虑及顾客选择品牌的理由。"),
                ("渠道路线", "确定优先渠道，规划上市或增长的推进顺序。"),
                ("阶段目标", "为路线图明确优先事项、责任分工与复盘节点。"),
            ],
            "output": "品牌定位与产品方案框架，以及分阶段增长路线图。",
        },
        "integrated-marketing": {
            "scope": [
                ("营销方向", "明确商业目标、目标受众及各触点传递的核心信息。"),
                ("快闪与零售", "规划快闪、展会或零售活动中的顾客体验。"),
                ("线上协同", "让线上推广与现场体验、活动排期相互配合。"),
                ("跟进与复盘", "约定衡量方式，安排咨询线索和活动反馈的后续跟进。"),
            ],
            "output": "涵盖渠道、执行时间与复盘指标的整合营销计划。",
        },
        "creator-campaigns": {
            "scope": [
                ("受众与信息", "明确需要触达的人群，以及内容应传递的核心信息。"),
                ("达人筛选", "评估受众匹配度、内容风格及相关平台经验。"),
                ("内容与交付", "与选定达人确认内容要求、排期与审核节点。"),
                ("效果评估", "上线前约定交付标准与评估方式，结束后复盘可用数据。"),
            ],
            "output": "达人候选清单、内容 Brief、交付排期与评估框架。",
        },
    },
}
