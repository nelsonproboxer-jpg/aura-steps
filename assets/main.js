/* ============================================================
   AURA STEPS — shared site logic (header, cart, pages)
   ============================================================ */

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
/* ---------- Currency (prices authored in USD, shown in the shopper's currency) ---------- */
let FX = Object.assign({ USD: 1 }, typeof FX_FALLBACK !== "undefined" ? FX_FALLBACK : {});
/* Hydrate cached rates synchronously so the first render already uses real rates. */
try {
  const _fx = JSON.parse(localStorage.getItem("aura-fx") || "null");
  if (_fx && _fx.rates) FX = Object.assign(FX, _fx.rates);
  else if (_fx && _fx.gbp) FX.GBP = _fx.gbp; // migrate old cache shape
} catch (e) { /* ignore */ }

/* The shopper's chosen country (header/checkout) drives the display currency. */
function getCountryCode() {
  const c = localStorage.getItem("aura-country");
  if (c && typeof COUNTRY_BY_CODE !== "undefined" && COUNTRY_BY_CODE[c]) return c;
  return "US";
}
function getCurrency() {
  const cc = getCountryCode();
  const cur = (typeof COUNTRY_BY_CODE !== "undefined" && COUNTRY_BY_CODE[cc] && COUNTRY_BY_CODE[cc].cur) || "USD";
  return FX[cur] ? cur : "USD"; // only use a currency we can actually convert
}
function setCountry(cc) {
  if (typeof COUNTRY_BY_CODE === "undefined" || !COUNTRY_BY_CODE[cc]) return;
  localStorage.setItem("aura-country", cc);
  refreshPrices();
  const badge = $("#currencyBadge");
  if (badge) badge.textContent = getCurrency();
  const sel = $("#countrySelect");
  if (sel && sel.value !== cc) sel.value = cc;
}
function money(usd) {
  const code = getCurrency();
  const val = Math.round(Number(usd) * (FX[code] || 1));
  try {
    return new Intl.NumberFormat(undefined, { style: "currency", currency: code, currencyDisplay: "narrowSymbol", maximumFractionDigits: 0 }).format(val);
  } catch (e) {
    return "$" + val.toLocaleString("en-US");
  }
}
/* ---------- Sale ----------
   Prices in PRODUCTS are the full list price. Everything the shopper is
   actually charged runs through unitUsd(), so the discount applies once, in
   one place, and lapses on its own once SALE.ends passes. */
function saleActive() {
  if (typeof SALE === "undefined" || !SALE.active) return false;
  const ends = new Date(SALE.ends).getTime();
  return !isNaN(ends) && Date.now() < ends;
}
/* The price actually charged for a list price. */
function unitUsd(listUsd) {
  return saleActive() ? Math.round(Number(listUsd) * (1 - SALE.percent / 100)) : Number(listUsd);
}
/* Was/now markup for a product's price. Both halves carry data-usd so they
   re-format themselves when the shopper's currency changes. */
function priceHTML(listUsd) {
  if (!saleActive()) return `<span data-usd="${listUsd}">${money(listUsd)}</span>`;
  const net = unitUsd(listUsd);
  return `<s class="price-was" data-usd="${listUsd}">${money(listUsd)}</s>` +
         `<span class="price-now" data-usd="${net}">${money(net)}</span>`;
}

/* Tag an element with its USD value so it can be re-formatted on switch */
function setPrice(el, usd) {
  if (!el) return;
  el.dataset.usd = usd;
  el.textContent = money(usd);
}
function refreshPrices() {
  $$("[data-usd]").forEach((el) => { el.textContent = money(parseFloat(el.dataset.usd)); });
}
async function loadFx() {
  try {
    const cached = JSON.parse(localStorage.getItem("aura-fx") || "null");
    if (cached && cached.rates && Date.now() - cached.t < 12 * 3600 * 1000) { FX = Object.assign(FX, cached.rates); return; }
    const res = await fetch("https://open.er-api.com/v6/latest/USD");
    if (!res.ok) return;
    const d = await res.json();
    if (d && d.rates) {
      FX = Object.assign(FX, d.rates);
      localStorage.setItem("aura-fx", JSON.stringify({ t: Date.now(), rates: d.rates }));
      refreshPrices();
    }
  } catch (e) { /* keep the fallback rates */ }
}

/* Auto-detect the shopper's country from their IP on first visit, so prices
   show in their local currency with no picker needed. Only runs when no
   country is set yet — an explicit choice (made at checkout) is never
   overridden by this, and it only ever runs once per browser. */
async function detectCountryByIp() {
  if (localStorage.getItem("aura-country")) return;
  try {
    const res = await fetch("https://ipwho.is/");
    if (!res.ok) return;
    const d = await res.json();
    const cc = d && d.country_code;
    if (cc && typeof COUNTRY_BY_CODE !== "undefined" && COUNTRY_BY_CODE[cc]) setCountry(cc);
  } catch (e) { /* keep the USD default */ }
}
const escapeHtml = (s) =>
  String(s == null ? "" : s).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const productById = (id) => PRODUCTS.find((p) => p.id === id);
/* A product's gallery: the `images` array when present, else the single `image`. */
const productImages = (p) => (Array.isArray(p.images) && p.images.length ? p.images : [p.image]);
const isSoldOut = (p) => !!(p && p.soldOut);
// A sold-out piece always reads "Sold out", whatever badge the catalog gives it.
const badgeFor = (p) => (isSoldOut(p) ? "Sold out" : p.badge || "");
const badgeHTML = (p) => {
  const text = badgeFor(p);
  return text ? `<span class="product-badge${isSoldOut(p) ? " badge-sold-out" : ""}">${text}</span>` : "";
};
const cartHasSoldOut = (cart) => cart.some((i) => isSoldOut(productById(i.id)));
const productImage = (p, eager = false) =>
  `<img src="${p.image}" alt="${p.name} — ${p.style}" ${eager ? "" : 'loading="lazy"'} />`;

/* ---------- Icons (inline SVG) ---------- */

