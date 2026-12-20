// Reader features of the website (site/build.sh copies this file into
// javascripts/):
// - Reading progress: a "Mark as read" button at the end of each page. Read
//   pages get a check mark in the navigation. The marks stay in this browser
//   (localStorage), with no account, and a page read in one language counts
//   in the other too.
// - A reading progress bar at the top of the window.
// - Long titles in the left navigation, cut to two lines, show in full on
//   hover.
// - Printing: collapsed sections (<details>) open before printing.
(function () {
  var KEY = "cs329z-read";
  var zh = document.documentElement.lang === "zh-TW";
  var TEXT = zh
    ? { mark: "標為已讀", read: "已讀", undo: "取消已讀標記" }
    : { mark: "Mark as read", read: "Read", undo: "Mark as unread" };

  function load() {
    try {
      return JSON.parse(localStorage.getItem(KEY)) || {};
    } catch (e) {
      return {};
    }
  }

  function save(read) {
    try {
      localStorage.setItem(KEY, JSON.stringify(read));
    } catch (e) {
      /* storage is off or full: the marks just do not persist */
    }
  }

  // A page's key: its path from the site's root, without the language.
  function pageKey(url) {
    var root = typeof __md_scope !== "undefined" ? __md_scope : new URL("/", location.href);
    var path = new URL(url, location.href).pathname;
    if (path.indexOf(root.pathname) !== 0) return null;
    path = path.slice(root.pathname.length).replace(/^zh-TW\//, "").replace(/index\.html$/, "");
    return path || null; // the home page has no mark
  }

  function markNavigation(read) {
    document.querySelectorAll(".md-sidebar--primary a.md-nav__link[href]").forEach(function (link) {
      var key = pageKey(link.getAttribute("href"));
      link.classList.toggle("is-read", !!(key && read[key]));
    });
  }

  function addButton(read) {
    var article = document.querySelector("article.md-content__inner");
    var key = pageKey(location.href);
    if (!article || !key || document.querySelector(".not-found")) return; // not on the 404 page
    var button = document.createElement("button");
    button.type = "button";
    button.className = "md-button read-toggle";
    function render() {
      var isRead = !!read[key];
      button.setAttribute("aria-pressed", String(isRead));
      button.textContent = isRead ? "✓ " + TEXT.read : TEXT.mark;
      button.title = isRead ? TEXT.undo : TEXT.mark;
    }
    button.addEventListener("click", function () {
      read = load();
      if (read[key]) delete read[key];
      else read[key] = new Date().toISOString().slice(0, 10);
      save(read);
      render();
      markNavigation(read);
    });
    render();
    var footer = document.createElement("div");
    footer.className = "read-footer";
    footer.appendChild(button);
    article.appendChild(footer);
  }

  // A thin bar at the top of the window shows how far down the page the
  // reader is.
  function addProgressBar() {
    if (!document.querySelector("article.md-content__inner h1") || !pageKey(location.href)) return;
    var bar = document.createElement("div");
    bar.className = "reading-progress";
    bar.setAttribute("aria-hidden", "true");
    document.body.appendChild(bar);
    var pending = false;
    function update() {
      pending = false;
      var max = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.transform = "scaleX(" + (max > 0 ? Math.min(1, window.scrollY / max) : 0) + ")";
    }
    function schedule() {
      if (!pending) {
        pending = true;
        requestAnimationFrame(update);
      }
    }
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    update();
  }

  // The left navigation cuts long titles to two lines (extra.css): those
  // links get their full title as a tooltip.
  function titleClampedLinks() {
    document.querySelectorAll(".md-sidebar--primary .md-nav__link .md-ellipsis").forEach(function (span) {
      var link = span.closest(".md-nav__link");
      if (link && !link.title && span.scrollHeight > span.clientHeight + 1) {
        link.title = span.textContent.trim();
      }
    });
  }

  function init() {
    titleClampedLinks();
    var read = load();
    addButton(read);
    markNavigation(read);
    addProgressBar();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();

  // Another tab marked a page: show it here too.
  window.addEventListener("storage", function (event) {
    if (event.key === KEY) markNavigation(load());
  });

  window.addEventListener("beforeprint", function () {
    document.querySelectorAll("details:not([open])").forEach(function (d) {
      d.setAttribute("open", "");
      d.dataset.printOpened = "";
    });
  });
  window.addEventListener("afterprint", function () {
    document.querySelectorAll("details[data-print-opened]").forEach(function (d) {
      d.removeAttribute("open");
      delete d.dataset.printOpened;
    });
  });
})();
