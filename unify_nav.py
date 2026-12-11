#!/usr/bin/env python3
"""Unify the header of blog, contact and 404 pages with the home page (idempotent).

Replaces the simple <nav> (class="nav-logo") with the site header:
"FISCALIDADCANARIA · Grupo Alfisco" logo, Home/Blog links, language selector
and the free-consultation button. The language selector reads the page's
hreflang alternates; languages without a translation link to that language's
blog or home page.

Run after generate_blog_langs.py (it calls this script) or after adding a page.
"""
import os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
MARK = 'site-nav'

L = {
    'es': ('Inicio', 'Blog', 'Consulta gratuita', '/', '/blog/'),
    'en': ('Home', 'Blog', 'Free consultation', '/en/', '/en/blog/'),
    'de': ('Startseite', 'Blog', 'Kostenloses Gespräch', '/de/', '/de/blog/'),
    'it': ('Home', 'Blog', 'Consulenza gratuita', '/it/', '/it/blog/'),
    'fr': ('Accueil', 'Blog', 'Consultation gratuite', '/fr/', '/fr/blog/'),
}

CSS = """
/* site-nav: cabecera unificada con la portada */
nav.site-nav{gap:24px;flex-wrap:wrap}
.site-nav .brand{text-decoration:none;display:flex;flex-direction:column;align-items:center;gap:3px;white-space:nowrap}
.site-nav .brand:hover{text-decoration:none}
.site-nav .brand-title{font-family:'Cormorant Garamond',serif;font-size:19px;font-weight:600;letter-spacing:3px;color:var(--text)}
.site-nav .brand-title span{color:var(--gold)}
.site-nav .brand-sub{display:flex;align-items:center;gap:6px;font-size:9px;letter-spacing:2.5px;text-transform:uppercase;color:var(--muted);font-family:'Inter',sans-serif}
.site-nav .brand-sub img{height:16px;width:auto;opacity:.85;filter:brightness(1.15)}
.site-nav .nav-right{display:flex;align-items:center;gap:22px}
.site-nav .nav-link{font-size:12px;letter-spacing:1px;color:var(--muted);transition:color .3s}
.site-nav .nav-link:hover{color:var(--gold);text-decoration:none}
.site-nav .nav-langs{display:flex;border:1px solid var(--border)}
.site-nav .nav-langs a{font-size:9px;letter-spacing:1.5px;padding:7px 10px;color:var(--muted)}
.site-nav .nav-langs a:hover{color:var(--gold);text-decoration:none;background:rgba(201,168,76,.06)}
.site-nav .nav-langs a.active{background:var(--gold);color:var(--bg);font-weight:600}
@media(max-width:820px){.site-nav .nav-link{display:none}}
@media(max-width:560px){nav.site-nav{row-gap:10px;justify-content:center}.site-nav .brand-title{font-size:15px;letter-spacing:2px}.site-nav .nav-right{width:100%;justify-content:space-between;gap:12px}.article-wrap,.wrap{padding-top:150px!important}}
"""

SCRIPT = """<script>
/* site-nav: selector de idioma a partir de los hreflang de la página */
(function(){
  var box=document.querySelector('.site-nav .nav-langs');if(!box)return;
  var cur=box.getAttribute('data-cur'),fb={es:'/blog/',en:'/en/blog/',de:'/de/blog/',it:'/it/blog/',fr:'/fr/blog/'};
  if(box.getAttribute('data-fallback')==='home')fb={es:'/',en:'/en/',de:'/de/',it:'/it/',fr:'/fr/'};
  var alt={};document.querySelectorAll('link[rel="alternate"][hreflang]').forEach(function(l){alt[l.getAttribute('hreflang')]=l.getAttribute('href')});
  ['es','en','de','it','fr'].forEach(function(k){
    var a=document.createElement('a');a.textContent=k.toUpperCase();a.href=alt[k]||fb[k];a.hreflang=k;a.lang=k;
    if(k===cur){a.className='active';a.setAttribute('aria-current','true')}
    box.appendChild(a);
  });
})();
</script>
"""


def nav_html(lang, fallback):
    home_t, blog_t, cta_t, home, blog = L[lang]
    return (f'<nav class="{MARK}">\n'
            f'  <a href="{home}" class="brand" aria-label="Fiscalidad Canaria · Grupo Alfisco">'
            f'<span class="brand-title">FISCALIDAD<span>CANARIA</span></span>'
            f'<span class="brand-sub"><img src="/images/logo/alfisco.png" alt="" width="16" height="16"> Grupo Alfisco</span></a>\n'
            f'  <div class="nav-right">\n'
            f'    <a href="{home}" class="nav-link">{home_t}</a>\n'
            f'    <a href="{blog}" class="nav-link">{blog_t}</a>\n'
            f'    <div class="nav-langs" data-cur="{lang}" data-fallback="{fallback}"></div>\n'
            f'    <a href="/contacto/" class="nav-cta">{cta_t}</a>\n'
            f'  </div>\n'
            f'</nav>')


def process(path, fallback='blog'):
    s = open(path, encoding='utf-8').read()
    if f'class="{MARK}"' in s:
        return False
    m = re.search(r'<nav>\s*<a [^>]*class="nav-logo".*?</nav>', s, re.S)
    if not m:
        return False
    lm = re.search(r'<html lang="([a-z]{2})"', s)
    lang = lm.group(1) if lm and lm.group(1) in L else 'es'
    s = s[:m.start()] + nav_html(lang, fallback) + s[m.end():]
    s = s.replace('</style>', CSS + '</style>', 1)
    i = s.rfind('</body>')
    s = s[:i] + SCRIPT + s[i:]
    open(path, 'w', encoding='utf-8').write(s)
    return True


def main():
    n = 0
    for dirpath, _, files in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        if rel.startswith(('.git', 'raul', 'rl-', 'images')):
            continue
        for fn in files:
            if not fn.endswith('.html'):
                continue
            p = os.path.join(dirpath, fn)
            relp = os.path.relpath(p, ROOT)
            fb = 'home' if relp in ('contacto/index.html', '404.html') else 'blog'
            if process(p, fb):
                n += 1
                print('✓', relp)
    print(f'{n} páginas actualizadas')


if __name__ == '__main__':
    main()
