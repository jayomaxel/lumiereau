/* ==========================================================================
   Lumière Australia — Interactive Behaviors
   Progressive enhancement for multi-page static build (dist/) and single-file
   offline preview (Lumiere-Preview.html).
   ========================================================================== */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var heroTimer = null;

  function qs(sel, root) {
    return (root || document).querySelector(sel);
  }
  function qsa(sel, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(sel));
  }

  /* 01 & 03 · Dual-State Floating -> Full-Width Navigation + Mobile Drawer */
  function initHeader() {
    var header = qs('#site-header');
    if (!header) return;
    var toggle = qs('#menu-toggle', header);

    function updateNavOnScroll() {
      if (header.classList.contains('menu-open')) {
        header.classList.remove('is-hidden');
        return;
      }
      var y = window.scrollY || window.pageYOffset || 0;
      var activeRoot = qs('.spa-view.is-active') || document;
      var hero = qs('.hero', activeRoot);
      if (hero && document.body.dataset.page === 'home') {
        var heroH = hero.offsetHeight || window.innerHeight || 700;
        header.classList.toggle('is-hidden', y < heroH * 0.42);
        header.classList.remove('is-full');
      } else {
        header.classList.remove('is-hidden');
        header.classList.remove('is-full');
      }
    }

    if (!header.dataset.bound) {
      header.dataset.bound = '1';
      window.addEventListener('scroll', updateNavOnScroll, { passive: true });
      window.addEventListener('resize', updateNavOnScroll);

      if (toggle) {
        toggle.addEventListener('click', function () {
          var open = header.classList.toggle('menu-open');
          toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
          toggle.textContent = open ? (toggle.dataset.closeLabel || 'Close') : (toggle.dataset.menuLabel || 'Menu');
          document.body.style.overflow = open ? 'hidden' : '';
          updateNavOnScroll();
        });
      }

      document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && header.classList.contains('menu-open') && toggle) {
          header.classList.remove('menu-open');
          toggle.setAttribute('aria-expanded', 'false');
          toggle.textContent = toggle.dataset.menuLabel || 'Menu';
          document.body.style.overflow = '';
          updateNavOnScroll();
          toggle.focus();
        }
      });
    }

    // Ensure menu closes on route init
    if (header.classList.contains('menu-open') && toggle) {
      header.classList.remove('menu-open');
      toggle.setAttribute('aria-expanded', 'false');
      toggle.textContent = toggle.dataset.menuLabel || 'Menu';
      document.body.style.overflow = '';
    }
    updateNavOnScroll();
  }

  /* 02 · Home Full-Screen Atmosphere Carousel */
  function initHero(root) {
    if (heroTimer) {
      clearTimeout(heroTimer);
      heroTimer = null;
    }
    var hero = qs('.hero', root);
    if (!hero) return;

    var slides = qsa('.hero-slide', hero);
    var dots = qsa('.hero-dots button', hero);
    var pauseBtn = qs('.hero-ctrl', hero);
    if (!slides.length) return;

    var idx = 0;
    var playing = !reduceMotion;

    if (reduceMotion) {
      qsa('video', hero).forEach(function (v) {
        v.removeAttribute('autoplay');
        v.pause();
      });
    }

    function showSlide(i) {
      idx = (i + slides.length) % slides.length;
      slides.forEach(function (s, k) {
        var on = k === idx;
        s.classList.toggle('is-active', on);
        var v = s.querySelector('video');
        if (v && !on) v.pause();
      });
      dots.forEach(function (d, k) {
        d.classList.toggle('is-active', k === idx);
        d.setAttribute('aria-pressed', k === idx ? 'true' : 'false');
      });
    }

    function syncTimer() {
      if (heroTimer) clearTimeout(heroTimer);
      var vid = slides[idx].querySelector('video');
      if (vid) {
        if (playing && !reduceMotion) {
          vid.muted = true;
          var p = vid.play();
          if (p && p.catch) p.catch(function () {});
        } else {
          vid.pause();
        }
      }
      if (playing && slides.length > 1) {
        var dwell = vid ? 12500 : 4800;
        heroTimer = setTimeout(function () {
          showSlide(idx + 1);
          syncTimer();
        }, dwell);
      }
      if (pauseBtn) {
        pauseBtn.textContent = playing ? (pauseBtn.dataset.pause || 'Pause') : (pauseBtn.dataset.play || 'Play');
        pauseBtn.setAttribute('aria-pressed', playing ? 'false' : 'true');
      }
    }

    if (!hero.dataset.bound) {
      hero.dataset.bound = '1';
      dots.forEach(function (btn, k) {
        btn.addEventListener('click', function () {
          showSlide(k);
          syncTimer();
        });
      });
      if (pauseBtn) {
        pauseBtn.addEventListener('click', function () {
          playing = !playing;
          syncTimer();
        });
      }
    }

    showSlide(0);
    syncTimer();
  }

  /* 04 · What We Do: Underlined Keywords -> Full-Screen Background Switch */
  function initWhatKeywords(root) {
    var sec = qs('.what-section', root);
    if (!sec) return;
    var triggers = qsa('.kw-trigger', sec);
    var layers = qsa('.what-layer', sec);
    var titleEl = qs('.what-card-title', sec);
    var descEl = qs('.what-card-desc', sec);
    var linkEl = qs('.what-card-link', sec);
    var countEl = qs('.what-count', sec);

    function activate(i) {
      triggers.forEach(function (t, k) {
        var on = k === i;
        t.classList.toggle('is-active', on);
        t.setAttribute('aria-expanded', on ? 'true' : 'false');
      });
      layers.forEach(function (l, k) {
        l.classList.toggle('is-active', k === i);
      });
      var active = triggers[i];
      if (!active) return;
      if (titleEl) titleEl.textContent = active.dataset.title || '';
      if (descEl) descEl.textContent = active.dataset.desc || '';
      if (linkEl && active.dataset.href) linkEl.setAttribute('href', active.dataset.href);
      if (countEl) countEl.textContent = '0' + (i + 1) + ' / 0' + triggers.length;
    }

    if (!sec.dataset.bound) {
      sec.dataset.bound = '1';
      triggers.forEach(function (t, i) {
        var pick = function () { activate(i); };
        t.addEventListener('mouseenter', pick);
        t.addEventListener('focus', pick);
        t.addEventListener('click', pick);
        t.addEventListener('keydown', function (e) {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            pick();
          }
        });
      });
    }
    activate(0);
  }

  /* 05 · COLLINS Scroll-Illuminated Service Impact Sentences */
  function initImpactScroll(root) {
    var rows = qsa('.impact-row', root);
    if (!rows.length) return;
    rows.forEach(function (r) { r.classList.remove('is-lit'); });
    rows[0].classList.add('is-default-lit');
    var list = rows[0].parentElement;
    if (list && !list.dataset.impactBound) {
      list.dataset.impactBound = '1';
      list.addEventListener('mouseleave', function () {
        rows.forEach(function (r, k) { r.classList.toggle('is-default-lit', k === 0); });
      });
    }
  }

  /* 04b · About Page Process Interactive Hover / Focus Steps */
  function initProcessSteps(root) {
    var grid = qs('.process-grid', root);
    if (!grid) return;
    var steps = qsa('.process-step', grid);
    if (!steps.length || grid.dataset.bound) return;
    grid.dataset.bound = '1';

    steps.forEach(function (step) {
      var pick = function () {
        steps.forEach(function (s) { s.classList.remove('is-active'); });
        step.classList.add('is-active');
      };
      step.addEventListener('mouseenter', pick);
      step.addEventListener('focus', pick);
      step.addEventListener('click', pick);
    });
  }

  /* Services Page Accordion + Hash Target Auto-Open */
  function initServicesAccordion(root) {
    var items = qsa('.service-item', root);
    if (!items.length) return;

    function openOnly(targetItem) {
      items.forEach(function (item) {
        var on = item === targetItem;
        item.classList.toggle('is-open', on);
        var btn = qs('.service-trigger', item);
        if (btn) btn.setAttribute('aria-expanded', on ? 'true' : 'false');
      });
    }

    items.forEach(function (item) {
      if (item.dataset.bound) return;
      item.dataset.bound = '1';
      var btn = qs('.service-trigger', item);
      if (!btn) return;
      btn.addEventListener('click', function () {
        var already = item.classList.contains('is-open');
        if (already) {
          item.classList.remove('is-open');
          btn.setAttribute('aria-expanded', 'false');
        } else {
          openOnly(item);
        }
      });
    });

    // If URL hash points to a specific service ID (e.g. #brand-incubation), open and scroll to it
    var rawHash = (window.location.hash || '').replace(/^#/, '');
    if (rawHash && rawHash.indexOf('/') === -1) {
      var target = items.filter(function (it) { return it.id === rawHash || it.dataset.serviceId === rawHash; })[0];
      if (target) {
        openOnly(target);
        setTimeout(function () {
          target.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
        }, 60);
      }
    }
  }

  function initContactForm(root) {
    var form = qs('.enquiry-form', root);
    if (!form || form.dataset.bound) return;
    form.dataset.bound = '1';

    var statusEl = qs('.form-status', form);
    var dlBtn = qs('.download-brief-btn', form);
    var lastBriefText = '';

    function buildBriefText(data, isZh) {
      var lines = [
        'LUMIÈRE AUSTRALIA — PROJECT ENQUIRY BRIEF',
        'Generated: ' + new Date().toISOString(),
        '--------------------------------------------------',
        (isZh ? '姓名 / Name: ' : 'Name: ') + data.name,
        (isZh ? '工作邮箱 / Work Email: ' : 'Work email: ') + data.email,
        (isZh ? '品牌或公司 / Brand or Company: ' : 'Brand or company: ') + data.company,
        (isZh ? '官网 / Website: ' : 'Website: ') + (data.website || '—'),
        '',
        (isZh ? '希望协助的事项 / Project Details:' : 'What you’d like help with:'),
        data.message
      ];
      return lines.join('\n');
    }

    if (dlBtn) {
      dlBtn.addEventListener('click', function () {
        if (!lastBriefText) return;
        var blob = new Blob([lastBriefText], { type: 'text/plain;charset=utf-8' });
        var url = URL.createObjectURL(blob);
        var a = document.createElement('a');
        a.href = url;
        a.download = 'lumiere-australia-enquiry.txt';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
      });
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = (qs('[name="name"]', form).value || '').trim();
      var email = (qs('[name="email"]', form).value || '').trim();
      var company = (qs('[name="company"]', form).value || '').trim();
      var website = (qs('[name="website"]', form).value || '').trim();
      var message = (qs('[name="message"]', form).value || '').trim();
      var emailValid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);

      if (!name || !emailValid || !company || !message) {
        statusEl.className = 'form-status is-error';
        statusEl.textContent = form.dataset.msgError || 'Please complete all required fields.';
        if (dlBtn) dlBtn.classList.remove('is-ready');
        return;
      }

      var mode = form.dataset.mode || 'preview_download';
      var endpoint = form.dataset.endpoint || '';
      var isZh = document.documentElement.lang.indexOf('zh') === 0;
      lastBriefText = buildBriefText({ name: name, email: email, company: company, website: website, message: message }, isZh);

      if ((mode === 'endpoint' && endpoint) || mode === 'netlify_forms') {
        var targetUrl = mode === 'netlify_forms' ? window.location.pathname : endpoint;
        var body = new URLSearchParams(new FormData(form)).toString();
        fetch(targetUrl, {
          method: 'POST',
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
          body: body
        }).then(function (res) {
          if (!res.ok) throw new Error('HTTP ' + res.status);
          statusEl.className = 'form-status is-ok';
          statusEl.textContent = form.dataset.msgSuccess || 'Thanks for getting in touch. We’ve received your enquiry.';
          form.reset();
        }).catch(function () {
          statusEl.className = 'form-status is-error';
          statusEl.textContent = isZh ? '提交暂时未成功，请稍后重试或先下载本地咨询简报。' : 'Submission could not be completed right now. You can download your brief below.';
          if (dlBtn) dlBtn.classList.add('is-ready');
        });
      } else {
        // Honest preview mode: never show fake sent confirmation before inbox verification
        statusEl.className = 'form-status is-ok';
        statusEl.textContent = form.dataset.msgPreviewReady || '';
        if (dlBtn) dlBtn.classList.add('is-ready');
      }
    });
  }

  function initBackToTop() {
    qsa('.back-top').forEach(function (btn) {
      if (btn.dataset.bound) return;
      btn.dataset.bound = '1';
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' });
      });
    });
  }

  function initPage(scope) {
    var root = scope || document;
    initHeader();
    initHero(root);
    initWhatKeywords(root);
    initImpactScroll(root);
    initProcessSteps(root);
    initServicesAccordion(root);
    initContactForm(root);
    initBackToTop();
  }

  window.LumiereInit = initPage;

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { initPage(document); });
  } else {
    initPage(document);
  }
})();
