/* =====================================================================
   THE GAZETTE — vanilla JS only, zero external libraries.
   Guard-claused, one function per feature. Framework-free.
   ===================================================================== */

(function () {
    "use strict";

    /* ---------- sticky nav shadow ---------- */
    function initStickyNav() {
        var bar = document.querySelector(".nav-bar");
        if (!bar) return;

        var onScroll = function () {
            bar.classList.toggle("is-stuck", window.scrollY > 4);
        };

        onScroll();
        window.addEventListener("scroll", onScroll, { passive: true });
    }

    /* ---------- mobile drawer nav ---------- */
    function initMobileNav() {
        var toggle = document.querySelector(".nav-toggle");
        var nav = document.querySelector(".main-nav");
        var backdrop = document.querySelector(".nav-backdrop");
        var closeBtn = document.querySelector(".nav-close");

        if (!toggle || !nav) return;

        var open = function () {
            nav.classList.add("open");

            if (backdrop) {
                backdrop.classList.add("open");
            }

            toggle.setAttribute("aria-expanded", "true");
            toggle.setAttribute("aria-label", "Cerrar menú");

            document.body.style.overflow = "hidden";
        };

        var close = function () {
            nav.classList.remove("open");

            if (backdrop) {
                backdrop.classList.remove("open");
            }

            toggle.setAttribute("aria-expanded", "false");
            toggle.setAttribute("aria-label", "Abrir menú");

            document.body.style.overflow = "";
        };

        toggle.addEventListener("click", function () {
            if (nav.classList.contains("open")) {
                close();
            } else {
                open();
            }
        });

        if (backdrop) {
            backdrop.addEventListener("click", close);
        }

        if (closeBtn) {
            closeBtn.addEventListener("click", close);
        }

        nav.querySelectorAll("a").forEach(function (a) {
            a.addEventListener("click", close);
        });

        nav.querySelectorAll("form").forEach(function (form) {
            form.addEventListener("submit", close);
        });

        document.addEventListener("keydown", function (e) {
            if (e.key === "Escape" && nav.classList.contains("open")) {
                close();
            }
        });
    }

    /* ---------- search slide toggle ---------- */
    function initSearch() {
        var trigger = document.querySelector("[data-search-toggle]");
        var bar = document.querySelector(".searchbar");

        if (!trigger || !bar) return;

        var input = bar.querySelector("input");

        trigger.addEventListener("click", function () {
            var isOpen = bar.classList.toggle("open");

            trigger.setAttribute(
                "aria-expanded",
                isOpen ? "true" : "false"
            );

            if (isOpen && input) {
                setTimeout(function () {
                    input.focus();
                }, 260);
            }
        });

        document.addEventListener("keydown", function (e) {
            if (e.key === "Escape" && bar.classList.contains("open")) {
                bar.classList.remove("open");
                trigger.setAttribute("aria-expanded", "false");
            }
        });

        var form = bar.querySelector("form");

        if (form) {
            form.addEventListener("submit", function (e) {
                e.preventDefault();
            });
        }
    }

    /* ---------- live ticker: clone items for a seamless loop ---------- */
    function initTicker() {
        var track = document.querySelector(".ticker-track");

        if (!track) return;

        var items = Array.prototype.slice.call(track.children);

        items.forEach(function (node) {
            var clone = node.cloneNode(true);

            clone.setAttribute("aria-hidden", "true");
            track.appendChild(clone);
        });
    }

    /* ---------- newsletter validation ---------- */
    function initNewsletter() {
        var form = document.querySelector(".news-form");

        if (!form) return;

        var input = form.querySelector(".news-input");
        var msg = form.querySelector(".news-msg");
        var re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

        form.addEventListener("submit", function (e) {
            e.preventDefault();

            if (!input) return;

            var val = input.value.trim();

            if (!re.test(val)) {
                input.classList.add("invalid");

                if (msg) {
                    msg.textContent = "Please enter a valid email address.";
                    msg.className = "news-msg err";
                }

                input.focus();
                return;
            }

            input.classList.remove("invalid");

            if (msg) {
                msg.textContent = "You're subscribed — check your inbox to confirm.";
                msg.className = "news-msg ok";
            }

            form.reset();
        });

        if (input) {
            input.addEventListener("input", function () {
                input.classList.remove("invalid");

                if (msg && msg.classList.contains("err")) {
                    msg.textContent = "";
                    msg.className = "news-msg";
                }
            });
        }
    }

    /* ---------- scroll reveal ---------- */
    function initReveal() {
        var els = document.querySelectorAll("[data-reveal]");

        if (!els.length) return;

        if (
            !("IntersectionObserver" in window) ||
            window.matchMedia("(prefers-reduced-motion: reduce)").matches
        ) {
            els.forEach(function (el) {
                el.classList.add("revealed");
            });

            return;
        }

        var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (en) {
                if (en.isIntersecting) {
                    en.target.classList.add("revealed");
                    io.unobserve(en.target);
                }
            });
        }, {
            threshold: 0.1,
            rootMargin: "0px 0px -6% 0px"
        });

        els.forEach(function (el) {
            io.observe(el);
        });
    }

    /* ---------- reading progress (article page) ---------- */
    function initProgress() {
        var bar = document.querySelector(".reading-progress");
        var article = document.querySelector("[data-article-body]");

        if (!bar || !article) return;

        var update = function () {
            var rect = article.getBoundingClientRect();
            var total = rect.height - window.innerHeight;
            var passed = -rect.top;

            var pct = total > 0
                ? Math.min(100, Math.max(0, (passed / total) * 100))
                : 0;

            bar.style.width = pct + "%";
        };

        update();

        window.addEventListener("scroll", update, { passive: true });
        window.addEventListener("resize", update, { passive: true });
    }

    /* ---------- share buttons ---------- */
    function initShare() {
        var btns = document.querySelectorAll("[data-share]");

        if (!btns.length) return;

        btns.forEach(function (btn) {
            btn.addEventListener("click", function () {
                var type = btn.getAttribute("data-share");
                var url = window.location.href;
                var title = document.title;

                if (type === "copy") {
                    if (navigator.clipboard) {
                        navigator.clipboard.writeText(url).then(function () {
                            flash(btn);
                        });
                    }

                    return;
                }

                if (type === "native" && navigator.share) {
                    navigator.share({
                        title: title,
                        url: url
                    }).catch(function () {});

                    return;
                }

                var map = {
                    x: "https://twitter.com/intent/tweet?url=" +
                        encodeURIComponent(url) +
                        "&text=" + encodeURIComponent(title),

                    facebook: "https://www.facebook.com/sharer/sharer.php?u=" +
                        encodeURIComponent(url),

                    linkedin: "https://www.linkedin.com/sharing/share-offsite/?url=" +
                        encodeURIComponent(url)
                };

                if (map[type]) {
                    window.open(
                        map[type],
                        "_blank",
                        "noopener,width=600,height=520"
                    );
                }
            });
        });
    }

    function flash(btn) {
        btn.classList.add("flashed");

        setTimeout(function () {
            btn.classList.remove("flashed");
        }, 1400);
    }

    /* ---------- smooth in-page anchors ---------- */
    function initSmoothScroll() {
        var links = document.querySelectorAll(
            'a[href^="#"]:not([href="#"])'
        );

        if (!links.length) return;

        var reduce = window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches;

        links.forEach(function (link) {
            link.addEventListener("click", function (e) {
                var id = link.getAttribute("href");

                if (id.length < 2) return;

                var target = document.querySelector(id);

                if (!target) return;

                e.preventDefault();

                target.scrollIntoView({
                    behavior: reduce ? "auto" : "smooth",
                    block: "start"
                });
            });
        });
    }

    /* ---------- boot ---------- */
    function boot() {
        initStickyNav();
        initMobileNav();
        initSearch();
        initTicker();
        initNewsletter();
        initReveal();
        initProgress();
        initShare();
        initSmoothScroll();
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", boot);
    } else {
        boot();
    }

})();