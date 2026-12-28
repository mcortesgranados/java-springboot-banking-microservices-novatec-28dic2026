# -*- coding: utf-8 -*-
"""Shared page shell: reuses the exact <style> block of doc/index.html plus diagram/table additions."""
import os
import re

DOC = r"E:\java-springboot-banking-microservices-novatec-28dic2026\docs"


def base_style():
    s = open(os.path.join(DOC, 'index.html'), encoding='utf-8').read()
    return re.search(r'<style>(.*?)</style>', s, re.S).group(1).strip('\n')


EXTRA_CSS = """
  /* --- añadidos para las páginas de análisis y diseño --- */
  .uml { margin:.65rem 0 0; padding:.55rem .6rem .5rem; border:1px solid var(--line); border-radius:11px;
    background:linear-gradient(180deg,#fbfdff,#f4f9fd); overflow-x:auto; }
  .uml svg { display:block; width:100%; height:auto; min-width:900px; }
  .uml__cap { display:flex; justify-content:space-between; gap:.6rem; flex-wrap:wrap; margin:.45rem .15rem 0; color:var(--muted); font-size:.76rem; line-height:1.4; }
  .uml__cap b { color:var(--blue); }
  .uml__cap span { max-width:75ch; }

  .table-wrap { margin:.6rem 0 0; overflow-x:auto; border:1px solid var(--line); border-radius:11px; background:#fff; }
  table { width:100%; border-collapse:collapse; }
  th { padding:.5rem .6rem; border-bottom:1px solid var(--line); background:#f2f8fd; color:var(--blue); font-size:.66rem; font-weight:800; letter-spacing:.08em; text-align:left; text-transform:uppercase; vertical-align:bottom; white-space:nowrap; }
  td { padding:.5rem .6rem; border-bottom:1px solid #e8eff7; color:#2b3d53; font-size:.8rem; line-height:1.45; vertical-align:top; }
  tr:last-child td { border-bottom:none; }
  td code { white-space:nowrap; }
  td .rid { margin-right:0; }
  .table-wrap table.compact td, .table-wrap table.compact th { padding:.38rem .5rem; }
  table.matrix td, table.matrix th { text-align:center; }
  table.matrix td:first-child, table.matrix th:first-child { text-align:left; }
  table.matrix td:first-child { font-weight:700; color:var(--ink); }
  .mark { display:inline-block; min-width:1.15rem; border-radius:5px; background:#e8f4fb; color:var(--blue); font-size:.68rem; font-weight:800; line-height:1.5; padding:0 .22rem; }
  .mark--soft { background:#f1f5f9; color:#64748b; }
  .yes { color:#047857; font-weight:800; }

  .grid-cards { display:grid; grid-template-columns:repeat(auto-fit,minmax(14.5rem,1fr)); gap:.5rem; margin-top:.65rem; }
  .mini { border:1px solid var(--line); border-radius:11px; background:#fff; padding:.55rem .65rem .6rem; }
  .mini h4 { margin:0; font-size:.66rem; letter-spacing:.09em; }
  .mini .big { display:block; margin-top:.15rem; color:var(--ink); font-size:.9rem; font-weight:700; line-height:1.3; }
  .mini p { margin:.3rem 0 0; color:var(--muted); font-size:.8rem; line-height:1.45; }
  .dot { display:inline-block; width:.68rem; height:.68rem; margin-right:.32rem; border:1px solid rgba(9,30,66,.14); border-radius:3px; vertical-align:-.03rem; }

  .steps-n { display:grid; gap:.4rem; margin-top:.6rem; }
  .step-n { display:grid; grid-template-columns:1.55rem minmax(0,1fr); gap:.55rem; align-items:start; border:1px solid var(--line); border-radius:10px; background:#fff; padding:.45rem .6rem; }
  .step-n .n { display:grid; place-items:center; width:1.55rem; height:1.55rem; border-radius:50%; background:linear-gradient(135deg,#0b3d70,#0f766e); color:#a5f3fc; font-size:.72rem; font-weight:800; }
  .step-n p { margin:0; color:var(--ink); font-size:.84rem; line-height:1.45; }

  pre.sql { margin:.6rem 0 0; overflow-x:auto; border:1px solid #0b2a4a; border-radius:11px; background:#0b2a4a; padding:.6rem .8rem; color:#dbeafe; font-family:"Cascadia Mono","SFMono-Regular",Consolas,"Liberation Mono",Menlo,monospace; font-size:.74rem; line-height:1.6; }
  pre.sql .c { color:#7cc4e8; }
  pre.sql .k { color:#a5f3fc; font-weight:700; }
  @media (max-width:620px) { .uml { padding:.4rem; } .uml svg { min-width:820px; } }
"""


def _nav(rail):
    out = []
    for group, items in rail:
        out.append(f'          <span class="doc-rail__group">{group}</span>')
        for href, label in items:
            out.append(f'          <a href="{href}">{label}</a>')
    return '\n'.join(out)


def _quick(rail):
    out = []
    for _, items in rail:
        for href, label in items:
            if href.startswith('#'):
                out.append(f'        <a href="{href}">{label}</a>')
    return '\n'.join(out)


def page(slug, title, eyebrow, h1, lead, notices, badges, rail, sections, foot, rail_foot, extra_links='', extra_css='', brand='Análisis y diseño'):
    head_links = ['<a class="back" href="index.html">← Volver al índice</a>']
    if extra_links:
        head_links.append(extra_links)
    css = EXTRA_CSS.strip() + ('\n' + extra_css.strip() if extra_css else '')
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
{base_style()}
{css}
</style>
</head>
<body>
<main class="page">

  <header class="masthead">
    <span class="brand"><span>Prueba técnica · Líder Técnico Java · {brand}</span></span>
    <span class="links">
      {' '.join(head_links)}
    </span>
  </header>

  <section class="hero">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
    {''.join(f'<p class="notice">{n}</p>' for n in notices)}
    {''.join(f'<span class="badge">{b}</span>' for b in badges)}
  </section>

  <div class="doc-shell">
    <aside class="doc-rail" aria-label="Índice de la página">
      <div class="doc-rail__inner">
        <p class="doc-rail__title">Contenido</p>
        <nav class="doc-rail__nav">
{_nav(rail)}
        </nav>
        <p class="doc-rail__foot">{rail_foot}</p>
      </div>
    </aside>

    <div class="doc-main">

      <nav class="quick" aria-label="Índice de la página">
{_quick(rail)}
      </nav>

{chr(10).join(sections)}

    </div>
  </div>

  <footer class="footer">
    <p>{foot}</p>
  </footer>

</main>
<script>
  (function () {{
    var links = Array.prototype.slice.call(document.querySelectorAll('.doc-rail__nav a[href^="#"]'));
    if (!links.length || !('IntersectionObserver' in window)) return;
    var byId = {{}};
    links.forEach(function (a) {{
      var id = a.getAttribute('href').slice(1);
      var el = document.getElementById(id);
      if (el) byId[id] = a;
    }});
    var obs = new IntersectionObserver(function (entries) {{
      entries.forEach(function (e) {{
        if (!e.isIntersecting) return;
        var link = byId[e.target.id];
        if (!link) return;
        links.forEach(function (l) {{ l.classList.remove('is-active'); }});
        link.classList.add('is-active');
      }});
    }}, {{ rootMargin: '-8% 0px -72% 0px', threshold: 0 }});
    Object.keys(byId).forEach(function (id) {{ obs.observe(document.getElementById(id)); }});
  }})();
</script>
</body>
</html>
"""
