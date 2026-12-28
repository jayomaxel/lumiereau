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

  // Cover the route change briefly so each destination settles without a scroll jump.
  var routeTransitionBusy = false;
  function navigateSoftly(href, openDirectory, beforeNavigate) {
    if (!href || routeTransitionBusy) return;
    routeTransitionBusy = true;
    var veil = document.createElement('div');
    veil.className = 'route-veil';
    veil.setAttribute('aria-hidden', 'true');
    document.body.appendChild(veil);
    function go() {
      if (beforeNavigate) beforeNavigate();
      if (openDirectory) {
        window.lumiereKeepDirectory = true;
        try { sessionStorage.setItem('lumiere-directory-language', '1'); } catch (e) {}
      }
      if (window.LumiereNavigate && href.charAt(0) === '#') {
        window.LumiereNavigate(href);
        try { sessionStorage.removeItem('lumiere-directory-language'); } catch (e) {}
        window.requestAnimationFrame(function () {
          window.requestAnimationFrame(function () {
            veil.classList.remove('is-visible');
            setTimeout(function () { veil.remove(); routeTransitionBusy = false; }, reduceMotion ? 0 : 360);
          });
        });
      } else {
        window.location.href = href;
      }
    }
    if (reduceMotion) { go(); return; }
    window.requestAnimationFrame(function () {
      veil.classList.add('is-visible');
      setTimeout(go, 200);
    });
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
        var intro = qs('.home-directory, .intro-section', activeRoot);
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
          if (document.body.dataset.page !== 'home') {
            var home = qs('#header-home-link', header);
            if (home) navigateSoftly(home.getAttribute('href'), true);
            return;
          }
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
  function initHomeDirectory(root) {
    var view = qs('.spa-view.is-active', root) || root;
    var directory = qs('.home-directory', view);
    var hero = qs('.hero', view);
    if (!directory || !hero) return false;
    function restoreDirectoryLanguage() {
      try {
        if (sessionStorage.getItem('lumiere-directory-language') !== '1') return;
        sessionStorage.removeItem('lumiere-directory-language');
        if (directory.openMenu) directory.openMenu();
      } catch (e) {}
    }
    if (directory.dataset.bound) {
      restoreDirectoryLanguage();
      return true;
    }
    directory.dataset.bound = '1';
    var open = false;
    var lockUntil = 0;
    var backdrop = qs('.directory-backdrop', directory);
    var deck = qs('.hero-slides', hero);
    var active = function () {
      var activeView = qs('.spa-view.is-active');
      return document.body.dataset.page === 'home' && (!activeView || activeView.contains(directory));
    };
    function distance() { return Math.max(1, hero.offsetHeight); }
    function setOpen(next, move) {
      if (open === next) return;
      open = next;
      // Keep a single video surface. WebKit can composite hidden duplicate
      // video layers over the page when the directory is transformed.
      if (deck && backdrop) {
        if (open) backdrop.appendChild(deck);
        else hero.insertBefore(deck, hero.firstChild);
      }
      lockUntil = Date.now() + (reduceMotion ? 120 : 850);
      document.body.classList.toggle('directory-open', open);
      directory.classList.toggle('is-open', open);
      directory.setAttribute('aria-hidden', open ? 'false' : 'true');
      if (open) directory.removeAttribute('inert');
      else directory.setAttribute('inert', '');
      hero.setAttribute('aria-hidden', open ? 'true' : 'false');
      if (open) hero.setAttribute('inert', '');
      else hero.removeAttribute('inert');
      if (move) window.scrollTo(0, open ? distance() : 0);
    }
    qsa('[data-directory-lang]', directory).forEach(function (link) {
      link.addEventListener('click', function (event) {
        if (!window.LumiereSwitchDirectoryLanguage) return;
        event.preventDefault();
        if (link.classList.contains('is-active')) return;
        if (window.LumiereSwitchDirectoryLanguage) {
          window.LumiereSwitchDirectoryLanguage(link.getAttribute('href'));
          return;
        }
        try { sessionStorage.setItem('lumiere-directory-language', '1'); } catch (e) {}
        window.lumiereKeepDirectory = true;
        setOpen(false, false);
      });
    });
    directory.restoreOpen = function (next) {
      setOpen(next, false);
      document.body.classList.toggle('directory-open', next);
    };
    directory.openMenu = function () {
      setOpen(true, false);
      lockUntil = Date.now() + 1200;
      window.scrollTo(0, distance());
    };
    restoreDirectoryLanguage();
    var next = qs('[data-home-next]', hero);
    var back = qs('[data-home-back]', directory);
    if (next) next.addEventListener('click', function () { setOpen(true, true); });
    if (back) back.addEventListener('click', function () { setOpen(false, true); });
    window.addEventListener('scroll', function () {
      if (!active()) return;
      var y = window.scrollY || window.pageYOffset || 0;
      var h = distance();
      if (Date.now() < lockUntil) return;
      if (!open && y > Math.min(35, h * .04)) setOpen(true, true);
      else if (open && y < h - Math.min(35, h * .04)) setOpen(false, true);
    }, { passive: true });
    window.addEventListener('keydown', function (e) {
      if (!active()) return;
      if (e.key === 'Escape' || e.key === 'PageUp' || e.key === 'ArrowUp') {
        if (open) { e.preventDefault(); setOpen(false, true); }
      } else if ((e.key === 'PageDown' || e.key === 'ArrowDown') && !open) {
        e.preventDefault(); setOpen(true, true);
      }
    });
    qsa('a.directory-link', directory).forEach(function (link) {
      link.addEventListener('click', function (event) {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
        event.preventDefault();
        navigateSoftly(link.getAttribute('href'), false, function () {
          document.body.classList.remove('directory-open');
          directory.classList.remove('is-open');
          directory.setAttribute('aria-hidden', 'true');
          directory.setAttribute('inert', '');
          hero.removeAttribute('inert');
          hero.setAttribute('aria-hidden', 'false');
          setOpen(false, false);
          lockUntil = 0;
        });
      });
    });
    return true;
  }

  function initHomeScroll(root) {
    if (document.body.dataset.page !== 'home') return;
    if (initHomeDirectory(root)) return;
    var sections = qsa('.home-directory, .intro-section', root);
    var heroes = qsa('.hero', root);
    var section = sections[0];
    var grid = qs('.directory-inner, .intro-grid', section || root);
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
      return { hero: qs('.hero', activeRoot), intro: qs('.home-directory, .intro-section', activeRoot) };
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
      // Disable the site's global smooth-scroll rule while the custom RAF
      // animation runs. Otherwise Chrome queues a second smooth animation for
      // every frame and Safari may keep the page moving after the snap ends.
      document.documentElement.classList.add('home-snap-in-progress');
      var start = window.scrollY || window.pageYOffset || 0;
      var destination = topOf(el);
      var duration = reduceMotion ? 0 : 920;
      var startTime = 0;
      homeSnapMinUntil = Date.now() + (reduceMotion ? 80 : 980);
      function finishSnap() {
        window.scrollTo(0, destination);
        window.dispatchEvent(new Event('scroll'));
        window.requestAnimationFrame(function () {
          document.documentElement.classList.remove('home-snap-in-progress');
        });
      }
      function animate(time) {
        if (!startTime) startTime = time;
        var progress = Math.min(1, (time - startTime) / duration);
        // A small, controlled overshoot gives the section landing a soft “duang”.
        var eased = progress < 1
          ? 1 + 2.15 * Math.pow(progress - 1, 3) + 1.15 * Math.pow(progress - 1, 2)
          : 1;
        window.scrollTo(0, start + (destination - start) * eased);
        if (progress < 1) window.requestAnimationFrame(animate);
        else finishSnap();
      }
      if (duration) window.requestAnimationFrame(animate);
      else finishSnap();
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
    qsa('[data-home-next]', root).forEach(function (button) {
      if (button.dataset.nextBound) return;
      button.dataset.nextBound = '1';
      button.addEventListener('click', function () {
        var parts = activeHomeParts();
        if (parts.intro) snapTo(parts.intro);
      });
    });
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

    var deck = qs('.hero-slides', hero) || qs('.home-directory .hero-slides', hero.parentElement);
    var slides = deck ? qsa('.hero-slide', deck) : [];
    // Safari requires the muted property before requesting autoplay.
    slides.forEach(function (slide) {
      var video = qs('video', slide);
      if (!video) return;
      video.defaultMuted = true;
      video.muted = true;
      video.playsInline = true;
      video.setAttribute('playsinline', '');
      video.setAttribute('webkit-playsinline', '');
    });
    var dots = qsa('.hero-dots button', hero);
    var pauseBtn = qs('.hero-ctrl', hero);
    if (!slides.length) return;

    var idx = Math.max(0, slides.findIndex(function (slide) { return slide.classList.contains('is-active'); }));
    // The homepage hero is an explicit user-requested carousel, so keep it
    // moving on all browser defaults (including OS reduced-motion settings).
    var playing = true;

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

    function retryVisibleVideo() {
      if (!playing) return;
      var video = qs('video', slides[idx]);
      if (!video || !video.paused) return;
      video.muted = true;
      var attempt = video.play();
      if (attempt && attempt.catch) attempt.catch(function () {});
    }
    if (!hero.dataset.videoGestureBound) {
      hero.dataset.videoGestureBound = '1';
      document.addEventListener('pointerdown', retryVisibleVideo, { passive: true });
      document.addEventListener('keydown', retryVisibleVideo);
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

    showSlide(idx);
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
    var selected = triggers.findIndex(function (trigger) { return trigger.classList.contains('is-active'); });
    activate(Math.max(0, selected));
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
    qsa('.profile-page .profile-sections', root).forEach(function (section) {
      if (section.dataset.swipeBound) return;
      section.dataset.swipeBound = '1';
      var cards = qsa('.profile-card', section);
      var grid = qs('.profile-cards', section);
      if (!grid || !cards.length) return;
      var nav = document.createElement('div');
      nav.className = 'profile-swipe-nav';
      var index = 0;
      var buttons = cards.map(function (card, i) {
        var button = document.createElement('button');
        button.type = 'button';
        button.setAttribute('aria-label', (i + 1) + ' / ' + cards.length);
        button.addEventListener('click', function () {
          goTo(i);
        });
        nav.appendChild(button);
        return button;
      });
      grid.insertAdjacentElement('afterend', nav);
      var autoTimer = null, settleTimer = null, visible = false, touching = false;
      function narrowCarousel() { return window.matchMedia('(max-width: 760px)').matches; }
      function stopAuto() { clearTimeout(autoTimer); autoTimer = null; }
      function scheduleAuto() {
        stopAuto();
        if (!visible || !narrowCarousel() || document.hidden || touching) return;
        autoTimer = setTimeout(function () { goTo((index + 1) % cards.length); }, 5000);
      }
      function offsetFor(i) { return cards[i].offsetLeft - cards[0].offsetLeft; }
      function show(next) {
        index = Math.max(0, Math.min(cards.length - 1, next));
        cards.forEach(function (card, i) { card.classList.toggle('is-scroll-active', i === index); });
        buttons.forEach(function (button, i) { button.setAttribute('aria-current', i === index ? 'true' : 'false'); });
      }
      function goTo(next) {
        stopAuto();
        if (!narrowCarousel() || !grid.clientWidth) return;
        grid.scrollTo({ left: offsetFor(next), behavior: reduceMotion ? 'auto' : 'smooth' });
      }
      function settled() {
        if (!grid.clientWidth || !narrowCarousel()) return;
        var nearest = Math.max(0, Math.min(cards.length - 1, Math.round(grid.scrollLeft / grid.clientWidth)));
        show(nearest);
        scheduleAuto();
      }
      grid.addEventListener('scroll', function () {
        if (!narrowCarousel() || !grid.clientWidth) return;
        stopAuto();
        show(Math.round(grid.scrollLeft / grid.clientWidth));
        clearTimeout(settleTimer);
        settleTimer = setTimeout(settled, 180);
      }, { passive: true });
      grid.addEventListener('touchstart', function () { touching = true; stopAuto(); }, { passive: true });
      function touchDone() { touching = false; clearTimeout(settleTimer); settleTimer = setTimeout(settled, 180); }
      grid.addEventListener('touchend', touchDone, { passive: true });
      grid.addEventListener('touchcancel', touchDone, { passive: true });
      var wheelLocked = false, wheelEnd = null, wheelDistance = 0;
      grid.addEventListener('wheel', function (event) {
        if (!narrowCarousel() || Math.abs(event.deltaX) <= Math.abs(event.deltaY)) return;
        event.preventDefault();
        stopAuto();
        clearTimeout(wheelEnd);
        wheelEnd = setTimeout(function () {
          wheelLocked = false;
          wheelDistance = 0;
          scheduleAuto();
        }, 220);
        if (wheelLocked) return;
        wheelDistance += event.deltaX;
        if (Math.abs(wheelDistance) < 18) return;
        wheelLocked = true;
        goTo(Math.max(0, Math.min(cards.length - 1, index + (wheelDistance > 0 ? 1 : -1))));
      }, { passive: false });
      if (window.IntersectionObserver) {
        var carouselObserver = new IntersectionObserver(function (entries) {
          visible = entries[0].isIntersecting;
          scheduleAuto();
        }, { threshold: 0.2 });
        carouselObserver.observe(grid);
      } else { visible = true; }
      document.addEventListener('visibilitychange', scheduleAuto);
      window.addEventListener('resize', function () {
        if (narrowCarousel()) grid.scrollTo({ left: offsetFor(index), behavior: 'instant' });
        scheduleAuto();
      });
      show(0);
      scheduleAuto();


    });
    qsa('[data-profile-jump]', root).forEach(function (button) {
      if (button.dataset.bound) return;
      button.dataset.bound = '1';
      button.addEventListener('click', function () {
        var page = button.closest('.profile-page');
        var target = page && qsa('.profile-section', page).find(function (section) { return section.id === button.dataset.profileJump; });
        if (target && page.contains(target)) target.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
      });
    });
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
    var editorial = qs('.services-editorial', root);
    if (editorial) {
      editorial.classList.remove('is-entering');
      void editorial.offsetWidth;
      editorial.classList.add('is-entering');
      clearTimeout(editorial.entryTimer);
      editorial.entryTimer = setTimeout(function () {
        editorial.classList.remove('is-entering');
      }, 600);
    }


    function openOnly(targetItem) {
      var visualId = targetItem ? targetItem.id : items[0].id;
      qsa('[data-service-visual]', root).forEach(function (visual) {
        visual.classList.toggle('is-active', visual.dataset.serviceVisual === visualId);
      });
      items.forEach(function (item) {
        var on = item === targetItem;
        item.classList.toggle('is-open', on);
        var btn = qs('.service-trigger', item);
        if (btn) btn.setAttribute('aria-expanded', on ? 'true' : 'false');
        var panel = qs('.service-panel', item);
        if (panel) panel.inert = !on;
      });
    }

    items.forEach(function (item) {
      if (item.dataset.bound) return;
      item.dataset.bound = '1';
      var btn = qs('.service-trigger', item);
      if (!btn) return;
      btn.addEventListener('click', function () {
        var already = item.classList.contains('is-open');
        openOnly(already ? null : item);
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

  function initPortfolio(root) {
    qsa('.portfolio-gallery', root).forEach(function (gallery) {
      if (gallery.dataset.bound) return;
      gallery.dataset.bound = '1';
      var track = qs('.portfolio-track', gallery);
      var cards = qsa('.portfolio-card', track);
      if (!cards.length) return;
      var pointerX = null, target = 0, frame = 0, last = 0;
      function select(card) {
        cards.forEach(function (item) { item.classList.toggle('is-active', item === card); });
      }
      select(cards[0]);
      function stop() {
        pointerX = null;
        target = track.scrollLeft;
        last = 0;
        if (frame) cancelAnimationFrame(frame);
        frame = 0;
      }
      function tick(time) {
        frame = 0;
        var dt = last ? Math.min(time - last, 40) / 1000 : 1 / 60;
        last = time;
        var delta = target - track.scrollLeft;
        if (Math.abs(delta) < 1) { last = 0; return; }
        track.scrollLeft += Math.sign(delta) * Math.min(Math.abs(delta) * 0.16, 250 * dt);
        frame = requestAnimationFrame(tick);
      }
      track.addEventListener('pointermove', function (event) {
        if (event.pointerType !== 'mouse') return;
        var card = event.target.closest('.portfolio-card');
        if (card) select(card);
        if (reduceMotion) return;
        if (pointerX === null) {
          pointerX = event.clientX;
          target = track.scrollLeft;
          return;
        }
        var movement = Math.max(-40, Math.min(40, event.clientX - pointerX));
        pointerX = event.clientX;
        target = Math.max(0, Math.min(track.scrollWidth - track.clientWidth, target + movement * 0.8));
        if (movement && !frame) frame = requestAnimationFrame(tick);
      });
      track.addEventListener('focusin', function (event) {
        stop();
        var card = event.target.closest('.portfolio-card');
        if (card) select(card);
      });
      track.addEventListener('pointerleave', stop);
      track.addEventListener('pointerdown', stop);
      track.addEventListener('wheel', stop, { passive: true });
      track.addEventListener('touchstart', stop, { passive: true });
    });
  }

  function initServiceScopes(root) {
    qsa('.scope-tabs', root).forEach(function (list) {
      if (list.dataset.bound) return;
      list.dataset.bound = '1';
      var tabs = qsa('[role="tab"]', list);
      function select(index, focus) {
        tabs.forEach(function (tab, i) {
          var on = i === index;
          tab.classList.toggle('is-active', on);
          tab.setAttribute('aria-selected', on ? 'true' : 'false');
          tab.tabIndex = on ? 0 : -1;
          var panel = document.getElementById(tab.getAttribute('aria-controls'));
          if (panel) panel.hidden = !on;
        });
        if (focus) tabs[index].focus();
      }
      tabs.forEach(function (tab, i) {
        tab.addEventListener('click', function () { select(i, false); });
        tab.addEventListener('keydown', function (event) {
          var next = i;
          if (event.key === 'ArrowRight') next = (i + 1) % tabs.length;
          else if (event.key === 'ArrowLeft') next = (i + tabs.length - 1) % tabs.length;
          else if (event.key === 'Home') next = 0;
          else if (event.key === 'End') next = tabs.length - 1;
          else return;
          event.preventDefault();
          select(next, true);
        });
      });
    });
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
        var params = new URLSearchParams({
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
        });
        fetch(endpoint, {
          method: 'POST',
          headers: {
            'Accept': 'application/json'
          },
          body: params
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
    initServiceScopes(root);
    initPortfolio(root);
    initAboutCards(root);
    initContactForm(root);
    initBackToTop();
  }

  // Transfer interaction state between equivalent language views.
  var stateSelectors = [
    ['.service-item', 'is-open'], ['.process-step', 'is-active'],
    ['.about-card', 'is-open'], ['.profile-card', 'is-open'], ['.hero-slide', 'is-active'],
    ['.kw-trigger', 'is-active'], ['.what-layer', 'is-active'],
    ['.scope-tabs [role=tab]', 'is-active'], ['.portfolio-card', 'is-active'],
    ['.hero-dots button', 'is-active']
  ];
  function captureLanguageState(root) {
    var state = { y: window.scrollY || 0, classes: {}, fields: {}, directory: !!qs('.home-directory.is-open', root) };
    state.details = qsa('details', root).map(function (el) { return el.open; });
    stateSelectors.forEach(function (entry) {
      state.classes[entry[0]] = qsa(entry[0], root).map(function (el) { return el.classList.contains(entry[1]); });
    });
    qsa('input[name], textarea[name], select[name]', root).forEach(function (el) {
      state.fields[el.name] = { value: el.value, checked: el.checked };
    });
    var anchors = qsa('h1, h2, h3, .service-item, .profile-section, .enquiry-form, .home-directory', root);
    var best = Infinity;
    anchors.forEach(function (el, i) {
      var top = el.getBoundingClientRect().top;
      if (top <= 140 && Math.abs(top - 110) < best) {
        best = Math.abs(top - 110); state.anchor = i; state.offset = top;
      }
    });
    return state;
  }
  function restoreLanguageState(root, state) {
    if (!root || !state) return;
    stateSelectors.forEach(function (entry) {
      var flags = state.classes[entry[0]] || [];
      qsa(entry[0], root).forEach(function (el, i) {
        if (i >= flags.length) return;
        el.classList.toggle(entry[1], flags[i]);
        if (entry[0] === '.service-item') {
          var btn = qs('.service-trigger', el), panel = qs('.service-panel', el);
          if (btn) btn.setAttribute('aria-expanded', flags[i] ? 'true' : 'false');
          if (panel) panel.inert = !flags[i];
        }
      });
    });
    qsa('input[name], textarea[name], select[name]', root).forEach(function (el) {
      var field = state.fields[el.name];
      if (field) { el.value = field.value; if (field.checked !== undefined) el.checked = field.checked; }
    });
    qsa('.profile-card', root).forEach(function (card) {
      card.classList.remove('is-preview');
      if (card.syncExpanded) card.syncExpanded();
    });
    // Run the active controls so their associated text and timers stay in sync.
    ['.hero-dots button', '.kw-trigger'].forEach(function (selector) {
      var flags = state.classes[selector] || [];
      var index = flags.indexOf(true);
      var control = qsa(selector, root)[index];
      if (control) control.click();
    });
    qsa('.scope-tabs [role=tab]', root).forEach(function (tab, i) {
      if ((state.classes['.scope-tabs [role=tab]'] || [])[i]) tab.click();
    });
    qsa('details', root).forEach(function (el, i) {
      if (state.details && i < state.details.length) el.open = state.details[i];
    });
    var directory = qs('.home-directory', root);
    if (directory && directory.restoreOpen) directory.restoreOpen(state.directory);
    function restoreScroll() {
      var anchors = qsa('h1, h2, h3, .service-item, .profile-section, .enquiry-form, .home-directory', root);
      var anchor = anchors[state.anchor];
      var y = anchor ? window.scrollY + anchor.getBoundingClientRect().top - state.offset : state.y;
      window.scrollTo({ top: Math.max(0, y), left: 0, behavior: 'instant' });
    }
    restoreScroll();
    window.requestAnimationFrame(restoreScroll);
  }
  window.LumiereLanguageState = { capture: captureLanguageState, restore: restoreLanguageState };

  // Static pages use the same state transfer across document navigations.
  if (!qs('.spa-view')) {
    document.addEventListener('click', function (event) {
      var link = event.target.closest('.lang-switch a, .hero-lang-switch a, [data-directory-lang]');
      if (!link || link.classList.contains('is-active')) return;
      try {
        sessionStorage.setItem('lumiere-language-state', JSON.stringify({
          path: new URL(link.href).pathname, state: captureLanguageState(qs('main') || document)
        }));
      } catch (e) {}
    });
    window.addEventListener('pageshow', function () {
      try {
        var saved = JSON.parse(sessionStorage.getItem('lumiere-language-state') || 'null');
        sessionStorage.removeItem('lumiere-language-state');
        if (saved && saved.path === location.pathname) {
          if (window.LumiereInit) window.LumiereInit(document);
          restoreLanguageState(qs('main') || document, saved.state);
        }
      } catch (e) {}
    });
  }

  window.LumiereInit = initPage;

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { initPage(document); });
  } else {
    initPage(document);
  }
})();