const ICONS = {
  bag: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" width="21" height="21"><path d="M6 7h12l1.2 13a1 1 0 0 1-1 1.1H5.8a1 1 0 0 1-1-1.1L6 7Z"/><path d="M9 9V6a3 3 0 0 1 6 0v3"/></svg>',
  menu: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="22" height="22"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
  arrow: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="15" height="15"><path d="M5 12h14m-6-6 6 6-6 6"/></svg>',
  sparkle: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" width="16" height="16"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3ZM19 16l.9 2.1L22 19l-2.1.9L19 22l-.9-2.1L16 19l2.1-.9L19 16Z"/></svg>',
  gem: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" width="20" height="20"><path d="M6 3h12l4 6-10 12L2 9l4-6Z"/><path d="M2 9h20M9 3l3 6 3-6M12 21 9 9M12 21l3-12"/></svg>',
  truck: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" width="20" height="20"><path d="M1 5h14v11H1zM15 9h4l4 4v3h-8z"/><circle cx="6" cy="18.5" r="1.8"/><circle cx="18" cy="18.5" r="1.8"/></svg>',
  refresh: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" width="20" height="20"><path d="M3 12a9 9 0 0 1 15.5-6.2L21 8M21 3v5h-5M21 12a9 9 0 0 1-15.5 6.2L3 16M3 21v-5h5"/></svg>',
  ruler: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" width="20" height="20"><path d="m2 15 13-13 7 7-13 13-7-7Z"/><path d="m6.5 10.5 2 2M10 7l2 2M13.5 3.5l2 2"/></svg>',
  search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="17" height="17"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
  check: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" width="26" height="26"><path d="m4.5 12.5 5 5 10-11"/></svg>',
};

/* ---------- Header & footer ---------- */

function renderChrome(active) {
  const header = $("#siteHeader");
  // Scrolling sale banner, sits above the sticky header so it scrolls away.
  if (header && saleActive() && !$(".sale-bar")) {
    // The threshold carries data-usd so it converts with the shopper's currency.
    const shipBit = typeof FREE_SHIPPING_OVER !== "undefined"
      ? ` · free shipping over <span data-usd="${FREE_SHIPPING_OVER}">${money(FREE_SHIPPING_OVER)}</span>`
      : "";
    const msg = `${escapeHtml(SALE.headline)}${shipBit} · ${escapeHtml(SALE.endsLabel)}`;
    const run = Array.from({ length: 6 }, () => `<span>${msg}</span>`).join("");
    const bar = document.createElement("div");
    bar.className = "sale-bar";
    bar.setAttribute("role", "status");
    bar.innerHTML = `<div class="sale-track">${run}${run}</div>`;
    header.parentNode.insertBefore(bar, header);
  }
  if (header) {
    header.innerHTML = `
    <div class="nav-inner">
      <a class="brand" href="index.html" aria-label="Aura Steps — home">
        <img class="brand-logo" src="images/logo.png" alt="Aura Steps" />
      </a>
      <nav class="nav-links" id="navLinks">
        ${[
          ["index.html", "Home"],
          ["shop.html", "Shop"],
          ["size-guide.html", "Size Guide"],
          ["about.html", "About"],
          ["contact.html", "Contact"],
        ].map(([href, label]) =>
          `<a href="${href}" class="${active === href ? "active" : ""}">${label}</a>`
        ).join("")}
      </nav>
      <div class="nav-actions">
        <a class="icon-btn bag-btn" href="cart.html" aria-label="Shopping bag">
          ${ICONS.bag}<span class="cart-count" id="cartCount">0</span>
        </a>
        <button class="icon-btn menu-btn" id="menuBtn" aria-label="Menu">${ICONS.menu}</button>
      </div>
    </div>`;
    $("#menuBtn").addEventListener("click", () => $("#navLinks").classList.toggle("open"));
  }

  const footer = $("#siteFooter");
  if (footer) {
    footer.innerHTML = `
    <div class="footer-inner">
      <div class="footer-brand">
        <img class="brand-logo footer-logo" src="images/logo.png" alt="Aura Steps" />
        <small>Walk in your own aura.</small>
      </div>
      <div class="footer-col">
        <h5>Shop</h5>
        <a href="shop.html?cat=heels">Heels</a>
        <a href="shop.html?cat=flats">Flats</a>
        <a href="shop.html?cat=boots">Boots</a>
      </div>
      <div class="footer-col">
        <h5>Help</h5>
        <a href="size-guide.html">Size Guide</a>
        <a href="contact.html">Contact</a>
        <a href="about.html">Our Story</a>
      </div>
      <div class="footer-col">
        <h5>Legal</h5>
        <a href="shipping.html">Shipping</a>
        <a href="returns.html">Returns &amp; Refunds</a>
        <a href="privacy.html">Privacy</a>
        <a href="terms.html">Terms</a>
      </div>
      <div class="footer-col">
        <h5>Contact</h5>
        <a href="mailto:${SUPPORT_EMAIL}">${SUPPORT_EMAIL}</a>
        <a href="tel:${SUPPORT_PHONE.replace(/[^+\\d]/g, "")}">${SUPPORT_PHONE}</a>
        <span class="footer-addr">${SUPPORT_ADDRESS}</span>
      </div>
    </div>
    <p class="footer-note">© 2026 Aura Steps · Walk in your own aura.</p>
    <p class="footer-legal">Aura Steps is an independent retailer. We are not affiliated with, endorsed by or sponsored by any third-party brand, and all trademarks are the property of their respective owners. See our <a href="terms.html">Terms</a>.</p>`;
  }
}

/* ---------- Cart ---------- */

function getCart() {
  let cart = JSON.parse(localStorage.getItem("aura-cart") || "[]");
  // keep only items with an existing product and a valid US size
  return cart.filter((i) => productById(i.id) && SIZE_CHART.some((r) => r.us == i.size));
}
function saveCart(cart) {
  localStorage.setItem("aura-cart", JSON.stringify(cart));
  updateCartBadge();
}
function updateCartBadge() {
  const el = $("#cartCount");
  if (el) el.textContent = getCart().reduce((s, i) => s + i.qty, 0);
}
function addToCart(id, size, qty = 1) {
  if (isSoldOut(productById(id))) return false;
  const cart = getCart();
  const key = id + "-" + size;
  const existing = cart.find((i) => i.key === key);
  if (existing) existing.qty += qty;
  else cart.push({ key, id, size, qty });
  saveCart(cart);
  var _p = productById(id);
  if (_p) pxTrack("add", unitUsd(_p.price) * qty, [{ id: _p.id, name: _p.name, usd: unitUsd(_p.price), qty: qty }]);
  return true;
}
function cartSubtotal(cart) {
  return cart.reduce((s, i) => s + unitUsd(productById(i.id).price) * i.qty, 0);
}

/* ---------- Toast ---------- */

let toastTimer;
function toast(msg) {
  let t = $("#toast");
  if (!t) {
    t = document.createElement("div");
    t.id = "toast";
    t.className = "toast";
    document.body.appendChild(t);
  }
  t.textContent = msg;
  t.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (t.hidden = true), 2600);
}

/* ---------- Reveal animations ---------- */

function initReveals() {
  const io = new IntersectionObserver(
    (entries) => entries.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
    }),
    { threshold: 0.12 }
  );
  $$(".reveal").forEach((el) => io.observe(el));
}

/* ---------- Product cards ---------- */

