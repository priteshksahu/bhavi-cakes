import { site, whatsappHref } from "./site.js";
import { marqueeItems, testimonials } from "./content.js";
import { categories, photos } from "./gallery.js";
import { fetchApprovedReviews, reviewsConfigured } from "./reviews.js";

const base = import.meta.env.BASE_URL;
const categoryImages = Object.entries(
  import.meta.glob("../categories/*.{jpg,jpeg,png,webp,JPG,JPEG,PNG,WEBP}", {
    eager: true,
    query: "?url",
    import: "default",
  }),
)
  .map(([path, image]) => {
    const filename = path.split("/").pop();
    const label = filename
      .replace(/\.[^.]+$/, "")
      .replace(/[_-]+/g, " ")
      .replace(/\b\w/g, (letter) => letter.toUpperCase())
      .replace(/\bValvet\b/g, "Velvet")
      .replace(/\bMuffines\b/g, "Muffins");
    return { filename, label, image };
  })
  .sort((a, b) => a.label.localeCompare(b.label));
const galleryCategories = [...categories];
const coverOnlyCategories = [];

categoryImages.forEach(({ label, image }) => {
  if (galleryCategories.some((category) => categoryKey(category.label) === categoryKey(label))) return;
  const category = {
    id: label.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, ""),
    label,
    count: 1,
    image,
    alt: `${label} category cover`,
  };
  galleryCategories.push(category);
  coverOnlyCategories.push(category);
});

const galleryPhotos = [
  ...photos,
  ...coverOnlyCategories.map((category) => ({
    image: category.image,
    title: category.label,
    alt: category.alt,
    tags: [category.id],
  })),
];
const filters = [
  { id: "all", label: "All photos" },
  ...galleryCategories.map(({ id, label }) => ({ id, label })),
];

function photoUrl(size, file) {
  return `${base}photos/${size}/${file}`;
}

function applySite() {
  document.querySelectorAll("[data-bind]").forEach((node) => {
    const key = node.dataset.bind;
    if (site[key]) node.textContent = site[key];
  });

  if (site.logo) {
    document.querySelectorAll(".brand-mark").forEach((mark) => {
      mark.src = `${base}${site.logo.replace(/^\//, "")}`;
    });
  }

  const phoneRow = document.getElementById("row-phone");
  if (site.phoneDisplay) {
    phoneRow.hidden = false;
    const digits = site.phoneDisplay.replace(/[^\d+]/g, "");
    document.getElementById("phone-link").href = `tel:${digits}`;
    document.getElementById("phone-text").textContent = site.phoneDisplay;
  }

  if (site.email) {
    document.getElementById("row-email").hidden = false;
    document.getElementById("email-link").href = `mailto:${site.email}`;
    document.getElementById("email-text").textContent = site.email;
  }

  if (site.instagram) {
    document.getElementById("row-instagram").hidden = false;
    document.getElementById("instagram-link").href = site.instagram;
    document.getElementById("instagram-text").textContent = site.instagramHandle || "Instagram";
    document.getElementById("footer-instagram").hidden = false;
    document.getElementById("footer-instagram-link").href = site.instagram;
  }

  if (site.facebook) {
    document.getElementById("row-facebook").hidden = false;
    document.getElementById("facebook-link").href = site.facebook;
    document.getElementById("footer-facebook").hidden = false;
    document.getElementById("footer-facebook-link").href = site.facebook;
  }

  const year = document.getElementById("year");
  if (year) year.textContent = String(new Date().getFullYear());

  const mapSlot = document.getElementById("map-slot");
  if (site.mapQuery && mapSlot) {
    const iframe = document.createElement("iframe");
    iframe.title = `Map of ${site.mapQuery}`;
    iframe.loading = "lazy";
    iframe.referrerPolicy = "no-referrer-when-downgrade";
    iframe.src = `https://maps.google.com/maps?q=${encodeURIComponent(site.mapQuery)}&z=14&output=embed`;
    mapSlot.replaceChildren(iframe);
  }

  wireWhatsApp();
}

