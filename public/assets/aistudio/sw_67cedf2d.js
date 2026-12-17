/* sw.js — Service Worker offline para UNI 2027-1 Labs (gestionado por scripts/update_labs_sw.py) */
const CACHE_VERSION = "uni-labs-v20261210-0dd8b1ed";

// BEGIN_PRECACHE_URLS
const PRECACHE_URLS = [
  "./index.html",
  "./lab-core.css",
  "./lab-core.js",
  "./manifest.webmanifest",
  "./icon.svg",
  "./icon-192.png",
  "./icon-512.png",
  "./apple-touch-icon.png",
  "./algebra_s15_sistemas_lineales_lab.html",
  "./aritmetica_s15_primos_euler_lab.html",
  "./fisica_s14_campo_potencial_lab.html",
  "./fisica_s14_energia_potencial_lab.html",
  "./fisica_s15_capacitores_lab.html",
  "./geometria_s14_triedro_t3p_lab.html",
  "./geometria_s15_poliedros_euler_lab.html",
  "./quimica_s14_equilibrio_le_chatelier_lab.html",
  "./quimica_s15_ph_titulacion_lab.html",
  "./trigonometria_s14_oblicuangulos_lab.html",
  "./trigonometria_s15_areas_triangulares_lab.html",
  "./vendor/katex/katex.min.css",
  "./vendor/katex/katex.min.js",
  "./vendor/katex/fonts/KaTeX_AMS-Regular.woff2",
  "./vendor/katex/fonts/KaTeX_Caligraphic-Bold.woff2",
  "./vendor/katex/fonts/KaTeX_Caligraphic-Regular.woff2",
  "./vendor/katex/fonts/KaTeX_Fraktur-Bold.woff2",
  "./vendor/katex/fonts/KaTeX_Fraktur-Regular.woff2",
  "./vendor/katex/fonts/KaTeX_Main-Bold.woff2",
  "./vendor/katex/fonts/KaTeX_Main-BoldItalic.woff2",
  "./vendor/katex/fonts/KaTeX_Main-Italic.woff2",
  "./vendor/katex/fonts/KaTeX_Main-Regular.woff2",
  "./vendor/katex/fonts/KaTeX_Math-BoldItalic.woff2",
  "./vendor/katex/fonts/KaTeX_Math-Italic.woff2",
  "./vendor/katex/fonts/KaTeX_SansSerif-Bold.woff2",
  "./vendor/katex/fonts/KaTeX_SansSerif-Italic.woff2",
  "./vendor/katex/fonts/KaTeX_SansSerif-Regular.woff2",
  "./vendor/katex/fonts/KaTeX_Script-Regular.woff2",
  "./vendor/katex/fonts/KaTeX_Size1-Regular.woff2",
  "./vendor/katex/fonts/KaTeX_Size2-Regular.woff2",
  "./vendor/katex/fonts/KaTeX_Size3-Regular.woff2",
  "./vendor/katex/fonts/KaTeX_Size4-Regular.woff2",
  "./vendor/katex/fonts/KaTeX_Typewriter-Regular.woff2"
];
// END_PRECACHE_URLS

function cleanCacheKey(url) {
  return url.origin + url.pathname;
}

async function toCleanResponse(response) {
  if (!response || !response.redirected) return response;
  const body = await response.blob();
  return new Response(body, {
    status: response.status,
    statusText: response.statusText,
    headers: response.headers
  });
}

async function matchWithCleanFallback(cache, request, url) {
  const direct = await cache.match(request, { ignoreSearch: true });
  if (direct) return direct;

  const path = url.pathname;
  if (path.endsWith("/")) {
    const idx = await cache.match(url.origin + path + "index.html", { ignoreSearch: true });
    if (idx) return idx;
  } else if (!/\.[a-z0-9]+$/i.test(path)) {
    const withHtml = await cache.match(url.origin + path + ".html", { ignoreSearch: true });
    if (withHtml) return withHtml;
  } else if (/\.html$/i.test(path)) {
    const noHtml = await cache.match(url.origin + path.replace(/\.html$/i, ""), { ignoreSearch: true });
    if (noHtml) return noHtml;
  }

  if (request.mode === "navigate") {
    const rootIdx = await cache.match("./index.html", { ignoreSearch: true });
    if (rootIdx) return rootIdx;
  }
  return null;
}

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(CACHE_VERSION)
      .then((cache) =>
        Promise.all(
          PRECACHE_URLS.map(async (rel) => {
            const res = await fetch(new Request(rel, { cache: "reload" }));
            if (!res.ok) throw new Error(`Precache failed (${res.status}): ${rel}`);
            const clean = await toCleanResponse(res);
            await cache.put(new URL(rel, self.location.href).href, clean);
          })
        )
      )
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(keys.filter((key) => key !== CACHE_VERSION).map((key) => caches.delete(key)))
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.startsWith("/cdn-cgi/")) return;

  const path = url.pathname;
  const isCacheFirst = /\.(woff2|png|svg|ico)$/i.test(path);

  if (isCacheFirst) {
    event.respondWith(
      caches.open(CACHE_VERSION).then(async (cache) => {
        const cached = await cache.match(event.request, { ignoreSearch: true });
        if (cached) return cached;
        const response = await fetch(event.request);
        if (response && response.ok) {
          const clean = await toCleanResponse(response);
          await cache.put(cleanCacheKey(url), clean.clone());
          return clean;
        }
        return response;
      })
    );
    return;
  }

  const isNetworkFirst =
    /\.(html|css|js|webmanifest)$/i.test(path) ||
    path.endsWith("/") ||
    !/\.[a-z0-9]+$/i.test(path) ||
    event.request.mode === "navigate";

  if (isNetworkFirst) {
    event.respondWith(
      caches.open(CACHE_VERSION).then(async (cache) => {
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), 3500);
        try {
          const response = await fetch(event.request, { signal: controller.signal });
          if (response && response.ok) {
            const clean = await toCleanResponse(response);
            await cache.put(cleanCacheKey(url), clean.clone());
            return clean;
          }
          if (response && response.status >= 500) {
            const cached = await matchWithCleanFallback(cache, event.request, url);
            if (cached) return cached;
          }
          return response;
        } catch (_err) {
          const cached = await matchWithCleanFallback(cache, event.request, url);
          if (cached) return cached;
          return new Response("Recurso no disponible sin conexión.", {
            status: 503,
            statusText: "Offline",
            headers: { "Content-Type": "text/plain; charset=utf-8" }
          });
        } finally {
          clearTimeout(timer);
        }
      })
    );
  }
});