function productCardHTML(p) {
  return `
  <a class="product-card reveal${isSoldOut(p) ? " is-sold-out" : ""}" href="product.html?id=${p.id}">
    <div class="product-card-image">
      ${badgeHTML(p)}
      ${productImage(p)}
    </div>
    <div class="product-card-body">
      <p class="product-style">${p.style}</p>
      <h3>${p.name}</h3>
      <p class="product-price">${priceHTML(p.price)}</p>
    </div>
  </a>`;
}

function sizeTableHTML(compact = false) {
  return `
  <table class="size-table ${compact ? "compact" : ""}">
    <thead><tr><th>US</th><th>EU</th><th>UK</th><th>Foot length (cm)</th></tr></thead>
    <tbody>${SIZE_CHART.map(
      (r) => `<tr><td>${r.us}</td><td>${r.eu}</td><td>${r.uk}</td><td>${r.cm}</td></tr>`
    ).join("")}</tbody>
  </table>`;
}

/* ---------- Page: home ---------- */

function initHome() {
  const featured = PRODUCTS.filter((p) => p.featured).slice(0, 4);
  $("#featuredGrid").innerHTML = featured.map(productCardHTML).join("");
  const arrivals = PRODUCTS.filter((p) => p.isNew).slice(0, 4);
  $("#arrivalsGrid").innerHTML = arrivals.map(productCardHTML).join("");
  $("#stylesCount").dataset.target = PRODUCTS.length;

  // animated counters
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      io.unobserve(e.target);
      const el = e.target;
      const target = parseInt(el.dataset.target, 10);
      let frame = 0;
      const steps = 40;
      const timer = setInterval(() => {
        frame += 1;
        el.textContent = Math.round((target * frame) / steps).toLocaleString("en-US") + (el.dataset.suffix || "");
        if (frame >= steps) clearInterval(timer);
      }, 28);
    });
  }, { threshold: 0.5 });
  $$(".counter").forEach((el) => io.observe(el));
}

/* ---------- Page: shop ---------- */