function wireWhatsApp() {
  const href = whatsappHref("order");
  document.querySelectorAll("[data-wa]").forEach((link) => {
    const intent = link.dataset.wa || "order";
    const url = whatsappHref(intent);
    if (url) {
      link.href = url;
      link.removeAttribute("target");
      link.removeAttribute("rel");
    } else {
      link.href = "#contact";
      link.addEventListener("click", () => {
        const note = document.getElementById("wa-note");
        if (note) note.hidden = false;
      });
    }
  });
  return href;
}

function renderMarquee() {
  const track = document.getElementById("category-marquee");
  if (!track) return;
  const items = [...new Set([...marqueeItems, ...galleryCategories.map((category) => category.label)])];
  const labels = items.map((label) => `<span>${escapeHtml(label)}</span>`).join("");
  track.innerHTML = `<div class="marquee-group">${labels}</div><div class="marquee-group" aria-hidden="true">${labels}</div>`;
}

function renderCategories() {
  const grid = document.getElementById("category-grid");
  if (!grid) return;

  grid.innerHTML = categoryImages
    .map(
      (category) => `<article class="cat-card">
        <img src="${category.image}" alt="${escapeHtml(`${category.label} category`)}" loading="lazy" decoding="async" />
        <div class="cat-body">
          <h3>${escapeHtml(category.label)}</h3>
          <p>${escapeHtml(categoryDescription(category.label))}</p>
          <a href="#gallery" data-filter="${galleryCategoryId(category.label)}">Browse ${escapeHtml(category.label)}</a>
        </div>
      </article>`,
    )
    .join("");

  let cards = [...grid.querySelectorAll(".cat-card")];
  if (!cards.length) return;

  let activeIndex = 0;
  let scrollFrame = 0;
  let rotationTimer;
  let isPaused = false;
  let pointerOver = false;
  let hasFocus = false;
  const rotationToggle = document.getElementById("category-toggle");
  const motionPreference = window.matchMedia("(prefers-reduced-motion: reduce)");

  function setActive(index, center = false) {
    activeIndex = (index + cards.length) % cards.length;
    cards.forEach((card, cardIndex) => {
      card.classList.toggle("is-active", cardIndex === activeIndex);
      card.setAttribute("aria-current", cardIndex === activeIndex ? "true" : "false");
    });

    if (center) {
      const card = cards[activeIndex];
      const left =
        grid.scrollLeft +
        card.getBoundingClientRect().left -
        grid.getBoundingClientRect().left -
        (grid.clientWidth - card.offsetWidth) / 2;
      grid.scrollTo({ left, behavior: motionPreference.matches ? "auto" : "smooth" });
    }
  }

  function updateActiveFromScroll() {
    cancelAnimationFrame(scrollFrame);
    scrollFrame = requestAnimationFrame(() => {
      const center = grid.getBoundingClientRect().left + grid.clientWidth / 2;
      let closestIndex = 0;
      let closestDistance = Infinity;
      cards.forEach((card, index) => {
        const bounds = card.getBoundingClientRect();
        const distance = Math.abs(bounds.left + bounds.width / 2 - center);
        if (distance < closestDistance) {
          closestIndex = index;
          closestDistance = distance;
        }
      });
      setActive(closestIndex);
    });
  }

  function stepCategory(direction) {
    if (direction > 0 && activeIndex === cards.length - 1) {
      const gap = parseFloat(getComputedStyle(grid).columnGap) || 0;
      grid.scrollLeft -= cards[0].getBoundingClientRect().width + gap;
      const first = cards.shift();
      grid.append(first);
      cards.push(first);
      activeIndex = cards.length - 2;
    } else if (direction < 0 && activeIndex === 0) {
      const last = cards.pop();
      const gap = parseFloat(getComputedStyle(grid).columnGap) || 0;
      grid.scrollLeft += last.getBoundingClientRect().width + gap;
      grid.prepend(last);
      cards.unshift(last);
      activeIndex = 1;
    }

    setActive(activeIndex + direction, true);
  }

  function startRotation() {
    if (isPaused || pointerOver || hasFocus || motionPreference.matches || cards.length < 2 || rotationTimer) return;
    rotationTimer = window.setInterval(() => stepCategory(1), 4000);
  }

  function stopRotation() {
    window.clearInterval(rotationTimer);
    rotationTimer = undefined;
  }

  grid.addEventListener("scroll", updateActiveFromScroll, { passive: true });
  const carousel = grid.parentElement;
  carousel.addEventListener("pointerenter", () => {
    pointerOver = true;
    stopRotation();
  });
  carousel.addEventListener("pointerleave", () => {
    pointerOver = false;
    startRotation();
  });
  carousel.addEventListener("focusin", () => {
    hasFocus = true;
    stopRotation();
  });
  carousel.addEventListener("focusout", (event) => {
    if (!carousel.contains(event.relatedTarget)) {
      hasFocus = false;
      startRotation();
    }
  });
  document.getElementById("category-prev").addEventListener("click", () => stepCategory(-1));
  document.getElementById("category-next").addEventListener("click", () => stepCategory(1));
  rotationToggle.addEventListener("click", () => {
    isPaused = !isPaused;
    rotationToggle.textContent = isPaused ? "Play" : "Pause";
    rotationToggle.setAttribute("aria-label", isPaused ? "Resume category rotation" : "Pause category rotation");
    if (isPaused) stopRotation();
    else startRotation();
  });
  motionPreference.addEventListener("change", () => {
    if (motionPreference.matches) stopRotation();
    else startRotation();
  });

  setActive(0, true);
  startRotation();
}

