"""Minimal, content-led marketing pages; all information is rendered as HTML."""
from html import escape
from cms_content import asset_info, attribute, copy_text, copy_value, load_services

from seo import PORTRAIT_SIZES, PORTRAIT_SRC, PORTRAIT_SRCSET


def install(site):
    from portfolio import install as install_portfolio
    install_portfolio(site)
    e = lambda value: escape(str(value), quote=True)
    eyebrow, button, link = (site[k] for k in ['eyebrow', 'button', 'link'])
    breadcrumb, original_form = (site[k] for k in ['breadcrumb', 'form'])
    services = load_services()

    def portrait(path):
        _, width, height, _ = asset_info(PORTRAIT_SRC)
        responsive = f' srcset="{PORTRAIT_SRCSET}" sizes="{PORTRAIT_SIZES[path]}"' if PORTRAIT_SRCSET else ''
        return (
            '<figure class="profile"><div class="profile-image">'
            f'<img src="{PORTRAIT_SRC}"{responsive} width="{width}" height="{height}" '
            f'alt="{attribute("profile", "alt")}" fetchpriority="high" decoding="async"></div>'
            f'<figcaption><strong>{copy_text("profile", "name")}</strong>'
            f'<span>{copy_text("profile", "caption")}</span></figcaption></figure>'
        )

    def image(key, eager=False):
        s = services[key]
        path, width, height, _ = asset_info(s["image"])
        return f'<img src="{path}" width="{width}" height="{height}" alt="{e(s["alt"])}" '+('fetchpriority="high"' if eager else 'loading="lazy"')+' decoding="async">'

    def service_cards(level=3, prioritize_first=False):
        cards = []
        for i, (key, service) in enumerate(services.items()):
            title_id = f'service-card-{key}'
            chips = ''.join(f'<li>{e(chip)}</li>' for chip in service['chips'])
            cards.append(
                f'<article class="service-card"><a class="service-card-link" href="{service["route"]}" '
                f'aria-labelledby="{title_id}"><div class="service-art">{image(key, eager=prioritize_first and i == 0)}</div>'
                f'<div class="service-card-copy"><h{level} id="{title_id}">{e(service["name"])}</h{level}>'
                f'<p>{e(service["description"])}</p><ul class="service-points">{chips}</ul>'
                '<span class="card-arrow" aria-hidden="true">↗</span></div></a></article>'
            )
        return f'<div class="services-grid">{"".join(cards)}</div>'

    def section(label,title,body,style=''):
        return f'<section class="section {style}"><div class="wrap"><div class="section-heading"><div>{eyebrow(label) if label else ""}<h2>{title}</h2></div></div>{body}</div></section>'

    def faq(questions, title=None):
        title = title or copy_value('service-layout', 'faq_heading')
        return '<section class="section wrap"><div class="faq-layout"><div>'+eyebrow(copy_value('service-layout', 'faq_eyebrow'))+'<h2>'+e(title)+'</h2></div><div class="faq">'+''.join('<details><summary>'+e(q)+'</summary><p>'+e(a)+'</p>'+''.join(link(*more) for more in extra)+'</details>' for q,a,*extra in questions)+'</div></div></section>'

    def journey(steps=None):
        items = steps or copy_value('process', 'items')
        cards = ''.join(
            f'<article><span class="num">0{i+1}</span><h3>{e(row["heading"])}</h3>'
            f'<p>{e(row["description"])}</p></article>'
            for i, row in enumerate(items)
        )
        return section('', copy_text('process', 'clear_steps') + ' ' + copy_text('process', 'a_little_curiosity'),
                       f'<div class="process-grid">{cards}</div>', 'soft')

    def project_card(level=3):
        route='/'+site['ARTICLE']+'/'
        image, width, height, _ = asset_info(copy_value('campaign-card', 'image'))
        return f'<article class="project-feature" data-project><a class="project-art" href="{route}" aria-label="Read the Meta lead-generation practice project"><img src="{image}" width="{width}" height="{height}" loading="lazy" alt="{attribute('campaign-card', 'urbanfit_practice_campaign_structure_in')}"></a><div class="project-info"><span class="label">{copy_text('campaign-card', 'practice_project_meta_ads')}</span><h{level}><a href="{route}">{copy_text('campaign-card', 'meta_lead_generation_campaign_guide')}</a></h{level}><p>{copy_text('campaign-card', 'explore_the_research_landing_page')}</p><div class="project-tags"><span>{copy_text('campaign-card', 'research')}</span><span>{copy_text('campaign-card', 'landing_page')}</span><span>{copy_text('campaign-card', 'tracking')}</span></div>'+link(copy_value('campaign-card', 'read_the_project'),route)+('<p class="project-note">' + copy_text('campaign-card', 'a_hypothetical_fitness_studio_a') + '</p></div></article>')

    def hero_proof():
        # Real client numbers in the first screen, so visitors see evidence before they scroll.
        proof = copy_value('home', 'hero_proof')
        stats = ''.join(f'<li><strong>{e(row["value"])}</strong><span>{e(row["label"])}</span></li>'
                        for row in proof['items'])
        return (f'<div class="hero-proof"><p class="label">{e(proof["label"])}</p><ul>{stats}</ul>'
                f'{link(proof["link_label"], site["HOSPITAL_PROJECT"]["route"])}</div>')

    def stars(rating):
        # The client chooses the rating; without one, the review shows no stars.
        if rating in (None, ''):
            return ''
        rating = int(rating)
        if not 1 <= rating <= 5:
            raise ValueError(f'A review rating must be from 1 to 5: {rating}')
        star = ('<svg viewBox="0 0 24 24"{}><path d="M12 1.8l3.1 6.5 7.1.9-5.2 4.9 1.3 7.1L12 17.7l-6.3 3.5 '
                '1.3-7.1L1.8 9.2l7.1-.9z"/></svg>')
        icons = star.format('') * rating + star.format(' class="is-empty"') * (5 - rating)
        return f'<div class="review-stars" role="img" aria-label="Rated {rating} out of 5">{icons}</div>'

    def reviews():
        # Client reviews are added in Pages CMS; the section stays off the page until there is one.
        content = copy_value('home', 'reviews')
        items = content.get('items') or []
        if not items:
            return ''
        cards = []
        for row in items:
            photo = ''
            if row.get('photo'):
                path, width, height, _ = asset_info(row['photo'])
                photo = (f'<img class="review-photo" src="{path}" width="{width}" height="{height}" '
                         f'alt="{e(row["name"])}" loading="lazy" decoding="async">')
            cards.append(
                f'<figure class="review">{photo}<blockquote>{stars(row.get("rating"))}<p>“{e(row["quote"].strip())}”</p></blockquote>'
                f'<figcaption><strong>{e(row["name"])}</strong><span>{e(row["role"])}</span></figcaption></figure>'
            )
        layout = 'reviews' if len(cards) > 1 else 'reviews reviews-single'
        return ('<section class="section wrap home-reviews" id="reviews"><div class="section-heading">'
                f'<h2>{e(content["heading"])}</h2></div><div class="{layout}">{"".join(cards)}</div></section>')

    def closing_cta():
        cta = copy_value('home', 'closing_cta')
        return ('<section class="section-sm wrap"><div class="case-cta home-cta"><div>'
                f'<h2>{e(cta["heading"])}</h2><p>{e(cta["description"])}</p></div>'
                f'<div class="case-cta-actions">{button(cta["button"], "/contact/", "btn-primary")}</div></div></section>')

    def home():
        hero = (
            '<section class="wrap hero"><div class="hero-content">'
            f'{eyebrow(copy_value("home", "talha_alam_india"))}'
            f'<h1>{copy_text("home", "freelance_digital_marketer")} '
            f'<span class="accent">{copy_text("home", "for_small_businesses")}</span></h1>'
            f'<p class="hero-copy">{copy_text("home", "i_m_talha_alam_i")}</p>'
            '<div class="button-row">'
            f'{button(copy_value("home", "let_s_talk"), "/contact/", "btn-primary")}'
            f'{link(copy_value("home", "explore_my_services"), "#services")}</div>'
            f'{hero_proof()}</div>'
            f'{portrait("/")}</section>'
        )
        work = (
            '<section class="section wrap home-work" id="selected-work"><div class="section-heading">'
            f'<h2>{copy_text("home", "selected_work")}</h2>'
            f'{link(copy_value("hospital-copy", "all_projects"), "/projects/")}</div>'
            f'{site["hospital_card"]()}'
            '<div class="work-more">'
            f'<span class="label">{copy_text("campaign-card", "practice_project_meta_ads")}</span>'
            f'{link(copy_value("campaign-card", "meta_lead_generation_campaign_guide"), "/" + site["ARTICLE"] + "/")}'
            '</div></section>'
        )
        cards = (
            '<section class="section soft" id="services"><div class="wrap"><div class="section-heading">'
            f'<h2>{copy_text("home", "digital_marketing")} {copy_text("home", "website_services")}</h2>'
            f'<p>{copy_text("home", "reach_the_right_people_explain")}</p></div>'
            f'{service_cards()}</div></section>'
        )
        about = (
            '<section class="section wrap"><div class="about-intro"><div>'
            f'<h2>{copy_text("home", "a_curious_mind")} '
            f'<span class="accent">{copy_text("home", "a_practical_approach")}</span></h2></div>'
            f'<div><p class="large-copy">{copy_text("home", "you_work_directly_with_me")}</p>'
            f'<p>{copy_text("home", "i_m_a_bba_student")}</p>'
            f'{link(copy_value("home", "get_to_know_me"), "/about/")}</div></div></section>'
        )
        questions = [(row['question'], row['answer']) for row in copy_value('home', 'questions')]
        return (hero + work + reviews() + cards + about + journey() + faq(questions, copy_value('home', 'faq_heading'))
                + closing_cta())

    def services_page():
        hero='<section class="page-hero"><div class="wrap">'+breadcrumb('Services')+('<h1>' + copy_text('services-overview', 'digital_marketing') + '<br> <span class="accent">' + copy_text('services-overview', 'website_design_services') + '</span></h1><p>' + copy_text('services-overview', 'compare_google_ads_meta_ads') + '</p></div></section>')
        guide='<div class="scope-grid">'+''.join('<article><h3>'+e(s['name'])+'</h3><p>'+e(s['fit'])+'</p></article>' for s in services.values())+'</div>'
        clinics = (
            f'<section class="section-sm wrap"><h2>{copy_text("services-overview", "clinics_heading")}</h2>'
            f'<p class="section-intro">{copy_text("services-overview", "clinics_text")}</p>'
            f'{link(copy_value("services-overview", "clinics_link"), "/digital-marketing-for-clinics-hospitals/")}</section>'
        )
        return hero+'<section class="section wrap">'+service_cards(2, prioritize_first=True)+'</section>'+section(copy_value('services-overview', 'start_with_the_business_need'),copy_text('services-overview', 'which_service_fits_your_next'),guide,'soft')+clinics+journey()

    def service_page(key):
        s=services[key]
        consultation = s.get('consultation')
        cta_label = consultation['label'] if consultation else copy_value('navigation', 'cta')
        hero = (
            f'<section class="page-hero"><div class="wrap">{breadcrumb(s["name"])}'
            '<div class="service-hero"><div>'
            f'<h1>{e(s["headline"])} <span class="accent">{e(s["accent"])}</span></h1>'
            f'<p>{e(s["intro"])}</p><div class="button-row">'
            f'{button(cta_label, "/contact/", "btn-primary")}</div></div>'
            f'<figure class="service-visual">{image(key, True)}</figure></div></div></section>'
        )
        intro_heading = copy_text('service-layout', 'seo_intro_heading' if key == 'seo' else 'intro_heading')
        practitioner = link(s['practitioner_link'], '/about/') if s.get('practitioner_link') else ''
        intro = (
            '<section class="section wrap"><div class="narrative"><div>'
            f'{eyebrow(copy_value("service-layout", "the_starting_point"))}<h2>{intro_heading}</h2></div>'
            f'<div class="prose"><p>{e(s["overview"])}</p>'
            f'<h3>{copy_text("service-layout", "who_is_this_for")}</h3><p>{e(s["fit"])}</p>'
            f'{practitioner}</div></div></section>'
        )
        scope=section(copy_value('service-layout', 'what_the_work_covers'),copy_text('service-layout', 'what_s_included'),'<div class="scope-grid">'+''.join('<article><h3>'+e(a)+'</h3><p>'+e(b)+'</p></article>' for a,b in ((row["heading"], row["description"]) for row in s["includes"]))+'</div>','soft')
        receive='<section class="section wrap"><div class="scope-layout"><div>'+eyebrow(copy_value('service-layout', 'clear_expectations'))+('<h2>' + copy_text('service-layout', 'what_you_receive') + '</h2><ul class="check-list">')+''.join('<li>'+e(t)+'</li>' for t in s['receive'])+('</ul></div><div><h3>' + copy_text('service-layout', 'before_we_begin') + '</h3><p>')+e(s['prepare'])+'</p><p class="scope-note">'+e(s['note'])+'</p></div></div></section>'
        related=('<section class="section-sm wrap related-services"><h2>' + copy_text('service-layout', 'explore_another_service') + '</h2><div>')+''.join(link(t['name'],t['route']) for t in services.values() if t['route']!=s['route'])+'</div></section>'
        proof = ''
        if key == 'website':
            proof = site['hospital_feature']()
        elif key == 'search':
            example = [(row['heading'], row['description']) for row in copy_value('service-layout', 'example')]
            proof = section(copy_value('service-layout', 'worked_example'), copy_text('service-layout', 'what_a_search_campaign_plan'),
                            ('<p class="section-intro">' + copy_text('service-layout', 'an_illustrative_setup_for_a') + '</p><div class="scope-grid">')+
                            ''.join(f'<article><h3>{e(title)}</h3><p>{e(body)}</p></article>' for title, body in example)+'</div>')
        elif key == 'social':
            proof = section(copy_value('service-layout', 'practice_campaign'), copy_text('service-layout', 'see_how_a_meta_lead'), project_card())
        elif key == 'seo':
            proof = section(copy_value('service-layout', 'from_the_portfolio'), copy_text('service-layout', 'how_a_hospital_organised_its'),
                            ('<p class="section-intro">' + copy_text('service-layout', 'the_glisan_akbari_project_shows') + '</p>')
                            +link(copy_value('service-layout', 'see_the_hospital_website_and'),site['HOSPITAL_PROJECT']['route']))
        questions = [(row['question'], row['answer'], *([(row['link_label'], row['link'])] if row.get('link') else []))
                     for row in s['faqs']]
        answers = faq(questions, s.get('faq_title'))
        if consultation:
            final_cta = (
                '<section class="section wrap"><div class="case-cta"><div>'
                f'<h2>{e(consultation["heading"])}</h2><p>{e(consultation["description"])}</p>'
                f'</div><div class="case-cta-actions">{button(cta_label, "/contact/", "btn-primary")}'
                '</div></div></section>'
            )
            return hero + intro + scope + receive + journey(s.get('process')) + proof + answers + related + final_cta
        return hero + intro + scope + proof + receive + journey() + answers + related

    def clinics_page():
        t = lambda field: copy_text('clinics', field)
        c = lambda field: copy_value('clinics', field)
        route = '/digital-marketing-for-clinics-hospitals/'
        case = site['HOSPITAL_PROJECT']['route']

        def article(row):
            more = link(row['link_label'], row['link']) if row.get('link') else ''
            return f'<article><h3>{e(row["heading"])}</h3><p>{e(row["description"])}</p>{more}</article>'

        def checks(field):
            return '<ul class="check-list">' + ''.join(f'<li>{e(item)}</li>' for item in c(field)) + '</ul>'

        hero = (
            f'<section class="page-hero"><div class="wrap">{site["seo_breadcrumb"](route, site["SEO"])}'
            f'<div class="service-hero clinics-hero"><div><h1>{t("heading")} <span class="accent">{t("heading_accent")}</span></h1>'
            f'<p>{t("intro")}</p><div class="button-row">{button(c("cta"), "/contact/", "btn-primary")}'
            f'{link(c("proof_link"), "#results")}</div></div>'
            f'<figure class="clinics-shot">{site["hospital_screenshot"]("desktop", True)}'
            f'<figcaption>{t("hero_caption")}</figcaption></figure></div></div></section>'
        )
        problem = (
            f'<section class="section wrap"><div class="narrative"><div>{eyebrow(c("problem_label"))}<h2>{t("problem_heading")}</h2></div>'
            f'<div class="prose">{"".join(f"<p>{e(text)}</p>" for text in c("problem"))}</div></div></section>'
        )
        work = section(c('work_label'), t('work_heading'),
                       f'<div class="scope-grid">{"".join(map(article, c("work")))}</div>', 'soft')
        fit = section(c('fit_label'), t('fit_heading'),
                      f'<div class="scope-grid clinics-pair">{"".join(map(article, c("fit")))}</div>')
        # The case study keeps the full set; WhatsApp enquiries came partly from a free-camp ad.
        facts = ''.join(
            f'<article><p class="case-result-value">{e(row["value"])}</p><h3>{e(row["label"])}</h3>'
            f'<p class="case-result-source">{e(row["source"])}</p></article>'
            for row in site['HOSPITAL_PROJECT']['results'][:3]
        )
        proof = (
            f'<section class="section soft" id="results"><div class="wrap"><div class="section-heading"><div>{eyebrow(c("proof_label"))}'
            f'<h2>{t("proof_heading")}</h2></div></div><p class="section-intro">{t("proof_intro")}</p>'
            f'<div class="case-result-grid clinics-results">{facts}</div><div class="button-row">{link(c("case_link"), case)}</div></div></section>'
        )
        source = (f'<a class="text-link" href="{e(c("rules_source"))}" target="_blank" rel="noopener noreferrer" '
                  f'aria-label="{e(c("rules_source_label"))} (opens in a new tab)">{t("rules_source_label")} <span aria-hidden="true">↗</span></a>')
        rules = section(c('rules_label'), t('rules_heading'),
                        f'<p class="section-intro">{t("rules_intro")}</p><div class="scope-grid clinics-pair">'
                        f'<article><h3>{t("can_heading")}</h3>{checks("can")}</article>'
                        f'<article class="clinics-wont"><h3>{t("wont_heading")}</h3>{checks("wont")}</article></div>'
                        f'<p class="scope-note">{t("rules_note")}</p><div class="button-row">{link(c("rules_article_label"), c("rules_article_link"))}{source}</div>')
        cost = (
            f'<section class="section wrap"><div class="scope-layout"><div>{eyebrow(c("cost_label"))}<h2>{t("cost_heading")}</h2>'
            f'<p>{t("cost_intro")}</p></div><div>{checks("cost_points")}'
            f'<div class="button-row">{link(c("cost_link_label"), c("cost_link"))}</div></div></div></section>'
        )
        closing = (
            f'<section class="section wrap"><div class="case-cta"><div><h2>{t("closing_heading")}</h2><p>{t("closing")}</p></div>'
            f'<div class="case-cta-actions">{button(c("cta"), "/contact/", "btn-primary")}</div></div></section>'
        )
        questions = [(row['question'], row['answer']) for row in c('faqs')]
        return hero + problem + work + fit + proof + rules + journey(c('process_steps')) + cost + faq(questions, c('faq_title')) + closing

    def clinic_website_page():
        t = lambda field: copy_text('clinic-website', field)
        c = lambda field: copy_value('clinic-website', field)
        route = '/clinic-website/'

        def checks(field):
            return '<ul class="check-list">' + ''.join(f'<li>{e(item)}</li>' for item in c(field)) + '</ul>'

        rates = ''.join(
            f'<tr><th scope="row">{e(row["english"])}<span lang="hi">{e(row["hindi"])}</span>'
            f'<span lang="mr">{e(row["local"])}</span></th><td>{e(row["price"])}</td></tr>'
            for row in c('example_rates')
        )
        example = (
            f'<section class="section wrap"><div class="case-detail"><div>{eyebrow(c("example_section_label"))}'
            f'<h2>{t("example_section_heading")}</h2><p>{t("example_section_text")}</p></div>'
            f'<figure class="sample-page"><div class="sample-frame"><p class="sample-bar">{t("example_bar")}</p>'
            f'<div class="rates-sheet"><p class="label">{t("example_label")}</p>'
            f'<table><caption>{t("example_heading")}</caption><tbody>{rates}</tbody></table>'
            f'<p class="rates-updated">{t("example_updated")}</p></div></div>'
            f'<figcaption>{t("example_caption")}</figcaption></figure></div></section>'
        )
        # The seller's face, name and price come first, so the page never reads as a clinic's own website.
        _, width, height, _ = asset_info(PORTRAIT_SRC)
        responsive = f' srcset="{PORTRAIT_SRCSET}" sizes="(max-width: 420px) 104px, 132px"' if PORTRAIT_SRCSET else ''
        package = (
            '<aside class="offer-card"><div class="offer-seller">'
            f'<img src="{PORTRAIT_SRC}"{responsive} width="{width}" height="{height}" alt="{attribute("profile", "alt")}" decoding="async">'
            f'<p><strong>{copy_text("profile", "name")}</strong><span>{t("seller_role")}</span></p></div>'
            f'<h2>{t("package_label")}</h2><p class="offer-price">{t("price")} <span>{t("price_unit")}</span></p><p class="offer-note">{t("price_note")}</p>'
            f'{checks("package_points")}{button(c("cta"), "/contact/", "btn-primary")}</aside>'
        )
        hero = (
            f'<section class="page-hero"><div class="wrap">{site["seo_breadcrumb"](route, site["SEO"])}'
            f'<div class="service-hero offer-hero"><div><h1>{t("heading")} <span class="accent">{t("heading_accent")}</span></h1>'
            f'<p>{t("intro")}</p><div class="button-row">{link(c("details_link"), "#included")}{link(c("hero_proof_link"), "#past-work")}</div></div>'
            f'{package}</div></div></section>'
        )
        call = (
            f'<section class="section wrap" id="free-check"><div class="scope-layout"><div>{eyebrow(c("call_label"))}<h2>{t("call_heading")}</h2>'
            f'<p>{t("call_text")}</p></div><div>{checks("call_points")}<p class="scope-note">{t("call_note")}</p>'
            f'<div class="button-row">{button(c("cta"), "/contact/", "btn-primary")}</div></div></div></section>'
        )
        included = ''.join(f'<article><h3>{e(row["heading"])}</h3><p>{e(row["description"])}</p></article>'
                           for row in c('included'))
        scope = (
            f'<section class="section soft" id="included"><div class="wrap"><div class="section-heading"><h2>{t("included_heading")}</h2></div>'
            f'<div class="scope-grid">{included}</div></div></section>'
        )
        price = (
            f'<section class="section soft" id="price"><div class="wrap scope-layout"><div>{eyebrow(c("price_label"))}'
            f'<h2 class="offer-price">{t("price")} <span>{t("price_unit")}</span></h2><p class="offer-note"><strong>{t("price_note")}.</strong> {t("price_reason")}</p>{checks("price_points")}'
            f'<div class="button-row">{button(c("cta"), "/contact/", "btn-primary")}</div></div>'
            f'<div class="offer-extras"><div><h3>{t("care_heading")}</h3><p>{t("care")}</p></div>'
            f'<div><h3>{t("extra_heading")}</h3>{checks("extra")}</div>'
            f'<div><h3>{t("services_heading")}</h3><p>{t("services")}</p></div></div></div></section>'
        )
        stats = ''.join(f'<li><strong>{e(row["value"])}</strong><span>{e(row["label"])}</span></li>' for row in c('proof_stats'))
        proof = (
            f'<section class="section wrap" id="past-work"><div class="case-detail"><div>{eyebrow(c("proof_label"))}<h2>{t("proof_heading")}</h2>'
            f'<p>{t("proof")}</p><div class="hero-proof"><ul>{stats}</ul><p>{t("proof_date")}</p></div>{link(c("proof_link"), site["HOSPITAL_PROJECT"]["route"])}</div>'
            f'<figure class="clinics-shot past-work-shot">{site["hospital_screenshot"]("desktop")}<figcaption>{t("proof_caption")}</figcaption></figure></div></section>'
        )
        services = ''.join(
            f'<article><h3>{e(row["heading"])}</h3><p><strong>{e(row["when"])}</strong></p><p>{e(row["description"])}</p></article>'
            for row in c('next_services')
        )
        next_services = (
            f'<section class="section wrap" id="next-services"><div class="section-heading"><div>{eyebrow(c("next_label"))}<h2>{t("next_heading")}</h2></div></div>'
            f'<p class="section-intro">{t("next_intro")}</p><div class="scope-grid">{services}</div>'
            f'<p class="scope-note">{t("next_note")}</p><div class="button-row">{link(c("next_link"), "/digital-marketing-for-clinics-hospitals/")}</div></section>'
        )
        closing = (
            f'<section class="section wrap"><div class="case-cta"><div><h2>{t("closing_heading")}</h2><p>{t("closing")}</p></div>'
            f'<div class="case-cta-actions">{button(c("cta"), "/contact/", "btn-primary")}</div></div></section>'
        )
        questions = [(row['question'], row['answer'], *([(row['link_label'], row['link'])] if row.get('link') else []))
                     for row in c('faqs')]
        return (hero + call + scope + example + price + proof + journey(c('steps')) + next_services
                + faq(questions, c('faq_title')) + closing)

    def about():
        hero='<section class="page-hero"><div class="wrap">'+breadcrumb('About')+'<div class="page-hero-grid"><div>'+eyebrow(copy_value('about', 'talha_alam_digitaltalha'))+('<h1>' + copy_text('about', 'about_talha_alam') + '<br> <span class="accent">' + copy_text('about', 'your_digital_marketer') + '</span></h1><p>' + copy_text('about', 'i_m_talha_a_freelance') + '</p><p>' + copy_text('about', 'paid_advertising_is_my_main') + '</p><div class="button-row">')+button(copy_value('about', 'explore_my_work'),'/projects/','btn-primary')+'</div></div>'+portrait('/about/')+'</div></div></section>'
        story=[(row['heading'], row['description']) for row in copy_value('about', 'story')]
        background=section(copy_value('about', 'my_journey'),copy_text('about', 'from_curiosity_to_practical_work'),'<div class="timeline">'+''.join(f'<article><span class="num">0{i+1}</span><div><h3>{e(a)}</h3><p>{e(b)}</p></div></article>' for i,(a,b) in enumerate(story))+'</div>')
        thinking=section(copy_value('about', 'how_i_think_about_the'),copy_text('about', 'understand_the_problem') + '<br>' + copy_text('about', 'then_choose_the_approach'),('<div class="narrative"><p class="large-copy">' + copy_text('about', 'advertising_should_make_a_useful') + '</p><div class="prose"><p>' + copy_text('about', 'before_writing_an_ad_or') + '</p><p>' + copy_text('about', 'a_campaign_a_website_and') + '</p></div></div>'),'soft')
        skills=copy_value('about', 'skills')
        practice=section(copy_value('about', 'skills_focus'),copy_text('about', 'the_practical_work_behind_the'),('<p class="section-intro">' + copy_text('about', 'my_foundation_is_in_paid') + '</p><ul class="skill-tags">')+''.join('<li>'+e(t)+'</li>' for t in skills)+'</ul><div class="button-row">'+link(copy_value('about', 'explore_google_ads'),'/google-ads/')+link(copy_value('about', 'explore_meta_ads'),'/meta-ads/')+link(copy_value('about', 'explore_seo'),'/seo/')+link(copy_value('about', 'explore_website_creation'),'/website-creation/')+'</div>')
        principles=[(row['heading'], row['description']) for row in copy_value('about', 'principles')]
        expectations=section(copy_value('about', 'what_you_can_expect'),copy_text('about', 'a_direct_thoughtful_working_relationship'),'<div class="scope-grid">'+''.join('<article><h3>'+a+'</h3><p>'+b+'</p></article>' for a,b in principles)+'</div>','soft')
        return hero+background+thinking+practice+expectations

    def contact():
        hero='<section class="page-hero"><div class="wrap">'+breadcrumb('Contact')+('<h1>' + copy_text('contact', 'contact_talha_alam') + '<br> <span class="accent">' + copy_text('contact', 'about_your_project') + '</span></h1><p>' + copy_text('contact', 'a_website_an_ad_campaign') + '</p></div></section>')
        form=original_form('general',compact=True)
        return hero+('<section class="section contact-section" id="contact"><div class="wrap contact-layout"><div class="contact-intro"><h2>' + copy_text('contact', 'a_simple_first_step') + '</h2><p>' + copy_text('contact', 'tell_me_what_your_business') + '</p>')+('<p class="form-note">' + copy_text('contact', 'i_ll_reply_using_the') + '</p></div>')+form+'</div></section>'

    def projects():
        hero='<section class="page-hero"><div class="wrap">'+breadcrumb('Projects')+('<h1>' + copy_text('projects', 'digital_marketing') + '<br> <span class="accent">' + copy_text('projects', 'website_projects') + '</span></h1><p>' + copy_text('projects', 'see_how_the_purnea_hospital') + '</p></div></section>')
        listing=('<section class="section wrap"><div class="project-tools"><label class="search-box"><span aria-hidden="true">⌕</span><input type="search" placeholder="' + attribute('projects', 'search_projects_or_topics') + '" aria-label="Search projects" data-project-search></label><span class="label">' + copy_text('projects', 'websites_campaigns_research') + '</span></div><p class="search-result" data-search-result role="status">2 projects found</p><div class="project-list">')+site['hospital_card'](2)+project_card(2)+'</div></section>'
        return hero+listing

    site.update(home=home,services=services_page,service=lambda path,name:service_page('search' if name=='Google Ads' else 'social'),website_creation=lambda:service_page('website'),seo_service=lambda:service_page('seo'),clinics_page=clinics_page,clinic_website_page=clinic_website_page,about=about,contact=contact,projects=projects,service_cards=service_cards,project_card=project_card)