function initShop() {
  const params = new URLSearchParams(location.search);
  let cat = params.get("cat") || "all";
  let query = "";
  let sort = "featured";

  const grid = $("#shopGrid");
  const count = $("#shopCount");

  function render() {
    let list = PRODUCTS.filter((p) => cat === "all" || p.category === cat);
    if (query) {
      const q = query.toLowerCase();
      list = list.filter((p) =>
        (p.name + " " + p.style + " " + p.category).toLowerCase().includes(q));
    }
    if (sort === "price-asc") list = [...list].sort((a, b) => a.price - b.price);
    else if (sort === "price-desc") list = [...list].sort((a, b) => b.price - a.price);
    else if (sort === "name") list = [...list].sort((a, b) => a.name.localeCompare(b.name));
    else list = [...list].sort((a, b) => (b.badge ? 1 : 0) - (a.badge ? 1 : 0));

    grid.innerHTML = list.length
      ? list.map(productCardHTML).join("")
      : `<p class="empty-note">No pieces match “${query}”. Try another search.</p>`;
    count.textContent = `${list.length} ${list.length === 1 ? "piece" : "pieces"}`;
    $$(".reveal", grid).forEach((el) => el.classList.add("in"));
  }

  $$(".filter-chip").forEach((chip) => {
    if (chip.dataset.filter === cat) {
      $$(".filter-chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
    }
    chip.addEventListener("click", () => {
      $$(".filter-chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      cat = chip.dataset.filter;
      render();
    });
  });
  $("#shopSearch").addEventListener("input", (e) => { query = e.target.value.trim(); render(); });
  $("#shopSort").addEventListener("change", (e) => { sort = e.target.value; render(); });
  render();
}

/* ---------- Page: product ---------- */

function initProduct() {
  const id = new URLSearchParams(location.search).get("id");
  const p = productById(id) || PRODUCTS[0];
  document.title = `${p.name} — ${p.style} | Aura Steps`;

  $("#pdBreadcrumb").innerHTML =
    `<a href="index.html">Home</a> / <a href="shop.html">Shop</a> / <a href="shop.html?cat=${p.category}">${p.category[0].toUpperCase() + p.category.slice(1)}</a> / <span>${p.name}</span>`;
  // ---- Gallery: main shot plus a thumbnail strip when there's more than one ----
  const shots = productImages(p);
  const pdImage = $("#pdImage");
  const pdThumbs = $("#pdThumbs");
  let shot = 0;

  function paintShot() {
    pdImage.innerHTML =
      badgeHTML(p) +
      `<img src="${shots[shot]}" alt="${escapeHtml(p.name)} — ${escapeHtml(p.style)}, view ${shot + 1} of ${shots.length}" />`;
    $$(".pd-thumb", pdThumbs).forEach((b, i) => {
      b.classList.toggle("active", i === shot);
      b.setAttribute("aria-current", i === shot ? "true" : "false");
    });
  }
  function showShot(i) { shot = (i + shots.length) % shots.length; paintShot(); }

  if (shots.length > 1) {
    pdThumbs.hidden = false;
    pdThumbs.innerHTML = shots.map((src, i) =>
      `<button type="button" class="pd-thumb" data-i="${i}" aria-label="View ${i + 1} of ${shots.length}"><img src="${src}" alt="" loading="lazy" /></button>`
    ).join("");
    pdThumbs.addEventListener("click", (e) => {
      const b = e.target.closest(".pd-thumb");
      if (b) showShot(+b.dataset.i);
    });
    // swipe through shots on touch devices
    let x0 = null;
    pdImage.addEventListener("touchstart", (e) => { x0 = e.changedTouches[0].clientX; }, { passive: true });
    pdImage.addEventListener("touchend", (e) => {
      if (x0 === null) return;
      const dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 40) showShot(shot + (dx < 0 ? 1 : -1));
      x0 = null;
    }, { passive: true });
  }
  paintShot();
  $("#pdCategory").textContent = p.category;
  $("#pdName").textContent = p.name;
  $("#pdStyle").textContent = p.style;
  const pdPrice = $("#pdPrice");
  delete pdPrice.dataset.usd;
  pdPrice.innerHTML = priceHTML(p.price);
  $("#pdDesc").textContent = p.description;
  $("#pdChartWrap").innerHTML = sizeTableHTML(true);
  pxTrack("view", unitUsd(p.price), [{ id: p.id, name: p.name, usd: unitUsd(p.price), qty: 1 }]);

  let selectedSize = null;
  let qty = 1;
  const pills = $("#pdSizes");
  pills.innerHTML = "";
  SIZE_CHART.forEach((r) => {
    const b = document.createElement("button");
    b.className = "size-pill";
    b.textContent = r.us;
    b.addEventListener("click", () => {
      selectedSize = r.us;
      $("#pdSizeError").hidden = true;
      $$(".size-pill", pills).forEach((x) => x.classList.remove("selected"));
      b.classList.add("selected");
    });
    pills.appendChild(b);
  });

  $("#pdChartToggle").addEventListener("click", () => {
    const wrap = $("#pdChartWrap");
    wrap.hidden = !wrap.hidden;
  });
  $("#qtyDec").addEventListener("click", () => { qty = Math.max(1, qty - 1); $("#qtyVal").textContent = qty; });
  $("#qtyInc").addEventListener("click", () => { qty += 1; $("#qtyVal").textContent = qty; });
  const addBtn = $("#pdAdd");
  if (isSoldOut(p)) {
    $$(".size-pill", pills).forEach((b) => { b.disabled = true; });
    $("#qtyDec").disabled = $("#qtyInc").disabled = true;
    addBtn.textContent = "Sold out";
    addBtn.disabled = true;
    $(".pd-fineprint").innerHTML =
      `This piece has sold out. Email <a href="mailto:${SUPPORT_EMAIL}">${SUPPORT_EMAIL}</a> and we'll let you know if it returns.`;
  } else {
    addBtn.addEventListener("click", () => {
      if (!selectedSize) { $("#pdSizeError").hidden = false; return; }
      addToCart(p.id, selectedSize, qty);
      toast(`${p.name} (US ${selectedSize}) added to your bag`);
    });
  }

  const related = PRODUCTS.filter((x) => x.category === p.category && x.id !== p.id).slice(0, 4);
  $("#relatedGrid").innerHTML = related.map(productCardHTML).join("");
  $$("#relatedGrid .reveal").forEach((el) => el.classList.add("in"));
}

/* ---------- Page: cart ---------- */

function initCart() {
  function render() {
    const cart = getCart();
    const wrap = $("#cartList");
    if (!cart.length) {
      wrap.innerHTML = "";
      $("#cartEmpty").hidden = false;
      $("#cartSummary").hidden = true;
      return;
    }
    $("#cartEmpty").hidden = true;
    $("#cartSummary").hidden = false;
    wrap.innerHTML = "";
    cart.forEach((item) => {
      const p = productById(item.id);
      const el = document.createElement("div");
      el.className = "cart-item" + (isSoldOut(p) ? " is-sold-out" : "");
      el.innerHTML = `
        <a class="cart-item-thumb" href="product.html?id=${p.id}">${productImage(p)}</a>
        <div class="cart-item-info">
          <h4><a href="product.html?id=${p.id}">${p.name}</a></h4>
          <p class="cart-item-meta">${p.style} · US ${item.size}</p>
          <div class="cart-item-row">
            <div class="qty-control">
              <button data-act="dec" aria-label="Decrease">−</button>
              <span>${item.qty}</span>
              <button data-act="inc" aria-label="Increase">+</button>
            </div>
            <span class="cart-item-price" data-usd="${unitUsd(p.price) * item.qty}">${money(unitUsd(p.price) * item.qty)}</span>
          </div>
          ${isSoldOut(p) ? `<p class="cart-item-gone">Sold out — remove it to continue</p>` : ""}
          <button class="cart-item-remove" data-act="remove">Remove</button>
        </div>`;
      el.querySelector('[data-act="inc"]').addEventListener("click", () => {
        item.qty += 1; saveCart(cart); render();
      });
      el.querySelector('[data-act="dec"]').addEventListener("click", () => {
        item.qty -= 1;
        const next = item.qty <= 0 ? cart.filter((i) => i.key !== item.key) : cart;
        saveCart(next); render();
      });
      el.querySelector('[data-act="remove"]').addEventListener("click", () => {
        saveCart(cart.filter((i) => i.key !== item.key)); render();
      });
      wrap.appendChild(el);
    });
    const sub = cartSubtotal(cart);
    const ship = sub >= FREE_SHIPPING_OVER ? 0 : SHIPPING_FLAT;
    setPrice($("#sumSubtotal"), sub);
    const shipEl = $("#sumShipping");
    if (ship === 0) { delete shipEl.dataset.usd; shipEl.textContent = "Complimentary"; }
    else setPrice(shipEl, ship);
    setPrice($("#sumTotal"), sub + ship);

    const blocked = cartHasSoldOut(cart);
    const co = $("#cartCheckout");
    if (co) {
      co.classList.toggle("btn-disabled", blocked);
      co.setAttribute("aria-disabled", blocked ? "true" : "false");
      if (blocked) co.removeAttribute("href");
      else co.setAttribute("href", "checkout.html");
    }
    const note = $("#cartBlocked");
    if (note) note.hidden = !blocked;
  }
  render();
}

/* ---------- Page: checkout ---------- */

function initCheckout() {
  const cart = getCart();
  if (!cart.length) {
    $("#checkoutContent").hidden = true;
    $("#checkoutEmpty").hidden = false;
    return;
  }
  if (cartHasSoldOut(cart)) {
    location.replace("cart.html");
    return;
  }
  const sub = cartSubtotal(cart);
  $("#coItems").innerHTML = cart.map((i) => {
    const p = productById(i.id);
    return `<div class="summary-item"><span>${p.name} · US ${i.size} × ${i.qty}</span><span data-usd="${unitUsd(p.price) * i.qty}">${money(unitUsd(p.price) * i.qty)}</span></div>`;
  }).join("");
  setPrice($("#coSubtotal"), sub);

  // ---- Totals. Recomputed whenever the country or the same-day choice changes,
  // so `total` is always what the shopper is about to be charged. ----
  const sameDayBox = $("#coSameDay");
  const sameDayWrap = $("#sameDayWrap");
  const baseShip = sub >= FREE_SHIPPING_OVER ? 0 : SHIPPING_FLAT;
  let total = sub + baseShip;

  const sameDayOffered = (cc) =>
    typeof SAME_DAY !== "undefined" && SAME_DAY.active && SAME_DAY.countries.indexOf(cc) !== -1;
  const sameDayChosen = () => !!(sameDayBox && sameDayBox.checked);

  function renderTotals(cc) {
    const fee = sameDayOffered(cc) && sameDayChosen() ? SAME_DAY.fee : 0;
    const shipEl = $("#coShipping");
    if (baseShip === 0) { delete shipEl.dataset.usd; shipEl.textContent = "Complimentary"; }
    else setPrice(shipEl, baseShip);
    const line = $("#coSameDayLine");
    line.hidden = fee === 0;
    if (fee) setPrice($("#coSameDayFee"), fee);
    total = sub + baseShip + fee;
    setPrice($("#coTotal"), total);
  }

  // Show the upgrade only where it's offered, and never leave it checked elsewhere.
  function syncSameDay(cc) {
    const offered = sameDayOffered(cc);
    if (sameDayWrap) sameDayWrap.hidden = !offered;
    if (!offered && sameDayBox) sameDayBox.checked = false;
    if (offered) setPrice($("#sameDayFee"), SAME_DAY.fee);
    renderTotals(cc);
  }
  if (sameDayBox) sameDayBox.addEventListener("change", () => renderTotals(countrySel.value));

  pxTrack("checkout", total, cart.map((i) => { const pp = productById(i.id); return { id: i.id, name: pp.name, usd: unitUsd(pp.price), qty: i.qty }; }));

  const showWallet = (coin) => {
    const w = WALLETS[coin];
    $("#walletAddr").textContent = w.address;
    $("#walletNetwork").textContent = w.network;
  };
  showWallet("BTC");
  $("#cryptoCoin").addEventListener("change", (e) => showWallet(e.target.value));

  // ---- Worldwide address form ----
  const countrySel = $("#coCountry");
  const stateSel = $("#coState");
  const stateText = $("#coStateText");
  const zipInput = $("#coZip");
  const zipMsg = $("#zipMsg");

  // Fill the country dropdown with every country, defaulting to the chosen one.
  if (typeof COUNTRIES !== "undefined") {
    countrySel.innerHTML = COUNTRIES.map((c) => `<option value="${c.c}">${escapeHtml(c.n)}</option>`).join("");
    countrySel.value = getCountryCode();
  }

  function setZipMsg(text, kind) {
    if (!zipMsg) return;
    zipMsg.textContent = text || "";
    zipMsg.className = "field-msg" + (kind ? " " + kind : "");
    zipMsg.hidden = !text;
  }

  // US & UK get structured dropdowns + postal checks; everywhere else is free-text.
  const structured = (cc) => cc === "US" || cc === "GB";

  function buildStateOptions(cc) {
    const list = cc === "GB" ? (typeof UK_COUNTIES !== "undefined" ? UK_COUNTIES : []) : US_STATES;
    const placeholder = cc === "GB" ? "County (optional)" : "State";
    stateSel.innerHTML =
      `<option value="" ${cc === "GB" ? "" : "disabled"} selected>${placeholder}</option>` +
      list.map((s) => `<option value="${escapeHtml(s.c)}">${escapeHtml(s.n)}</option>`).join("");
    stateSel.required = cc === "US";
  }
  function applyCountry(cc) {
    if (structured(cc)) {
      stateSel.hidden = false; stateSel.disabled = false;
      if (stateText) { stateText.hidden = true; stateText.disabled = true; stateText.required = false; }
      buildStateOptions(cc);
      zipInput.placeholder = cc === "GB" ? "Postcode" : "ZIP code";
      zipInput.setAttribute("maxlength", cc === "GB" ? "8" : "10");
      zipInput.required = true;
    } else {
      stateSel.hidden = true; stateSel.disabled = true; stateSel.required = false;
      if (stateText) { stateText.hidden = false; stateText.disabled = false; stateText.required = false; }
      zipInput.placeholder = "Postal code (optional)";
      zipInput.setAttribute("maxlength", "12");
      zipInput.required = false;
    }
    setZipMsg("", "");
    syncSameDay(cc);
  }
  applyCountry(countrySel.value || "US");
  countrySel.addEventListener("change", () => {
    setCountry(countrySel.value); // switch the whole site's currency to match
    applyCountry(countrySel.value);
    $("#coCity").value = "";
    if (stateText) stateText.value = "";
    stateSel.value = "";
    zipInput.value = "";
  });

  // Set the state/county dropdown (adds the value for UK if not already listed);
  // for other countries, fill the free-text region field instead.
  function setStateValue(val) {
    if (!val) return;
    const norm = String(val).trim();
    if (!structured(countrySel.value)) {
      if (stateText && !stateText.value.trim()) stateText.value = norm;
      return;
    }
    let opt = [...stateSel.options].find(
      (o) => o.value.toLowerCase() === norm.toLowerCase() || o.textContent.toLowerCase() === norm.toLowerCase()
    );
    if (!opt && countrySel.value === "GB") {
      opt = document.createElement("option");
      opt.value = norm;
      opt.textContent = norm;
      stateSel.appendChild(opt);
    }
    if (opt) stateSel.value = opt.value;
  }

  // ZIP / postcode validation. US: real ZIP that matches the state
  // (Zippopotam). UK: valid postcode format.
  async function checkZip() {
    const cc = countrySel.value;
    const zip = (zipInput.value || "").trim();
    if (!structured(cc)) { setZipMsg("", ""); return true; } // no strict check outside US/UK
    if (cc === "GB") {
      if (!/^[A-Za-z]{1,2}\d[A-Za-z\d]?\s*\d[A-Za-z]{2}$/.test(zip)) {
        setZipMsg("Enter a valid UK postcode (e.g. SW1A 1AA).", "error");
        return false;
      }
      setZipMsg("", "");
      return true;
    }
    const st = stateSel.value;
    if (!/^\d{5}$/.test(zip)) { setZipMsg("Enter a 5-digit US ZIP code.", "error"); return false; }
    if (!st) { setZipMsg("Please choose your state first.", "error"); return false; }
    try {
      const res = await fetch("https://api.zippopotam.us/us/" + zip);
      if (res.status === 404) { setZipMsg("That ZIP code doesn't exist — please check it.", "error"); return false; }
      if (!res.ok) throw new Error("lookup unavailable");
      const data = await res.json();
      const place = (data.places && data.places[0]) || {};
      const zipState = place["state abbreviation"];
      const city = place["place name"];
      if (zipState && zipState !== st) {
        const full = (US_STATES.find((s) => s.c === zipState) || {}).n || zipState;
        setZipMsg(`ZIP ${zip} is in ${full}, not the state you selected.`, "error");
        return false;
      }
      const cityInput = $("#coCity");
      if (cityInput && !cityInput.value.trim() && city) cityInput.value = city;
      setZipMsg(city ? `✓ ${city}, ${st}` : "", "ok");
      return true;
    } catch (err) {
      setZipMsg("", "");
      return true;
    }
  }
  zipInput.addEventListener("blur", checkZip);
  stateSel.addEventListener("change", () => { if (zipInput.value.trim()) checkZip(); });

  // Reusable Geoapify autocomplete (country-aware) for street + city fields.
  function attachAutocomplete(inputEl, boxEl, opts) {
    if (!inputEl || !boxEl || typeof GEOAPIFY_KEY === "undefined" || !GEOAPIFY_KEY) return;
    let debounce, results = [], activeIdx = -1;
    const close = () => { boxEl.hidden = true; boxEl.innerHTML = ""; results = []; activeIdx = -1; };
    const render = () => {
      boxEl.innerHTML = results
        .map((r, i) => `<li data-i="${i}" class="${i === activeIdx ? "active" : ""}">${escapeHtml(opts.label(r))}</li>`)
        .join("");
      boxEl.hidden = results.length === 0;
    };
    inputEl.addEventListener("input", () => {
      const q = inputEl.value.trim();
      clearTimeout(debounce);
      if (q.length < 3) { close(); return; }
      debounce = setTimeout(async () => {
        try {
          const cc = (countrySel.value || "US").toLowerCase();
          let url = `https://api.geoapify.com/v1/geocode/autocomplete?text=${encodeURIComponent(q)}&filter=countrycode:${cc}&format=json&limit=5&apiKey=${GEOAPIFY_KEY}`;
          if (opts.type) url += `&type=${opts.type}`;
          const res = await fetch(url);
          if (!res.ok) return;
          const data = await res.json();
          results = (data.results || []).filter((r) => (r.country_code || "").toLowerCase() === cc);
          activeIdx = -1;
          render();
        } catch (e) { /* ignore network hiccups */ }
      }, 300);
    });
    boxEl.addEventListener("mousedown", (e) => {
      const li = e.target.closest("li");
      if (!li) return;
      e.preventDefault();
      opts.onSelect(results[+li.dataset.i]);
      close();
    });
    inputEl.addEventListener("keydown", (e) => {
      if (boxEl.hidden || !results.length) return;
      if (e.key === "ArrowDown") { e.preventDefault(); activeIdx = Math.min(activeIdx + 1, results.length - 1); render(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); activeIdx = Math.max(activeIdx - 1, 0); render(); }
      else if (e.key === "Enter" && activeIdx >= 0) { e.preventDefault(); opts.onSelect(results[activeIdx]); close(); }
      else if (e.key === "Escape") { close(); }
    });
    inputEl.addEventListener("blur", () => setTimeout(close, 150));
  }

  attachAutocomplete($("#coStreet"), $("#streetSuggest"), {
    label: (r) => r.formatted || r.address_line1,
    onSelect: (r) => {
      if (!r) return;
      $("#coStreet").value = r.address_line1 || [r.housenumber, r.street].filter(Boolean).join(" ") || $("#coStreet").value;
      if (r.city) $("#coCity").value = r.city;
      setStateValue(structured(countrySel.value) ? (countrySel.value === "GB" ? (r.county || r.state) : r.state_code) : (r.state || r.county));
      if (r.postcode) zipInput.value = r.postcode;
      checkZip();
    },
  });
  attachAutocomplete($("#coCity"), $("#citySuggest"), {
    type: "city",
    label: (r) => r.formatted || [r.city, r.state, r.postcode].filter(Boolean).join(", "),
    onSelect: (r) => {
      if (!r) return;
      if (r.city) $("#coCity").value = r.city;
      setStateValue(structured(countrySel.value) ? (countrySel.value === "GB" ? (r.county || r.state) : r.state_code) : (r.state || r.county));
    },
  });

  // Payment-method tabs (Card via Flutterwave, or Crypto)
  let method = "card";
  $$(".pay-tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      $$(".pay-tab").forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      method = tab.dataset.pay;
      $("#pay-card").hidden = method !== "card";
      $("#pay-crypto").hidden = method !== "crypto";
    });
  });

  const form = $("#checkoutForm");
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!form.reportValidity()) return;
    const ok = await checkZip();
    if (!ok) { $("#coZip").focus(); return; }
    const shipping = {
      firstName: $("#coFirst").value.trim(),
      lastName: $("#coLast").value.trim(),
      email: $("#coEmail").value.trim(),
      address: $("#coStreet").value.trim(),
      address2: $("#coStreet2").value.trim(),
      city: $("#coCity").value.trim(),
      state: structured(countrySel.value) ? stateSel.value : (stateText ? stateText.value.trim() : ""),
      postal: zipInput.value.trim(),
      country: (typeof COUNTRY_BY_CODE !== "undefined" && COUNTRY_BY_CODE[countrySel.value] && COUNTRY_BY_CODE[countrySel.value].n) || countrySel.value,
      countryCode: countrySel.value,
      sameDay: sameDayOffered(countrySel.value) && sameDayChosen(),
    };
    const ref = "AS-" + Math.floor(100000 + Math.random() * 900000);
    if (method === "card") {
      payWithCard({ ref, total, cart, shipping });
    } else {
      const coin = $("#cryptoCoin").value;
      finalizeOrder({ ref, total, cart, shipping, method: `Crypto — ${coin} (${WALLETS[coin].network})` });
    }
  });
}