function categoryKey(label) {
  return label
    .toLowerCase()
    .replace(/valvet/g, "velvet")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/(^-|-$)/g, "")
    .replace(/s(?=-|$)/g, "");
}

function galleryCategoryId(label) {
  const key = categoryKey(label);
  const match = galleryCategories.find((category) => categoryKey(category.label) === key);
  return match ? match.id : "all";
}

function categoryDescription(label) {
  const category = galleryCategories.find((item) => categoryKey(item.label) === categoryKey(label));
  if (!category) return `Explore our ${label.toLowerCase()} designs.`;
  return `${category.count} ${category.count === 1 ? "photo" : "photos"} in this collection.`;
}

function renderGallery() {
  const grid = document.getElementById("gallery-grid");
  const chips = document.getElementById("chips");
  const count = document.getElementById("gallery-count");
  if (!grid || !galleryPhotos) return;
  const initialFilter = galleryCategories.some((category) => category.id === "anniversary-cakes")
    ? "anniversary-cakes"
    : "all";

  chips.innerHTML = filters
    .map(
      (filter) =>
        `<button type="button" class="chip${filter.id === initialFilter ? " is-active" : ""}" data-tag="${filter.id}" aria-pressed="${filter.id === initialFilter}">${filter.label}</button>`,
    )
    .join("");

  grid.innerHTML = galleryPhotos
    .map((photo, index) => {
      const imageSource = photo.image || photoUrl("sm", photo.file);
      const dimensions = photo.w && photo.h ? `width="${photo.w}" height="${photo.h}"` : "";
      return `<figure class="shot" data-index="${index}" data-tags="${photo.tags.join(",")}">
        <button type="button" class="shot-open" aria-label="View photo: ${escapeHtml(photo.alt)}">
          <img src="${imageSource}" alt="${escapeHtml(photo.alt)}" ${dimensions} loading="lazy" decoding="async" />
        </button>
      </figure>`;
    })
    .join("");

  function visibleFigures() {
    return [...grid.querySelectorAll(".shot")].filter((fig) => !fig.hidden);
  }

  function applyFilter(tag) {
    chips.querySelectorAll(".chip").forEach((chip) => {
      const on = chip.dataset.tag === tag;
      chip.classList.toggle("is-active", on);
      chip.setAttribute("aria-pressed", on ? "true" : "false");
    });
    grid.querySelectorAll(".shot").forEach((fig) => {
      const tags = fig.dataset.tags.split(",");
      fig.hidden = !(tag === "all" || tags.includes(tag));
    });
    const total = visibleFigures().length;
    count.textContent = `${total} ${total === 1 ? "creation" : "creations"}`;
  }

  chips.addEventListener("click", (event) => {
    const chip = event.target.closest(".chip");
    if (!chip) return;
    applyFilter(chip.dataset.tag);
  });

  document.querySelectorAll("[data-filter]").forEach((link) => {
    link.addEventListener("click", () => applyFilter(link.dataset.filter));
  });

  applyFilter(initialFilter);

  const lightbox = document.getElementById("lightbox");
  const lightboxImg = document.getElementById("lightbox-img");
  const lightboxTitle = document.getElementById("lightbox-title");
  const lightboxTag = document.getElementById("lightbox-tag");
  let current = 0;
  let lastFocus = null;

  function openAt(figure) {
    const list = visibleFigures();
    current = Math.max(0, list.indexOf(figure));
    show(list[current]);
    lastFocus = document.activeElement;
    lightbox.hidden = false;
    document.body.classList.add("lightbox-open");
    lightbox.querySelector(".lightbox-close").focus();
  }

  function show(figure) {
    if (!figure) return;
    const index = Number(figure.dataset.index);
    const photo = galleryPhotos[index];
    lightboxImg.src = photo.image || photoUrl("lg", photo.file);
    lightboxImg.alt = photo.alt;
    lightboxTitle.textContent = photo.title;
    lightboxTag.textContent = categoryLabel(photo);
  }

  function step(delta) {
    const list = visibleFigures();
    if (!list.length) return;
    current = (current + delta + list.length) % list.length;
    show(list[current]);
  }

  function close() {
    lightbox.hidden = true;
    document.body.classList.remove("lightbox-open");
    lightboxImg.src = "";
    if (lastFocus && typeof lastFocus.focus === "function") lastFocus.focus();
  }

  grid.addEventListener("click", (event) => {
    const figure = event.target.closest(".shot");
    if (!figure || figure.hidden) return;
    openAt(figure);
  });

  document.getElementById("lightbox-prev").addEventListener("click", () => step(-1));
  document.getElementById("lightbox-next").addEventListener("click", () => step(1));
  lightbox.addEventListener("click", (event) => {
    if (event.target.dataset.close === "true") close();
  });
  document.addEventListener("keydown", (event) => {
    if (lightbox.hidden) return;
    if (event.key === "Escape") close();
    if (event.key === "ArrowRight") step(1);
    if (event.key === "ArrowLeft") step(-1);
  });
}

