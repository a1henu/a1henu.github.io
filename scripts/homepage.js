// Keep the active section in step with the sticky navigation.
const nav = document.querySelector("#sections");
const sections = Array.from(nav.querySelectorAll('a[href^="#"]'), link => ({
    link, section: document.querySelector(link.hash)
})).filter(item => item.section);
const bar = document.querySelector(".topbar");
const menu = document.querySelector("#menu");

function toggleMenu(open) {
    menu.setAttribute("aria-expanded", String(open));
    nav.classList.toggle("open", open);
}

menu.addEventListener("click", () => {
    toggleMenu(!nav.classList.contains("open"));
    if (nav.classList.contains("open")) sections[0].link.focus();
});

document.addEventListener("click", event => {
    if (nav.classList.contains("open") && !menu.contains(event.target)) toggleMenu(false);
});
document.addEventListener("keydown", event => {
    if (event.key === "Escape" && nav.classList.contains("open")) {
        toggleMenu(false);
        menu.focus();
    }
});
document.addEventListener("focusin", event => {
    if (nav.classList.contains("open") && !bar.contains(event.target)) toggleMenu(false);
});

let activeLink = nav.querySelector("[aria-current]");
function highlightSection() {
    const threshold = bar.offsetHeight;
    const atBottom = Math.ceil(scrollY + innerHeight) >= document.documentElement.scrollHeight - 1;
    // Education and Contact can share a scroll position at the end of the page.
    const current = atBottom
        ? sections.find(item => item.link.hash === location.hash &&
            item.section.getBoundingClientRect().top >= threshold - 2) || sections.at(-1)
        : sections.findLast(item => item.section.getBoundingClientRect().top <= threshold + 48) || sections[0];
    if (current.link === activeLink) return;
    activeLink.removeAttribute("aria-current");
    activeLink = current.link;
    activeLink.setAttribute("aria-current", "location");
}

window.addEventListener("hashchange", highlightSection);
window.addEventListener("scroll", highlightSection, { passive: true });
window.addEventListener("resize", highlightSection);
highlightSection();

// The two prints double as a switch, including on touch screens.
const front = document.querySelector(".portrait img");
const back = document.querySelector(".back img");
const count = document.querySelector(".photo-controls b");
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");
function switchPortrait() {
    [front.src, back.src] = [back.src, front.src];
    [front.alt, back.alt] = [back.alt, front.alt];
    count.textContent = count.textContent === "01" ? "02" : "01";
    if (!reduceMotion.matches) {
        front.animate([{ opacity: 0.45 }, { opacity: 1 }], { duration: 280 });
    }
}
document.querySelectorAll(".photos button").forEach(button => {
    button.addEventListener("click", switchPortrait);
});

const papers = document.querySelector(".papers");
const views = document.querySelectorAll(".views button");
views.forEach((view, index) => {
    view.addEventListener("click", () => {
        papers.classList.toggle("grid", index === 1);
        views.forEach(button => button.setAttribute("aria-pressed", String(button === view)));
    });
});

// Both publication figures stay accessible on devices without hover.
const viewer = document.querySelector("#viewer");
const title = viewer.querySelector("h3");
const figure = viewer.querySelector("img");
const scrollArea = viewer.querySelector(".figure-scroll");
const zoom = scrollArea.querySelector("button");
const caption = viewer.querySelector("span");
const [closeViewer, previous, next] = viewer.querySelectorAll(".viewer-bar button");
let figures;
let position;

function showFigure(index) {
    position = (index + figures.length) % figures.length;
    zoom.setAttribute("aria-pressed", "false");
    scrollArea.scrollTo(0, 0);
    figure.src = figures[position].src;
    figure.alt = figures[position].alt || title.textContent + " method diagram";
    caption.textContent = position === 0 ? "1 / 2   ·   Teaser" : "2 / 2   ·   Method";
}

zoom.addEventListener("click", event => {
    const enlarge = zoom.getAttribute("aria-pressed") === "false";
    const bounds = figure.getBoundingClientRect();
    const x = event.detail ? (event.clientX - bounds.left) / bounds.width : .5;
    const y = event.detail ? (event.clientY - bounds.top) / bounds.height : .5;
    zoom.setAttribute("aria-pressed", String(enlarge));
    scrollArea.scrollTo(
        enlarge ? x * figure.width - scrollArea.clientWidth / 2 : 0,
        enlarge ? y * figure.height - scrollArea.clientHeight / 2 : 0
    );
});

document.querySelectorAll(".publication-teaser").forEach(button => {
    const paper = button.closest("article").querySelector("h3").textContent.trim().split(":")[0];
    button.setAttribute("aria-label", "Enlarge " + paper + " figures");
    button.addEventListener("click", () => {
        figures = button.querySelectorAll("img");
        title.textContent = paper;
        showFigure(Number(getComputedStyle(figures[1]).opacity) > 0.5 ? 1 : 0);
        viewer.showModal();
    });
});
previous.addEventListener("click", () => showFigure(position - 1));
next.addEventListener("click", () => showFigure(position + 1));
closeViewer.addEventListener("click", () => viewer.close());
viewer.addEventListener("keydown", event => {
    if (event.key === "ArrowLeft") showFigure(position - 1);
    if (event.key === "ArrowRight") showFigure(position + 1);
});
viewer.addEventListener("click", event => {
    if (event.target === viewer) viewer.close();
});