// Ensure the Flutterwave library is available (load it on demand + wait a bit,
// so a slow initial load doesn't break the Card button).
function ensureFlutterwave() {
  return new Promise((resolve, reject) => {
    if (typeof FlutterwaveCheckout !== "undefined") return resolve();
    if (!document.querySelector('script[src*="checkout.flutterwave.com"]')) {
      const s = document.createElement("script");
      s.src = "https://checkout.flutterwave.com/v3.js";
      document.head.appendChild(s);
    }
    const started = Date.now();
    (function poll() {
      if (typeof FlutterwaveCheckout !== "undefined") return resolve();
      if (Date.now() - started > 9000) return reject(new Error("unavailable"));
      setTimeout(poll, 200);
    })();
  });
}

async function payWithCard({ ref, total, cart, shipping }) {
  try {
    await ensureFlutterwave();
  } catch (e) {
    toast("Card window blocked — turn off any ad-blocker or VPN, use a normal browser (Safari/Chrome), or pay with crypto.");
    return;
  }
  // Charge in the shopper's currency when Flutterwave supports it; otherwise USD.
  const display = getCurrency();
  const supported = typeof FLW_CURRENCIES !== "undefined" ? FLW_CURRENCIES : ["USD"];
  const chargeCur = supported.indexOf(display) !== -1 ? display : "USD";
  const amount = Math.max(1, Math.round(Number(total) * (FX[chargeCur] || 1)));
  FlutterwaveCheckout({
    public_key: FLUTTERWAVE_PUBLIC_KEY,
    tx_ref: ref,
    amount: amount,
    currency: chargeCur,
    payment_options: "card",
    customer: { email: shipping.email, name: `${shipping.firstName} ${shipping.lastName}` },
    customizations: {
      title: "Aura Steps",
      description: "Order " + ref,
      logo: location.origin + "/images/logo.png",
    },
    meta: {
      items: cart.map((i) => { const p = productById(i.id); return `${p.name} US ${i.size} x${i.qty}`; }).join(", "),
      ship_to: `${shipping.address}, ${shipping.city}, ${shipping.state} ${shipping.postal}, ${shipping.country}`,
      referred_by: getReferral() || "none",
    },
    callback: function (data) {
      if (data && (data.status === "successful" || data.status === "completed")) {
        finalizeOrder({ ref, total, cart, shipping, method: `Card (Flutterwave · ${chargeCur})` });
      }
    },
    onclose: function () { /* customer closed the window without paying */ },
  });
}