function categoryLabel(photo) {
  const category = galleryCategories.find((item) => photo.tags.includes(item.id));
  return category ? category.label : "Cake";
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function renderStories(reviews = testimonials) {
  const row = document.getElementById("story-row");
  if (!row) return;
  row.innerHTML = reviews
    .map((item) => {
      const photo = item.photo
        ? `<img class="story-photo" src="${base}${item.photo.replace(/^\//, "")}" alt="" />`
        : "";
      return `<article class="story-card">
        ${photo}
        <p class="stars" aria-label="${item.rating} out of 5 stars">${"★".repeat(item.rating)}${"☆".repeat(5 - item.rating)}</p>
        <blockquote>${escapeHtml(item.quote)}</blockquote>
        <footer>
          <strong>${escapeHtml(item.name)}</strong>
          <span>${escapeHtml(item.detail)}</span>
        </footer>
      </article>`;
    })
    .join("");
}

function setupStoryNavigation() {
  const row = document.getElementById("story-row");
  const scrollByCard = (direction) => {
    const card = row.querySelector(".story-card");
    const amount = card ? card.getBoundingClientRect().width + 16 : 320;
    row.scrollBy({ left: amount * direction, behavior: "smooth" });
  };
  document.getElementById("story-prev").addEventListener("click", () => scrollByCard(-1));
  document.getElementById("story-next").addEventListener("click", () => scrollByCard(1));
}

function setupFeedbackForm() {
  const form = document.getElementById("feedback-form");
  const status = document.getElementById("feedback-status");

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const values = new FormData(form);
    const review = {
      name: String(values.get("name")).trim(),
      occasion: String(values.get("occasion") || "").trim(),
      rating: Number(values.get("rating")),
      quote: String(values.get("quote")).trim(),
    };

    const message = [
      "Customer feedback for Bhavi Cakes",
      `Name: ${review.name}`,
      `Rating: ${review.rating}/5 stars`,
      `Occasion: ${review.occasion || "Not specified"}`,
      `Feedback: ${review.quote}`,
    ].join("\n");
    const href = whatsappHref("feedback", message);

    if (!href) {
      status.textContent = "WhatsApp is not configured for this business. Please contact the bakery directly.";
      return;
    }

    status.textContent = "Opening WhatsApp with your feedback. Review it there, then tap Send.";
    window.location.assign(href);
  });
}

