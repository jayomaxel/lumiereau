/* ==========================================================================
   Lumière Australia — Interactive Behaviors
   Progressive enhancement for multi-page static build (dist/) and single-file
   offline preview (Lumiere-Preview.html).
   ========================================================================== */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var heroTimer = null;
  var homeSnapBound = false;
  var homeSnapBusy = false;
  var homeSnapUnlockTimer = null;
  var homeSnapMinUntil = 0;

  function qs(sel, root) {
    return (root || document).querySelector(sel);
  }
  function qsa(sel, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(sel));
  }

  /* 01 · Floating Navigation appears after the homepage hero + Mobile Drawer */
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
        var intro = qs('.intro-section', activeRoot);
        var introTop = intro ? intro.getBoundingClientRect().top + y : heroH;
        // Tie the reveal point to the next section itself so it stays in sync
        // with the snap target across viewport sizes and animated scrolls.
        header.classList.toggle('is-hidden', y < Math.max(0, introTop - 48));
        header.classList.remove('is-full');
      } else {
        header.classList.remove('is-hidden', 'is-full');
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

  /* 02 · Home scroll transition: reveal the intro as it enters view. */
  function initHomeScroll(root) {
    if (document.body.dataset.page !== 'home') return;
    var sections = qsa('.intro-section', root);
    var heroes = qsa('.hero', root);
    var section = sections[0];
    var grid = qs('.intro-grid', section || root);
    var hero = heroes[0];
    if (!section || !grid || !hero) return;

    if (!grid.dataset.scrollRevealBound) {
      grid.dataset.scrollRevealBound = '1';
      if (reduceMotion || !('IntersectionObserver' in window)) {
        grid.classList.add('is-scroll-entered');
      } else {
        grid.classList.add('is-scroll-reveal');
        var observer = new IntersectionObserver(function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              grid.classList.add('is-scroll-entered');
              observer.disconnect();
            }
          });
        }, { threshold: 0.08, rootMargin: '0px 0px -4% 0px' });
        observer.observe(grid);
      }
    }

    function activeHomeParts() {
      var activeRoot = qs('.spa-view.is-active') || document;
      return { hero: qs('.hero', activeRoot), intro: qs('.intro-section', activeRoot) };
    }
    function topOf(el) {
      return el.getBoundingClientRect().top + (window.scrollY || window.pageYOffset || 0);
    }
    function isControl(target) {
      return !!(target && target.closest && target.closest('a, button, input, textarea, select, [role="button"]'));
    }
    function snapTo(el) {
      if (!el || homeSnapBusy) return;
      homeSnapBusy = true;
      var start = window.scrollY || window.pageYOffset || 0;
      var destination = topOf(el);
      var duration = reduceMotion ? 0 : 920;
      var startTime = 0;
      homeSnapMinUntil = Date.now() + (reduceMotion ? 80 : 980);
      function animate(time) {
        if (!startTime) startTime = time;
        var progress = Math.min(1, (time - startTime) / duration);
        // A small, controlled overshoot gives the section landing a soft “duang”.
        var eased = progress < 1
          ? 1 + 2.15 * Math.pow(progress - 1, 3) + 1.15 * Math.pow(progress - 1, 2)
          : 1;
        window.scrollTo(0, start + (destination - start) * eased);
        if (progress < 1) window.requestAnimationFrame(animate);
        else {
          window.scrollTo(0, destination);
          // Ensure fixed-header state is recalculated after the final snap frame.
          window.dispatchEvent(new Event('scroll'));
        }
      }
      if (duration) window.requestAnimationFrame(animate);
      else window.scrollTo(0, destination);
      if (homeSnapUnlockTimer) clearTimeout(homeSnapUnlockTimer);
      homeSnapUnlockTimer = setTimeout(function () { homeSnapBusy = false; }, reduceMotion ? 100 : 1220);
    }
    function bindSwipe(area, direction) {
      if (!area || area.dataset.snapTouchBound) return;
      area.dataset.snapTouchBound = '1';
      var startY = null;
      var startTarget = null;
      area.addEventListener('touchstart', function (e) {
        if (e.touches.length !== 1) { startY = null; return; }
        startY = e.touches[0].clientY;
        startTarget = e.target;
      }, { passive: true });
      area.addEventListener('touchmove', function (e) {
        if (startY === null || homeSnapBusy || isControl(startTarget) || !e.touches.length) return;
        var delta = startY - e.touches[0].clientY;
        if (Math.abs(delta) < 42) return;
        var parts = activeHomeParts();
        if (!parts.hero || !parts.intro) return;
        var heroEnd = topOf(parts.hero) + parts.hero.offsetHeight;
        var y = window.scrollY || window.pageYOffset || 0;
        var next = direction === 'down' && delta > 0 && y < heroEnd - 4;
        var previous = direction === 'up' && delta < 0 && y >= heroEnd - 10 && y <= heroEnd + 10;
        if (next || previous) {
          if (e.cancelable) e.preventDefault();
          startY = null;
          snapTo(next ? parts.intro : parts.hero);
        }
      }, { passive: false });
      area.addEventListener('touchend', function () { startY = null; }, { passive: true });
      area.addEventListener('touchcancel', function () { startY = null; }, { passive: true });
    }
    heroes.forEach(function (item) { bindSwipe(item, 'down'); });
    sections.forEach(function (item) { bindSwipe(item, 'up'); });

    if (homeSnapBound) return;
    homeSnapBound = true;
    window.addEventListener('wheel', function (e) {
      if (document.body.dataset.page !== 'home' || e.ctrlKey || isControl(e.target)) return;
      if (homeSnapBusy) {
        if (e.cancelable) e.preventDefault();
        if (homeSnapUnlockTimer) clearTimeout(homeSnapUnlockTimer);
        homeSnapUnlockTimer = setTimeout(function () {
          var remaining = homeSnapMinUntil - Date.now();
          if (remaining > 0) {
            homeSnapUnlockTimer = setTimeout(function () { homeSnapBusy = false; }, remaining + 220);
          } else {
            homeSnapBusy = false;
          }
        }, 240);
        return;
      }
      if (Math.abs(e.deltaY) < 14) return;
      var parts = activeHomeParts();
      if (!parts.hero || !parts.intro) return;
      var heroEnd = topOf(parts.hero) + parts.hero.offsetHeight;
      var y = window.scrollY || window.pageYOffset || 0;
      if (e.deltaY > 0 && y < heroEnd - 4) {
        if (e.cancelable) e.preventDefault();
        snapTo(parts.intro);
      } else if (e.deltaY < 0 && y >= heroEnd - 10 && y <= heroEnd + 10) {
        if (e.cancelable) e.preventDefault();
        snapTo(parts.hero);
      }
    }, { passive: false });
  }

  /* 02 · Home Full-Screen Atmosphere Carousel */
  function initHero(root) {
    if (heroTimer) {
      clearTimeout(heroTimer);
      heroTimer = null;
    }
    // The single-file preview contains every bilingual route in the DOM.
    // On DOMContentLoaded initPage(document) runs after the SPA router and
    // must bind to the currently visible route rather than the hidden English
    // home view at the start of the document.
    var activeView = qs('.spa-view.is-active', root);
    var heroRoot = activeView || root;
    var hero = qs('.hero', heroRoot);
    if (!hero) return;

    var slides = qsa('.hero-slide', hero);
    var dots = qsa('.hero-dots button', hero);
    var pauseBtn = qs('.hero-ctrl', hero);
    if (!slides.length) return;

    var idx = 0;
    // The homepage hero is an explicit user-requested carousel, so keep it
    // moving on all browser defaults (including OS reduced-motion settings).
    var playing = true;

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
        if (playing) {
          vid.muted = true;
          var p = vid.play();
          if (p && p.catch) p.catch(function () {});
        } else {
          vid.pause();
        }
      }
      if (playing && slides.length > 1) {
        var dwell = slides[idx].querySelector('video') ? 8000 : 5000;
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

  /* About page cards: reveal each description on hover, focus, or tap. */
  function initAboutCards(root) {
    var cards = qsa('.about-card', root);
    cards.forEach(function (card) {
      if (card.dataset.interactionBound) return;
      card.dataset.interactionBound = '1';
      card.addEventListener('click', function () {
        var wasOpen = card.classList.contains('is-open');
        cards.forEach(function (other) { other.classList.remove('is-open'); });
        card.classList.toggle('is-open', !wasOpen);
      });
      card.addEventListener('keydown', function (event) {
        if (event.key === 'Escape') card.classList.remove('is-open');
      });
    });
  }

  /* Services Page Accordion + Hash Target Auto-Open */
  function initServicesAccordion(root) {
    var items = qsa('.service-item', root);
    if (!items.length) return;
    var list = qs('.services-list', root);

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
      item.addEventListener('mouseenter', function () {
        openOnly(item);
      });
      btn.addEventListener('focus', function () {
        openOnly(item);
      });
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

    if (list && !list.dataset.hoverBound) {
      list.dataset.hoverBound = '1';
      list.addEventListener('mouseleave', function () {
        if (!list.contains(document.activeElement)) openOnly(null);
      });
    }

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
      var honeyEl = qs('[name="_honey"]', form);
      if (honeyEl && (honeyEl.value || '').trim() !== '') {
        return;
      }

      var submitBtn = qs('.submit-btn', form);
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

      if (mode === 'endpoint' && endpoint) {
        if (submitBtn) submitBtn.disabled = true;
        statusEl.className = 'form-status';
        statusEl.textContent = isZh ? '正在提交…' : 'Sending…';
        var payload = {
          name: name,
          email: email,
          company: company,
          website: website,
          message: message,
          _replyto: email,
          _subject: 'New Website Enquiry — Lumière Australia',
          _template: 'table',
          _captcha: 'false',
          _honey: ''
        };
        fetch(endpoint, {
          method: 'POST',
          headers: {
            'Accept': 'application/json',
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(payload)
        }).then(function (res) {
          return res.json().catch(function () { return {}; }).then(function (data) {
            var ok = res.ok && (data.success === true || data.success === 'true' || data.ok === true);
            if (!ok) throw new Error(data.message || ('HTTP ' + res.status));
            return data;
          });
        }).then(function () {
          statusEl.className = 'form-status is-ok';
          statusEl.textContent = form.dataset.msgSuccess || 'Thanks for getting in touch. We’ve received your enquiry.';
          if (dlBtn) dlBtn.classList.remove('is-ready');
          form.reset();
        }).catch(function (err) {
          statusEl.className = 'form-status is-error';
          statusEl.textContent = isZh
            ? '提交暂时未成功，请稍后重试或先下载本地咨询简报。'
            : 'Submission could not be completed right now. You can download your brief below.';
          if (dlBtn) dlBtn.classList.add('is-ready');
          if (window.console && console.warn) console.warn('Form submit error:', err);
        }).then(function () {
          if (submitBtn) submitBtn.disabled = false;
        });
      } else if (mode === 'netlify_forms') {
        if (submitBtn) submitBtn.disabled = true;
        var body = new URLSearchParams(new FormData(form)).toString();
        fetch(window.location.pathname, {
          method: 'POST',
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
          body: body
        }).then(function (res) {
          if (!res.ok) throw new Error('HTTP ' + res.status);
          statusEl.className = 'form-status is-ok';
          statusEl.textContent = form.dataset.msgSuccess || 'Thanks for getting in touch. We’ve received your enquiry.';
          if (dlBtn) dlBtn.classList.remove('is-ready');
          form.reset();
        }).catch(function () {
          statusEl.className = 'form-status is-error';
          statusEl.textContent = isZh ? '提交暂时未成功，请稍后重试或先下载本地咨询简报。' : 'Submission could not be completed right now. You can download your brief below.';
          if (dlBtn) dlBtn.classList.add('is-ready');
        }).then(function () {
          if (submitBtn) submitBtn.disabled = false;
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
    initHomeScroll(root);
    initHero(root);
    initWhatKeywords(root);
    initImpactScroll(root);
    initProcessSteps(root);
    initServicesAccordion(root);
    initAboutCards(root);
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