function finalizeOrder({ ref, total, cart, shipping, method }) {
  const orders = JSON.parse(localStorage.getItem("aura-orders") || "[]");
  orders.push({ ref, date: new Date().toISOString(), total, method, shipping, items: cart });
  localStorage.setItem("aura-orders", JSON.stringify(orders));
  pxTrack("purchase", total, cart.map((i) => { const pp = productById(i.id); return { id: i.id, name: pp.name, usd: unitUsd(pp.price), qty: i.qty }; }));
  sendOrderEmail({ ref, total, cart, shipping, method });
  saveCart([]);
  $("#orderRef").textContent = ref;
  const msg = $("#successMsg");
  if (msg) {
    msg.textContent = method.startsWith("Card")
      ? "Your payment went through — a receipt is on its way and we'll prepare your pair with care."
      : "Once we confirm your crypto payment on-chain, we'll email you and prepare your pair with care.";
  }
  $("#checkoutContent").hidden = true;
  $("#checkoutSuccess").hidden = false;
  window.scrollTo(0, 0);
}

function sendOrderEmail({ ref, total, cart, shipping, method }) {
  const items = cart.map((i) => {
    const p = productById(i.id);
    return `• ${p.name} — ${p.style} (US ${i.size}) ×${i.qty} — $${(unitUsd(p.price) * i.qty).toLocaleString("en-US")}`;
  }).join("\n");
  const cur = getCurrency();
  const usdTotal = "$" + Math.round(total).toLocaleString("en-US");
  const shownTotal = cur === "USD" ? usdTotal : `${money(total)} (${cur})`;
  const shipBlock =
    `${shipping.firstName} ${shipping.lastName}\n` +
    `${shipping.address}${shipping.address2 ? ", " + shipping.address2 : ""}\n` +
    `${shipping.city}, ${shipping.state} ${shipping.postal}\n${shipping.country}`;

  // 1) Branded confirmation email to the customer, sent from support@aurastepsusa.com
  //    via our Cloudflare Worker + Resend. Returns a promise -> true when accepted.
  const branded = sendBrandedEmail({ ref, total, cart, shipping });

  // 2) Merchant order record via FormSubmit (structured table for fulfilment).
  //    The plain-text customer confirmation is attached ONLY as a fallback — if the
  //    branded email went out, we skip it so the customer never gets two emails.
  if (typeof ORDER_EMAIL === "undefined" || !ORDER_EMAIL) return;
  const autoresponse =
    `Hi ${shipping.firstName || "there"},\n\n` +
    `Thank you for your order with Aura Steps — we've received it and it's being prepared with care.\n\n` +
    `Order number: ${ref}\n` +
    `Total: ${shownTotal}\n\n` +
    `Your items:\n${items}\n\n` +
    `Shipping to:\n${shipBlock}\n\n` +
    `We'll be in touch as your order moves along. Questions? Just reply to this email or write to support@aurastepsusa.com.\n\n` +
    `Walk in your own aura,\nAura Steps\nhttps://aurastepsusa.com`;
  const payload = {
    _subject: `New Aura Steps order ${ref} — ${usdTotal}`,
    _template: "table",
    Order: ref,
    Total_USD: usdTotal,
    Customer_saw: shownTotal,
    Paid_with: method,
    Referred_by: getReferral() || "none",
    Delivery: shipping.sameDay ? "*** SAME-DAY DELIVERY — dispatch today ***" : "Standard",
    Items: items,
    Customer: `${shipping.firstName} ${shipping.lastName}`,
    email: shipping.email,
    Ship_to: `${shipping.address}${shipping.address2 ? ", " + shipping.address2 : ""}, ${shipping.city}, ${shipping.state} ${shipping.postal}, ${shipping.country}`,
  };
  Promise.resolve(branded).then((ok) => {
    if (!ok) payload._autoresponse = autoresponse; // fallback confirmation only if branded email failed
    fetch("https://formsubmit.co/ajax/" + encodeURIComponent(ORDER_EMAIL), {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(payload),
    }).catch(() => {});
  });
}