async function loadApprovedTestimonials() {
  if (!reviewsConfigured) return;

  try {
    const approvedReviews = await fetchApprovedReviews();
    renderStories([...testimonials, ...approvedReviews]);
  } catch (error) {
    const status = document.getElementById("review-load-status");
    status.textContent = "Approved customer reviews could not be loaded right now.";
    console.error("Could not load approved customer reviews.", error);
  }
}

function setupNav() {
  const header = document.querySelector(".site-header");
  const toggle = document.querySelector(".nav-toggle");
  const menu = document.getElementById("nav-menu");

  const setOpen = (open) => {
    menu.classList.toggle("is-open", open);
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
    toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    document.body.classList.toggle("nav-open", open);
  };

  toggle.addEventListener("click", () => setOpen(!menu.classList.contains("is-open")));
  menu.querySelectorAll("a").forEach((link) => link.addEventListener("click", () => setOpen(false)));
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape" || !menu.classList.contains("is-open")) return;
    setOpen(false);
    toggle.focus();
  });
  window.addEventListener("resize", () => {
    if (window.innerWidth > 980 && menu.classList.contains("is-open")) setOpen(false);
  });

  const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 8);
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  const links = [...menu.querySelectorAll('a[href^="#"]')];
  const sections = links
    .map((link) => document.querySelector(link.getAttribute("href")))
    .filter(Boolean);

  if ("IntersectionObserver" in window) {
    const spy = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          links.forEach((link) => {
            link.classList.toggle("is-current", link.getAttribute("href") === `#${entry.target.id}`);
          });
        });
      },
      { rootMargin: "-45% 0px -50% 0px", threshold: 0.01 },
    );
    sections.forEach((section) => spy.observe(section));
  }
}

function setupReveal() {
  const nodes = document.querySelectorAll(".section-intro, .pillars li, .steps li, .order-card, .timeline li, .contact-card, .map-slot");
  if (!("IntersectionObserver" in window) || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    nodes.forEach((node) => node.classList.add("is-in"));
    return;
  }
  nodes.forEach((node) => node.classList.add("reveal"));
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-in");
        observer.unobserve(entry.target);
      });
    },
    { threshold: 0.12 },
  );
  nodes.forEach((node) => observer.observe(node));
}

applySite();
renderMarquee();
renderCategories();
renderGallery();
renderStories();
setupStoryNavigation();
setupFeedbackForm();
loadApprovedTestimonials();
setupNav();
setupReveal();
