(() => {
  const menu = document.querySelector('[data-menu]');
  const nav = document.querySelector('#primary-nav');
  const closeMenu = () => { if (!menu) return; menu.setAttribute('aria-expanded', 'false'); nav.classList.remove('is-open'); };
  menu?.addEventListener('click', () => { const open = menu.getAttribute('aria-expanded') !== 'true'; menu.setAttribute('aria-expanded', String(open)); nav.classList.toggle('is-open', open); });
  document.addEventListener('keydown', event => { if(event.key === 'Escape' && menu?.getAttribute('aria-expanded') === 'true') { closeMenu(); menu.focus(); } });
  nav?.addEventListener('click', event => { if(event.target.closest('a')) closeMenu(); });
  window.matchMedia('(min-width: 861px)').addEventListener('change', closeMenu);
  document.querySelectorAll('.faq details').forEach(detail => detail.addEventListener('toggle', () => { if(detail.open) document.querySelectorAll('.faq details').forEach(other => { if(other!==detail) other.open=false; }); }));
  const search = document.querySelector('[data-project-search]');
  const result = document.querySelector('[data-search-result]');
  search?.addEventListener('input', () => {
    const terms = search.value.toLowerCase().match(/\S+/g) || [];
    let count = 0;
    document.querySelectorAll('[data-project]').forEach(card => {
      const text = card.textContent.toLowerCase();
      const match = terms.every(term => text.includes(term));
      card.hidden = !match;
      if (match) count++;
    });
    result.textContent = count ? `${count} project${count === 1 ? '' : 's'} found` : 'No projects match your search. Try “hospital” or “Meta”.';
  });
  // Analytics: one small helper; only fixed, low-cardinality values (never form input) go to the dataLayer.
  const track=(event, params) => { window.dataLayer=window.dataLayer||[]; window.dataLayer.push(Object.assign({event}, params)); };
  const SERVICES={'google ads':'google_ads','meta ads':'meta_ads','website creation':'website_creation','seo':'seo','not sure yet':'not_sure','general':'general'};
  const serviceName=value => SERVICES[String(value||'general').trim().toLowerCase()] || 'other';
  const PAGE_SERVICES={'/google-ads/':'google_ads','/meta-ads/':'meta_ads','/website-creation/':'website_creation','/seo/':'seo'};
  document.addEventListener('click', event => {
    const link=event.target?.closest?.('a.btn[href]');
    if(!link || !/^(\/contact\/|#contact)/.test(link.getAttribute('href')||'')) return;
    const path=window.location?.pathname||'/';
    const place=link.closest('.site-header')?'header':link.closest('.hero, .page-hero')?'hero':'content';
    const service=PAGE_SERVICES[path]||'general';
    const cta=link.dataset?.cta || (place==='header'?'book_consultation':service==='seo'?'book_seo_consultation':path.startsWith('/projects/')?'discuss_website':'book_consultation');
    track('cta_click', {cta_id:cta, cta_location:place, service_name:service});
  });
  document.querySelectorAll('[data-enquiry]').forEach(form => {
    const status=form.querySelector('[role="status"]');
    const submit=form.querySelector('[type="submit"]');
    let started=false;
    form.addEventListener('input', () => { if(started) return; started=true; track('form_start', {form_type:'contact'}); });
    form.addEventListener('submit', async event => {
      event.preventDefault(); if(!form.reportValidity()) return;
      const selectedService=serviceName(form.querySelector('[name="service"]')?.value || form.dataset.service);
      let errorCategory='unavailable';
      submit.disabled=true; submit.textContent='Sending…'; status.textContent=''; status.classList.remove('error');
      try {
        const response=await fetch('/api/enquiry.php', {method:'POST',body:new FormData(form),headers:{Accept:'application/json'}});
        const type=response.headers.get('content-type')||'';
        if(!type.includes('application/json')) throw new Error('The enquiry form is temporarily unavailable. Please try again later.');
        const data=await response.json();
        if(!response.ok || !data.ok) { errorCategory='server'; throw new Error(data.message||'Your enquiry could not be sent. Please try again.'); }
        status.textContent='Your enquiry was accepted for delivery. I’ll review your details and get back to you.';
        form.reset();
        track('generate_lead', {form_type:'contact', service_name:selectedService});
      } catch(error) {
        status.classList.add('error'); status.textContent=error.message || 'Your enquiry could not be sent. Please try again.';
        track('form_error', {form_type:'contact', error_category:errorCategory});
      }
      finally { submit.disabled=false; submit.textContent=submit.dataset.label; }
    });
  });
  document.querySelector('[data-back-top]')?.addEventListener('click', () => window.scrollTo({top:0,behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'}));
  if('IntersectionObserver' in window) {
    const reveal=new IntersectionObserver(entries => entries.forEach(entry => { if(entry.isIntersecting) {entry.target.classList.add('is-visible'); reveal.unobserve(entry.target);} }),{threshold:.08});
    document.querySelectorAll('[data-reveal]').forEach(el => reveal.observe(el));
  }
})();