/* POSTs the order to the Cloudflare Worker, which emails the branded, on-brand
   confirmation from support@aurastepsusa.com via Resend. Resolves true on success. */
function sendBrandedEmail({ ref, total, cart, shipping }) {
  if (typeof ORDER_EMAIL_WORKER === "undefined" || !ORDER_EMAIL_WORKER) return Promise.resolve(false);
  if (!shipping || !shipping.email) return Promise.resolve(false);
  const items = cart.map((i) => {
    const p = productById(i.id);
    return { name: p.name, style: p.style, size: i.size, qty: i.qty, price: money(unitUsd(p.price) * i.qty) };
  });
  const body = {
    ref,
    email: shipping.email,
    firstName: shipping.firstName,
    lastName: shipping.lastName,
    total: money(total),
    items,
    sameDay: !!shipping.sameDay,
    sameDayFee: shipping.sameDay && typeof SAME_DAY !== "undefined" ? money(SAME_DAY.fee) : "",
    shipping: {
      line1: shipping.address,
      line2: shipping.address2 || "",
      city: shipping.city,
      state: shipping.state,
      postal: shipping.postal,
      country: shipping.country,
    },
  };
  return fetch(ORDER_EMAIL_WORKER, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  }).then((r) => r.ok).catch(() => false);
}

/* ---------- Page: contact ---------- */

function initContact() {
  const email = typeof SUPPORT_EMAIL !== "undefined" ? SUPPORT_EMAIL : ORDER_EMAIL;
  const em = $("#ciEmail");
  if (em) { em.textContent = email; em.href = "mailto:" + email; }
  const ph = $("#ciPhone");
  if (ph && typeof SUPPORT_PHONE !== "undefined") {
    ph.textContent = SUPPORT_PHONE;
    ph.href = "tel:" + SUPPORT_PHONE.replace(/[^+\d]/g, "");
  }
  const ad = $("#ciAddress");
  if (ad && typeof SUPPORT_ADDRESS !== "undefined") ad.textContent = SUPPORT_ADDRESS;

  const form = $("#contactForm");
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    if (!form.reportValidity()) return;
    const f = $$("input, textarea", form);
    fetch("https://formsubmit.co/ajax/" + encodeURIComponent(ORDER_EMAIL), {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify({
        _subject: `Aura Steps enquiry — ${f[2].value}`,
        Name: f[0].value,
        Email: f[1].value,
        Subject: f[2].value,
        Message: f[3].value,
      }),
    }).catch(() => {});
    form.reset();
    toast("Message sent — we'll reply within one business day.");
  });
}

