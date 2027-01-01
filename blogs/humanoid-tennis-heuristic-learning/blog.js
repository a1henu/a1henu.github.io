/* Interactive controls for the Humanoid Tennis Heuristic Learning blog post:
   - EN / 中文 instant switcher (?lang=zh / ?lang=en + localStorage)
   - Click-to-zoom lightbox on every figure
   - Live syntax-highlighted Code Explorer for all 3 open-source policies
   - Mobile navigation menu */
(function () {
    // 0. Reading progress bar
    var progressBar = document.getElementById("read-progress");
    if (progressBar) {
        function updateProgress() {
            var doc = document.documentElement;
            var max = doc.scrollHeight - window.innerHeight;
            var pct = max > 0 ? Math.min(100, Math.max(0, (window.scrollY / max) * 100)) : 0;
            progressBar.style.width = pct.toFixed(2) + "%";
        }
        window.addEventListener("scroll", updateProgress, { passive: true });
        window.addEventListener("resize", updateProgress);
        updateProgress();
    }

    // 0b. Sticky side TOC scrollspy
    var tocLinks = Array.from(document.querySelectorAll(".toc-list a[href^='#']"));
    if (tocLinks.length > 0) {
        var tocPairs = tocLinks.map(function (a) {
            return { link: a, sec: document.querySelector(a.getAttribute("href")) };
        }).filter(function (x) { return x.sec; });

        function updateToc() {
            var offset = (document.querySelector(".topbar") ? document.querySelector(".topbar").offsetHeight : 76) + 96;
            var atBottom = Math.ceil(window.scrollY + window.innerHeight) >= document.documentElement.scrollHeight - 4;
            var current = tocPairs[0];
            if (atBottom) {
                current = tocPairs[tocPairs.length - 1];
            } else {
                for (var i = 0; i < tocPairs.length; i++) {
                    if (tocPairs[i].sec.getBoundingClientRect().top <= offset) {
                        current = tocPairs[i];
                    }
                }
            }
            tocPairs.forEach(function (item) {
                item.link.classList.toggle("is-active", item === current);
            });
        }
        window.addEventListener("scroll", updateToc, { passive: true });
        window.addEventListener("resize", updateToc);
        updateToc();
    }

    // 1. Mobile nav menu
    var nav = document.getElementById("sections");
    var menu = document.getElementById("menu");
    var bar = document.querySelector(".topbar");
    if (nav && menu) {
        function toggleMenu(open) {
            menu.setAttribute("aria-expanded", String(open));
            nav.classList.toggle("open", open);
        }
        menu.addEventListener("click", function () { toggleMenu(!nav.classList.contains("open")); });
        document.addEventListener("click", function (e) { if (nav.classList.contains("open") && !menu.contains(e.target)) toggleMenu(false); });
        document.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("open")) { toggleMenu(false); menu.focus(); } });
        document.addEventListener("focusin", function (e) { if (nav.classList.contains("open") && !bar.contains(e.target)) toggleMenu(false); });
    }

    // 2. Bilingual EN / 中文 toggle
    var root = document.documentElement;
    var langButtons = document.querySelectorAll(".lang-switch button[data-set-lang]");
    var TITLES = {
        en: "Evolving a 34.9 KB Humanoid Tennis Controller Without Neural Networks | Chenxu Bai",
        zh: "不用神经网络，用 GPT 6.3 Astra 进化出 34.9 KB 人形网球控制器 | 白晨旭"
    };

    function applyLang(lang, persist) {
        var norm = lang === "zh" ? "zh" : "en";
        root.setAttribute("data-lang", norm);
        root.setAttribute("lang", norm === "zh" ? "zh-Hans" : "en");
        document.title = TITLES[norm];
        langButtons.forEach(function (btn) {
            btn.setAttribute("aria-pressed", String(btn.getAttribute("data-set-lang") === norm));
        });
        if (window.BlogFigures && typeof window.BlogFigures.setLang === "function") {
            window.BlogFigures.setLang(norm);
        }
        if (persist) {
            try { localStorage.setItem("blog_lang", norm); } catch (e) {}
            try {
                var url = new URL(location.href);
                if (norm === "zh") url.searchParams.set("lang", "zh");
                else url.searchParams.delete("lang");
                history.replaceState(null, "", url.toString());
            } catch (e) {}
        }
    }

    var params = new URLSearchParams(location.search);
    var initLang = params.get("lang");
    if (initLang !== "zh" && initLang !== "en") {
        try { initLang = localStorage.getItem("blog_lang"); } catch (e) {}
    }
    applyLang(initLang === "zh" ? "zh" : "en", false);

    langButtons.forEach(function (btn) {
        btn.addEventListener("click", function () {
            applyLang(btn.getAttribute("data-set-lang"), true);
        });
    });

    // 3. Lightbox viewer for all figures
    var viewer = document.getElementById("fig-viewer");
    if (viewer) {
        var vTitle = viewer.querySelector("h3");
        var vImg = viewer.querySelector("img");
        var vScroll = viewer.querySelector(".figure-scroll");
        var vZoom = vScroll.querySelector("button");
        var vClose = viewer.querySelector("button[data-close]");

        document.querySelectorAll(".media-frame.zoomable").forEach(function (frame) {
            frame.addEventListener("click", function () {
                var img = frame.querySelector("img");
                if (!img) return;
                vImg.src = img.src;
                vImg.alt = img.alt;
                vTitle.textContent = frame.getAttribute("data-fig-title") || img.alt;
                vZoom.setAttribute("aria-pressed", "false");
                vScroll.scrollTo(0, 0);
                viewer.showModal();
            });
        });

        vZoom.addEventListener("click", function () {
            var next = vZoom.getAttribute("aria-pressed") === "false";
            vZoom.setAttribute("aria-pressed", String(next));
            if (!next) vScroll.scrollTo(0, 0);
        });
        vClose.addEventListener("click", function () { viewer.close(); });
        viewer.addEventListener("click", function (e) { if (e.target === viewer) viewer.close(); });
    }

    // 4. Interactive Syntax-Highlighted Code Explorer
    var POLICIES = {
        compact: {
            file: "code/champion_compact_35kb.py",
            name: "champion_compact_35kb.py",
            meta: "34,928 B (34.9 KB)  ·  1.54 ms/step  ·  62.5% i.i.d. SR (70.8% All-BH)  ·  59-rally Full-DR self-play",
            wrapDefault: false
        },
        precision: {
            file: "code/champion_precision_35kb.py",
            name: "champion_precision_35kb.py",
            meta: "34,882 B (34.9 KB)  ·  2.11 ms/step  ·  63.5% i.i.d. SR (0.56 m DE)  ·  59-rally Full-DR self-play",
            wrapDefault: false
        },
        readable: {
            file: "code/champion_readable_125kb.py",
            name: "champion_readable_125kb.py",
            meta: "125,309 B (2,112 lines, commented)  ·  4.84 ms/step  ·  63.7% i.i.d. SR (0.58 m DE)  ·  59 rallies",
            wrapDefault: false
        }
    };

    var codeBox = document.getElementById("code-content");
    var codeMeta = document.getElementById("code-meta");
    var codeDownload = document.getElementById("code-download");
    var copyBtn = document.getElementById("code-copy");
    var wrapBtn = document.getElementById("code-wrap");
    var tabBtns = document.querySelectorAll(".code-tabs button[data-policy]");
    var cache = {};
    var currentKey = "compact";
    var wrapped = true;

    var KW = new Set([
        "from", "import", "as", "def", "class", "return", "if", "elif", "else",
        "for", "in", "while", "not", "and", "or", "is", "None", "True", "False",
        "lambda", "continue", "break", "pass", "try", "except", "with", "assert"
    ]);

    function esc(s) {
        return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    }

    function highlightPython(src) {
        var re = /(#[^\n]*|"""[\s\S]*?"""|'''[\s\S]*?'''|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\b(?:0x[0-9a-fA-F]+|\d+(?:\.\d*)?(?:e[+-]?\d+)?j?|\.\d+(?:e[+-]?\d+)?j?)\b|\b[A-Za-z_][A-Za-z0-9_]*\b)/g;
        var out = [];
        var last = 0;
        var prevWord = "";
        var m;
        while ((m = re.exec(src)) !== null) {
            if (m.index > last) out.push(esc(src.slice(last, m.index)));
            var tok = m[0];
            var ch = tok.charAt(0);
            if (ch === "#") {
                out.push('<span class="tok-com">' + esc(tok) + "</span>");
            } else if (ch === '"' || ch === "'") {
                if (tok.indexOf("\n") !== -1) {
                    out.push(tok.split("\n").map(function (part) {
                        return '<span class="tok-str">' + esc(part) + "</span>";
                    }).join("\n"));
                } else {
                    out.push('<span class="tok-str">' + esc(tok) + "</span>");
                }
            } else if ((ch >= "0" && ch <= "9") || ch === ".") {
                out.push('<span class="tok-num">' + esc(tok) + "</span>");
            } else if (KW.has(tok)) {
                out.push('<span class="tok-kw">' + tok + "</span>");
                prevWord = tok;
            } else if (prevWord === "def" || prevWord === "class") {
                out.push('<span class="tok-def">' + esc(tok) + "</span>");
                prevWord = "";
            } else {
                out.push(esc(tok));
                prevWord = "";
            }
            last = re.lastIndex;
        }
        if (last < src.length) out.push(esc(src.slice(last)));
        var lines = out.join("").split("\n");
        if (lines.length > 1 && lines[lines.length - 1] === "") lines.pop();
        return lines.map(function (ln, idx) {
            return '<span class="code-row"><span class="code-ln" aria-hidden="true">' + (idx + 1) + '</span><span class="code-src">' + (ln || " ") + "</span></span>";
        }).join("");
    }

    function setWrap(val) {
        wrapped = val;
        if (codeBox) codeBox.classList.toggle("unwrapped", !wrapped);
        if (wrapBtn) wrapBtn.textContent = wrapped ? "Wrap: ON" : "Wrap: OFF";
    }

    function loadPolicy(key) {
        var info = POLICIES[key];
        if (!info || !codeBox) return;
        currentKey = key;
        tabBtns.forEach(function (b) {
            b.setAttribute("aria-pressed", String(b.getAttribute("data-policy") === key));
        });
        codeMeta.textContent = info.meta;
        codeDownload.href = info.file;
        codeDownload.setAttribute("download", info.name);
        setWrap(info.wrapDefault);

        if (cache[key]) {
            codeBox.innerHTML = cache[key].html;
            codeBox.scrollTop = 0;
            return;
        }
        codeBox.textContent = "Loading " + info.name + "...";
        fetch(info.file)
            .then(function (r) {
                if (!r.ok) throw new Error("HTTP " + r.status);
                return r.text();
            })
            .then(function (txt) {
                var html = highlightPython(txt);
                cache[key] = { text: txt, html: html };
                if (currentKey === key) {
                    codeBox.innerHTML = html;
                    codeBox.scrollTop = 0;
                }
            })
            .catch(function () {
                codeBox.textContent = "Open via HTTP/HTTPS (or click Download) to view " + info.name + ".";
            });
    }

    tabBtns.forEach(function (b) {
        b.addEventListener("click", function () { loadPolicy(b.getAttribute("data-policy")); });
    });

    if (wrapBtn) {
        wrapBtn.addEventListener("click", function () { setWrap(!wrapped); });
    }

    if (copyBtn) {
        copyBtn.addEventListener("click", function () {
            var item = cache[currentKey];
            if (!item || !navigator.clipboard) return;
            navigator.clipboard.writeText(item.text).then(function () {
                var orig = copyBtn.textContent;
                copyBtn.textContent = "Copied!";
                setTimeout(function () { copyBtn.textContent = orig; }, 1600);
            });
        });
    }

    loadPolicy("compact");
})();