/* ---------- Page: size guide ---------- */

function initSizeGuide() {
  $("#guideTable").innerHTML = sizeTableHTML();
}

/* ---------- Creator referrals ----------
   Links shared by a creator carry ?ref=name. The name is remembered for 30 days
   and added to the order record, so commission goes to whoever sent the buyer. */
const REFERRAL_DAYS = 30;
function captureReferral() {
  const name = (new URLSearchParams(location.search).get("ref") || "").toLowerCase().replace(/[^a-z0-9-]/g, "").slice(0, 30);
  if (!name) return;
  try { localStorage.setItem("aura-ref", JSON.stringify({ name, at: Date.now() })); } catch (e) {}
}
function getReferral() {
  try {
    const r = JSON.parse(localStorage.getItem("aura-ref") || "null");
    return r && r.name && Date.now() - r.at < REFERRAL_DAYS * 864e5 ? r.name : "";
  } catch (e) { return ""; }
}

/* ---------- Boot ---------- */

/* ---------- Advertising & analytics pixels ---------- */
/* IDs come from data.js (TIKTOK_PIXEL_ID / META_PIXEL_ID / GOOGLE_TAG_ID). Each
   pixel loads only when its ID is set; all IDs are public and safe to expose. */
function initPixels() {
  // TikTok
  if (typeof TIKTOK_PIXEL_ID !== "undefined" && TIKTOK_PIXEL_ID) {
    !function (w, d, t) {
      w.TiktokAnalyticsObject = t; var ttq = w[t] = w[t] || []; ttq.methods = ["page", "track", "identify", "instances", "debug", "on", "off", "once", "ready", "alias", "group", "enableCookie", "disableCookie", "holdConsent", "revokeConsent", "grantConsent"], ttq.setAndDefer = function (t, e) { t[e] = function () { t.push([e].concat(Array.prototype.slice.call(arguments, 0))) } }; for (var i = 0; i < ttq.methods.length; i++) ttq.setAndDefer(ttq, ttq.methods[i]); ttq.instance = function (t) { for (var e = ttq._i[t] || [], n = 0; n < ttq.methods.length; n++) ttq.setAndDefer(e, ttq.methods[n]); return e }, ttq.load = function (e, n) { var r = "https://analytics.tiktok.com/i18n/pixel/events.js"; ttq._i = ttq._i || {}, ttq._i[e] = [], ttq._i[e]._u = r, ttq._t = ttq._t || {}, ttq._t[e] = +new Date, ttq._o = ttq._o || {}, ttq._o[e] = n || {}; n = document.createElement("script"); n.type = "text/javascript", n.async = !0, n.src = r + "?sdkid=" + e + "&lib=" + t; e = document.getElementsByTagName("script")[0]; e.parentNode.insertBefore(n, e) };
      ttq.load(TIKTOK_PIXEL_ID);
      ttq.page();
    }(window, document, "ttq");
  }
  // Meta (Facebook / Instagram)
  if (typeof META_PIXEL_ID !== "undefined" && META_PIXEL_ID) {
    !function (f, b, e, v, n, t, s) {
      if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments) };
      if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = "2.0"; n.queue = [];
      t = b.createElement(e); t.async = !0; t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s);
    }(window, document, "script", "https://connect.facebook.net/en_US/fbevents.js");
    window.fbq("init", META_PIXEL_ID);
    window.fbq("track", "PageView");
  }
  // Google (GA4 / Google Ads)
  if (typeof GOOGLE_TAG_ID !== "undefined" && GOOGLE_TAG_ID) {
    var g = document.createElement("script"); g.async = true;
    g.src = "https://www.googletagmanager.com/gtag/js?id=" + GOOGLE_TAG_ID;
    document.head.appendChild(g);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", GOOGLE_TAG_ID);
  }
}

/* Fire a normalized commerce event to whichever pixels are active.
   kind: "view" | "add" | "checkout" | "purchase". valueUsd is the USD amount;
   items: [{ id, name, usd, qty }]. Values are converted to the shopper's currency. */
function pxTrack(kind, valueUsd, items) {
  var cur = getCurrency();
  var rate = 1;
  if (cur === "GBP") {
    rate = (typeof FX !== "undefined" && FX && FX.GBP) ? FX.GBP
         : (typeof FX_FALLBACK !== "undefined" ? FX_FALLBACK.GBP : 0.74);
  }
  var value = Math.round(Number(valueUsd || 0) * rate);
  items = items || [];
  try {
    var tt = { view: "ViewContent", add: "AddToCart", checkout: "InitiateCheckout", purchase: "CompletePayment" }[kind];
    if (window.ttq && tt) window.ttq.track(tt, {
      contents: items.map(function (i) { return { content_id: String(i.id), content_type: "product", content_name: i.name, quantity: i.qty || 1, price: Math.round((i.usd || 0) * rate) }; }),
      value: value, currency: cur,
    });
  } catch (e) {}
  try {
    var fb = { view: "ViewContent", add: "AddToCart", checkout: "InitiateCheckout", purchase: "Purchase" }[kind];
    if (window.fbq && fb) window.fbq("track", fb, {
      content_ids: items.map(function (i) { return String(i.id); }),
      content_type: "product", value: value, currency: cur,
    });
  } catch (e) {}
  try {
    var ga = { view: "view_item", add: "add_to_cart", checkout: "begin_checkout", purchase: "purchase" }[kind];
    if (window.gtag && ga) window.gtag("event", ga, {
      currency: cur, value: value,
      items: items.map(function (i) { return { item_id: String(i.id), item_name: i.name, price: Math.round((i.usd || 0) * rate), quantity: i.qty || 1 }; }),
    });
  } catch (e) {}
}

document.addEventListener("DOMContentLoaded", () => {
  captureReferral();
  initPixels();
  const page = document.body.dataset.page;
  renderChrome(page === "home" ? "index.html" : page + ".html");
  updateCartBadge();

  const inits = {
    home: initHome, shop: initShop, product: initProduct,
    cart: initCart, checkout: initCheckout, contact: initContact,
    "size-guide": initSizeGuide,
  };
  if (inits[page]) inits[page]();
  initReveals();

  // keep every free-shipping figure on the page tied to the actual threshold
  if (typeof FREE_SHIPPING_OVER !== "undefined") {
    $$(".js-free-ship").forEach((el) => setPrice(el, FREE_SHIPPING_OVER));
  }

  // apply the saved currency to any prices, then refresh the FX rate
  refreshPrices();
  loadFx();
  detectCountryByIp();

  // inject shared icons referenced by data-icon
  $$("[data-icon]").forEach((el) => { el.innerHTML = ICONS[el.dataset.icon] || ""; });
});
