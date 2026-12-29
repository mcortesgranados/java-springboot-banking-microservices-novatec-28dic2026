# -*- coding: utf-8 -*-
"""Construye docs/plan-implementacion.html y docs/plan-implementacion.md desde plan_data.py."""
import io
import os
import re

import htmlkit as hk
import page
import plan_data as D

OUT_HTML = os.path.join(page.DOC, 'plan-implementacion.html')
OUT_MD = os.path.join(page.DOC, 'plan-implementacion.md')

CHIP = {D.HECHO: 'chip--done', D.CURSO: 'chip--wip', D.PEND: 'chip--todo'}

PLAN_CSS = """
  /* --- solo en la página del plan --- */
  .bar { display:block; height:.42rem; border-radius:999px; background:#e3edf7; overflow:hidden; }
  .bar > span { display:block; height:100%; border-radius:999px; background:linear-gradient(90deg,#0f766e,#22d3ee); }
  .bar--lg { height:.6rem; margin-top:.55rem; }
  .kpi .big { font-size:1.5rem; }
  .kpi-line { margin:.3rem 0 0; color:var(--muted); font-size:.78rem; }
  td .bar { min-width:5.5rem; max-width:9rem; margin-bottom:.22rem; }
  .table-wrap td:first-child { white-space:nowrap; }
  .chip { display:inline-block; border:1px solid transparent; border-radius:999px; padding:.08rem .5rem; font-size:.68rem; font-weight:800; letter-spacing:.02em; white-space:nowrap; }
  .chip--done { background:#e7f8f1; border-color:#a7e3cb; color:#047857; }
  .chip--wip { background:#fff7e6; border-color:#fbd38d; color:#b45309; }
  .chip--todo { background:#f1f5f9; border-color:#dbe4ee; color:#5b6b7f; }
  h3.block { display:flex; align-items:baseline; gap:.5rem; margin:1.5rem 0 0; padding-bottom:.3rem; border-bottom:2px solid var(--blue); font-family:Georgia,"Times New Roman",serif; font-size:1.02rem; letter-spacing:-.01em; }
  h3.block .rng { margin-left:auto; color:var(--muted); font-family:"Cascadia Mono","SFMono-Regular",Consolas,"Liberation Mono",Menlo,monospace; font-size:.7rem; font-weight:700; letter-spacing:.02em; }
  p.bdesc { margin:.35rem 0 0; color:var(--muted); font-size:.84rem; }
  h4.phase { display:flex; align-items:center; gap:.5rem; margin:1.15rem 0 0; color:var(--ink); font-size:.92rem; letter-spacing:0; text-transform:none; }
  h4.phase .fid { display:inline-block; border-radius:7px; background:linear-gradient(135deg,#0b3d70,#0f766e); color:#a5f3fc; font-size:.68rem; font-weight:800; padding:.12rem .42rem; }
  h4.phase .chip { margin-left:auto; }
  p.ph-obj { margin:.35rem 0 0; color:var(--ink); font-size:.86rem; }
  .phase-meta { display:grid; grid-template-columns:repeat(auto-fit,minmax(15rem,1fr)); gap:.4rem; margin-top:.5rem; }
  .phase-meta > div { border:1px solid var(--line); border-radius:10px; background:#fff; padding:.45rem .6rem; }
  .phase-meta h4 { margin:0; font-size:.62rem; letter-spacing:.09em; }
  .phase-meta p { margin:.2rem 0 0; color:var(--ink); font-size:.8rem; line-height:1.45; }
  .phase-meta .rid { margin-right:.15rem; }
  /* columnas nuevas de la tabla de tareas: detalle técnico y avance */
  #fases .table-wrap table.compact td, #fases .table-wrap table.compact th { padding:.34rem .42rem; }
  .tdet { min-width:16rem; max-width:20rem; font-size:.76rem; line-height:1.5; color:#2b3d53; }
  .ttask { min-width:10.5rem; max-width:13rem; }
  .tdone { min-width:10.5rem; max-width:13.5rem; }
  .tav { min-width:4.2rem; }
  .tav .bar { min-width:3.6rem; max-width:4.2rem; margin-bottom:.18rem; }
  .tav b { font-size:.74rem; color:var(--ink); font-variant-numeric:tabular-nums; }
"""


# --------------------------------------------------------------------------- utilidades


def chip(s):
    return f'<span class="chip {CHIP[s]}">{s}</span>'


def pct(n, d):
    return 0 if not d else int(round(100.0 * n / d))


def plural(n, uno, varios):
    return uno if n == 1 else varios


def cap(text):
    return text[:1].upper() + text[1:] if text else text


def bar(p, lg=False):
    cls = 'bar bar--lg' if lg else 'bar'
    return f'<span class="{cls}"><span style="width:{p}%"></span></span>'


def refs(rs):
    if not rs:
        return '<span class="mark mark--soft">—</span>'
    return ' '.join(f'<span class="rid">{r}</span>' for r in rs)


def flink(ids):
    """Lista de fases como enlaces a su sección: 'F1, F2' o '—'."""
    if not ids:
        return '—'
    return ', '.join(f'<a href="#{i.lower()}">{i}</a>' for i in ids)


def md(text):
    """Convierte el marcado mínimo de los datos (code, strong, br) a Markdown."""
    t = text.replace('<br>', ' ')
    t = re.sub(r'<a href="([^"]+)">(.*?)</a>', lambda m: '[' + m.group(2) + '](' + m.group(1) + ')', t)
    t = re.sub(r'<code>(.*?)</code>', lambda m: '`' + m.group(1) + '`', t)
    t = re.sub(r'<strong>(.*?)</strong>', lambda m: '**' + m.group(1) + '**', t)
    t = t.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
    t = re.sub(r'<[^>]+>', '', t)
    return t.replace('|', '\\|').strip()


def stats():
    tot = sum(len(f['tareas']) for f in D.FASES)
    h = sum(1 for f in D.FASES for t in f['tareas'] if t['s'] == D.HECHO)
    c = sum(1 for f in D.FASES for t in f['tareas'] if t['s'] == D.CURSO)
    return tot, h, c, tot - h - c


def fase_estado(f):
    est = [t['s'] for t in f['tareas']]
    if all(s == D.HECHO for s in est):
        return D.HECHO
    if any(s in (D.HECHO, D.CURSO) for s in est):
        return D.CURSO
    return D.PEND


def fase_cuentas(f):
    n = len(f['tareas'])
    h = sum(1 for t in f['tareas'] if t['s'] == D.HECHO)
    return n, h


def avance_total():
    """Porcentaje del plan: media del avance de las 81 tareas."""
    tareas = [t for f in D.FASES for t in f['tareas']]
    return 0 if not tareas else int(round(sum(t['a'] for t in tareas) / len(tareas)))


def fase_avance(f):
    """Porcentaje de una fase: media del avance de sus tareas."""
    n = len(f['tareas'])
    return 0 if not n else int(round(sum(t['a'] for t in f['tareas']) / n))


# --------------------------------------------------------------------------- secciones HTML


def s_tablero():
    tot, h, c, p = stats()
    tarjetas = [
        ('Tareas', tot, f'{len(D.FASES)} fases en {len(D.BLOQUES)} bloques'),
        ('Hechas', h, 'con su criterio de hecho cumplido'),
        ('En curso', c, 'empezadas sin cerrar'),
        ('Pendientes', p, 'sin empezar'),
    ]
    kpis = ''.join(
        f'<div class="mini kpi"><h4>{a}</h4><span class="big">{b}</span><p>{d}</p></div>' for a, b, d in tarjetas)
    filas = []
    av = avance_total()
    for f in D.FASES:
        n, fh = fase_cuentas(f)
        pp = fase_avance(f)
        filas.append([
            f'<a href="#{f["id"].lower()}"><strong>{f["id"]}</strong></a>',
            f['nombre'],
            str(n),
            bar(pp) + f'{fh}/{n} · {pp} %',
            chip(fase_estado(f)),
        ])
    return f"""
      <section id="tablero">
        <h2>Tablero de avance</h2>
        <p>El plan se sigue aquí. Cada tarea tiene un estado —pendiente, en curso o hecho—, un detalle técnico y un porcentaje de avance; el de la fase es la media de sus tareas y el del plan, la media de las {tot}. Cada fase tiene además una puerta de salida: el comando o la comprobación que tiene que pasar para darla por cerrada. La tabla de abajo se recalcula sola al regenerar la página.</p>
        <div class="grid-cards">{kpis}</div>
        {bar(av, lg=True)}
        <p class="kpi-line">{h} de {tot} tareas hechas · {av} % del plan · {c} en curso</p>
        {hk.table(['Fase', 'Nombre', 'Tareas', 'Avance', 'Estado'], filas, 'compact')}
        <div class="note"><strong>La primera fila del tablero que cambia es la única que importa hoy.</strong> El resto del plan está escrito para que la fase siguiente se pueda empezar sin volver a decidir nada: cada tarea dice qué archivo o clase produce, qué lleva dentro desde el punto de vista técnico y cómo se comprueba.</div>
      </section>
    """


def s_como():
    estados = [
        [chip(D.PEND), 'No se ha empezado. El criterio de la columna «Hecho cuando» no se cumple. Avance 0 %.'],
        [chip(D.CURSO), 'Hay trabajo hecho, pero el criterio no se cumple entero. Aporta su porcentaje parcial: 50 % por defecto, o el que fije <code>AVANCE</code> en <code>plan_detalle.py</code>.'],
        [chip(D.HECHO), 'El criterio se puede enseñar: una prueba que pasa, un comando que responde, un archivo que existe. Avance 100 %.'],
    ]
    return f"""
      <section id="como-usar">
        <h2>Cómo se registra el avance</h2>
        <p>El plan, el tablero y la bitácora salen del mismo archivo de datos. No se edita el HTML ni el .md a mano: se cambia el estado de la tarea y se regenera. Así el HTML, el .md y este tablero no pueden decir cosas distintas.</p>
        <div class="steps-n">
          <div class="step-n"><span class="n">1</span><p><strong>Se edita un solo archivo:</strong> <code>AI CONTEXT/uml-build/plan_data.py</code>. El estado de cada tarea es su último campo (<code>HECHO</code>, <code>CURSO</code> o <code>PEND</code>) y su porcentaje sale del estado (100, 50 o 0) o del mapa <code>AVANCE</code> de <code>plan_detalle.py</code>; cada avance se añade como una fila nueva al final de <code>BITACORA</code>.</p></div>
          <div class="step-n"><span class="n">2</span><p><strong>Se regenera:</strong> <code>python build_plan.py</code> escribe a la vez <code>docs/plan-implementacion.html</code> y <code>docs/plan-implementacion.md</code>, con el porcentaje, las barras y la bitácora ya calculados.</p></div>
          <div class="step-n"><span class="n">3</span><p><strong>Se comprueba y se publica:</strong> <code>python check.py</code> revisa enlaces y anclas; luego <code>git commit</code> y <code>git push</code>, y GitHub Pages publica la página en un minuto.</p></div>
          <div class="step-n"><span class="n">4</span><p><strong>Al cerrar una fase</strong> se anota en la bitácora la fecha, la fase, qué cambió y el commit, y se marca <code>HECHO</code> solo lo que tenga su evidencia.</p></div>
        </div>
        {hk.table(['Estado', 'Qué significa'], estados, 'compact')}
        <div class="lit">
          <ul>
            <li><strong>Una tarea no se marca hecha por estar escrita.</strong> Se marca cuando su criterio se puede enseñar en la entrevista: la prueba pasa, el comando responde o el archivo está.</li>
            <li><strong>Una fase se cierra cuando su puerta de salida pasa.</strong> El grafo de <a href="#orden">orden y dependencias</a> dice qué se puede empezar antes de cerrarla; el resto espera.</li>
            <li><strong>Lo que se corta no se borra.</strong> Una tarea que no se va a hacer queda pendiente, se anota en la bitácora y se declara en RD-08 y en §16.2 de la especificación.</li>
            <li><strong>Nada se renombra.</strong> Clases, tablas, rutas, estados y códigos de error son los de las páginas y la <a href="especificacion-implementacion.md">especificación</a>; si algo no encaja, se corrige el diseño, no el nombre.</li>
          </ul>
        </div>
        <pre class="sql">cd "E:\\java-springboot-banking-microservices-novatec-28dic2026\\AI CONTEXT\\uml-build"
python build_plan.py     <span class="c"># escribe docs/plan-implementacion.html y docs/plan-implementacion.md</span>
python check.py          <span class="c"># enlaces, anclas y estructura de las ocho páginas</span></pre>
      </section>
    """


def s_fases():
    out = ["""
      <section id="fases">
        <h2>Las 17 fases, una por una</h2>
        <p>Cada fase tiene un objetivo en una línea, de qué depende, qué requisitos cierra y su puerta de salida. Dentro, cada tarea dice qué entrega, el detalle técnico de lo que hay que construir, cómo se sabe que está hecha y qué porcentaje de avance lleva. Las referencias enlazan con las páginas de análisis y con la sección de la especificación que manda.</p>"""]
    for b in D.BLOQUES:
        out.append(f'        <h3 class="block" id="{b["id"]}">Bloque {b["n"]} · {b["t"]}<span class="rng">{b["rango"]}</span></h3>')
        out.append(f'        <p class="bdesc">{b["desc"]}</p>')
        for f in D.FASES:
            if f['b'] != b['id']:
                continue
            deps = flink(f['deps'])
            filas = [[
                f'<strong>{t["id"]}</strong>',
                f'<div class="ttask"><strong>{t["t"]}.</strong> Entregable: {t["e"]}.</div>',
                f'<div class="tdet">{t["d"]}</div>',
                f'<div class="tdone">{t["h"]}</div>',
                refs(t['r']),
                chip(t['s']),
                f'<div class="tav">{bar(t["a"])}<b>{t["a"]} %</b></div>',
            ] for t in f['tareas']]
            out.append(f'        <h4 class="phase" id="{f["id"].lower()}"><span class="fid">{f["id"]}</span> {f["nombre"]} {chip(fase_estado(f))}</h4>')
            out.append(f'        <p class="ph-obj">{f["objetivo"]}</p>')
            out.append('        <div class="phase-meta">'
                       f'<div><h4>Depende de</h4><p>{deps}</p></div>'
                       f'<div><h4>Puerta de salida</h4><p>{f["puerta"]}</p></div>'
                       f'<div><h4>Requisitos</h4><p>{refs(f["reqs"])}</p></div>'
                       f'<div><h4>Especificación</h4><p>{f["spec"]}</p></div>'
                       '</div>')
            out.append(hk.table(['ID', 'Tarea y entregable', 'Detalle técnico', 'Hecho cuando', 'Refs', 'Estado', 'Avance'], filas, 'compact'))
    out.append('      </section>')
    return '\n'.join(out)


def s_orden():
    pasos = ''.join(f'<div class="step-n"><span class="n">{i}</span><p><strong>{t}.</strong> {x}</p></div>'
                    for i, (t, x) in enumerate(D.PASOS, 1))
    filas = []
    for f in D.FASES:
        deps = flink(f['deps'])
        des = flink([g['id'] for g in D.FASES if f['id'] in g['deps']])
        filas.append([f'<a href="#{f["id"].lower()}"><strong>{f["id"]}</strong></a>', f['nombre'], deps, des])
    return f"""
      <section id="orden">
        <h2>Orden, dependencias y camino crítico</h2>
        <p>Las fases no son una lista: son un grafo. El camino crítico es la cadena que no se puede acortar; las demás fases pueden ir en paralelo con ella (el gateway, por ejemplo, solo necesita que exista el esqueleto para empezar).</p>
        <div class="steps-n">{pasos}</div>
        {hk.table(['Fase', 'Nombre', 'Depende de', 'Desbloquea'], filas, 'compact')}
      </section>
    """


def s_traz():
    filas = [[f'<strong>{c}</strong>', t, flink(f.split(', '))] for c, t, f in D.TRAZ]
    return f"""
      <section id="trazabilidad">
        <h2>Trazabilidad: cada requisito, en qué fase se cierra</h2>
        <p>Los códigos son los del PDF y las exigencias están resumidas de su texto. Los tres diagramas (DIA-01, DIA-02, DIA-03) ya están dibujados en esta publicación, y con ellos la vista física de <a href="despliegue.html">despliegue</a>: la fase F15 solo los enlaza o los copia al repositorio de la entrega, que es lo que pide VER-05.</p>
        {hk.table(['Requisito', 'Qué exige', 'Fase que lo cierra'], filas, 'compact')}
      </section>
    """


def s_bitacora():
    filas = [[b['f'], b['fase'], b['a'], b['e']] for b in reversed(D.BITACORA)]
    return f"""
      <section id="bitacora">
        <h2>Bitácora de avances</h2>
        <p>Una fila por avance, de la más reciente a la más antigua. Es el registro que se lee en la entrevista para contar qué se hizo y en qué orden; los estados del tablero son el resumen.</p>
        {hk.table(['Fecha', 'Fase', 'Avance', 'Evidencia'], filas, 'compact')}
        <div class="note"><strong>Al añadir una fila</strong> se escribe qué cambió, no qué se intentó. La evidencia es un commit, un archivo o un comando que se puede repetir.</div>
      </section>
    """


def s_recortes():
    filas = [[f'<strong>{a}</strong>', b, c, d] for a, b, c, d in D.RECORTES]
    return f"""
      <section id="recortes">
        <h2>Si el reloj aprieta: qué se recorta y en qué orden</h2>
        <p>El PDF pide unos mínimos obligatorios y once puntos adicionales opcionales (PC-02: no hace falta hacerlos todos). El orden de recorte va de menos a más: primero cae el pipeline, después el frontend y al final las pruebas de integración. Lo que no se recorta nunca es el canal REST, el canal de eventos ni el compose.</p>
        {hk.table(['Nivel', 'Qué entra', 'Qué se cae', 'Cómo se declara'], filas, 'compact')}
        <div class="note"><strong>Regla:</strong> un recorte se anuncia, no se esconde. Queda en la bitácora, en RD-08 y en §16.2 de la especificación, que es la lista de deuda declarada.</div>
      </section>
    """


# --------------------------------------------------------------------------- Markdown


def md_avance():
    tot, h, c, p = stats()
    filas = []
    for f in D.FASES:
        n, fh = fase_cuentas(f)
        pp = fase_avance(f)
        filas.append(f'| {f["id"]} | {md(f["nombre"])} | {n} | {fh}/{n} · {pp} % | {fase_estado(f)} |')
    return '\n'.join([
        '## Avance', '',
        'El porcentaje de cada tarea sale de su estado (hecho 100, en curso 50, pendiente 0) o del mapa `AVANCE` de `plan_detalle.py`; el de la fase es la media de sus tareas y el del plan, la media de las 81.', '',
        '| Fase | Nombre | Tareas | Avance | Estado |',
        '|---|---|---|---|---|',
        *filas, '',
        f'**Total:** {tot} tareas · {h} {plural(h, "hecha", "hechas")} · {c} en curso · {p} pendientes · {avance_total()} %.', '',
    ])


def md_como():
    return '\n'.join([
        '## Cómo se registra el avance', '',
        'El plan, el tablero y la bitácora salen del mismo archivo de datos. No se edita el HTML ni este .md a mano:',
        'se cambia el estado de la tarea y se regenera.', '',
        '1. Se edita `AI CONTEXT/uml-build/plan_data.py`. El estado de cada tarea es su último campo (`HECHO`, `CURSO` o `PEND`) y su porcentaje sale del estado (100, 50 o 0) o del mapa `AVANCE` de `plan_detalle.py`; cada avance se añade como una fila nueva al final de `BITACORA`.',
        '2. Se ejecuta `python build_plan.py`: escribe a la vez `docs/plan-implementacion.html` y `docs/plan-implementacion.md`.',
        '3. Se ejecuta `python check.py`, y luego `git commit` y `git push`.',
        '4. Al cerrar una fase se anota en la bitácora la fecha, la fase, qué cambió y el commit.', '',
        '| Estado | Qué significa |',
        '|---|---|',
        '| pendiente | No se ha empezado. El criterio de la columna «Hecho cuando» no se cumple. Avance 0 %. |',
        '| en curso | Hay trabajo hecho, pero el criterio no se cumple entero. Aporta su porcentaje parcial: 50 % por defecto, o el que fije `AVANCE` en `plan_detalle.py`. |',
        '| hecho | El criterio se puede enseñar: una prueba que pasa, un comando que responde, un archivo que existe. Avance 100 %. |', '',
        '- Una tarea no se marca hecha por estar escrita, sino cuando su criterio se puede enseñar.',
        '- Una fase se cierra cuando su puerta de salida pasa.',
        '- Lo que se corta no se borra: queda pendiente, se anota en la bitácora y se declara en RD-08 y en §16.2 de la especificación.',
        '- Nada se renombra: clases, tablas, rutas, estados y códigos de error son los de las páginas y la especificación.', '',
    ])


def md_fases():
    out = ['## Las 17 fases, una por una', '']
    for b in D.BLOQUES:
        out.append(f'### Bloque {b["n"]} · {b["t"]} ({b["rango"]})')
        out.append('')
        out.append(md(b['desc']))
        out.append('')
        for f in D.FASES:
            if f['b'] != b['id']:
                continue
            deps = ', '.join(f['deps']) if f['deps'] else '—'
            out.append(f'#### {f["id"]} · {md(f["nombre"])} — {fase_estado(f)}')
            out.append('')
            out.append(f'**Objetivo.** {md(f["objetivo"])}')
            out.append('')
            out.append(f'**Depende de.** {deps}')
            out.append('')
            out.append(f'**Puerta de salida.** {cap(md(f["puerta"]))}')
            out.append('')
            out.append(f'**Requisitos.** {", ".join(f["reqs"])}')
            out.append('')
            out.append(f'**Especificación.** {md(f["spec"])}')
            out.append('')
            out.append('| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |')
            out.append('|---|---|---|---|---|---|---|')
            for t in f['tareas']:
                out.append(f'| {t["id"]} | **{md(t["t"])}.** Entregable: {md(t["e"])}. | {md(t["d"])} | {md(t["h"])} | {", ".join(t["r"]) or "—"} | {t["s"]} | {t["a"]} % |')
            out.append('')
    return '\n'.join(out)


def md_orden():
    out = ['## Orden, dependencias y camino crítico', '']
    for i, (t, x) in enumerate(D.PASOS, 1):
        out.append(f'{i}. **{t}.** {md(x)}')
    out += ['', '| Fase | Nombre | Depende de | Desbloquea |', '|---|---|---|---|']
    for f in D.FASES:
        deps = ', '.join(f['deps']) if f['deps'] else '—'
        des = ', '.join(g['id'] for g in D.FASES if f['id'] in g['deps']) or '—'
        out.append(f'| {f["id"]} | {md(f["nombre"])} | {deps} | {des} |')
    out.append('')
    return '\n'.join(out)


def md_traz():
    out = ['## Trazabilidad: cada requisito, en qué fase se cierra', '',
           'Los códigos son los del PDF y las exigencias están resumidas de su texto. Los tres diagramas (DIA-01, DIA-02, DIA-03) ya están dibujados en esta publicación, y con ellos la vista física de [despliegue](despliegue.html): la fase F15 solo los enlaza o los copia al repositorio de la entrega, que es lo que pide VER-05.', '',
           '| Requisito | Qué exige | Fase que lo cierra |', '|---|---|---|']
    for c, t, f in D.TRAZ:
        out.append(f'| {c} | {t} | {f} |')
    out.append('')
    return '\n'.join(out)


def md_bitacora():
    out = ['## Bitácora de avances', '',
           'Una fila por avance. Es el registro que se lee en la entrevista para contar qué se hizo y en qué orden; los estados del tablero son el resumen.', '',
           '| Fecha | Fase | Avance | Evidencia |', '|---|---|---|---|']
    for b in reversed(D.BITACORA):
        out.append(f'| {b["f"]} | {b["fase"]} | {md(b["a"])} | {md(b["e"])} |')
    out.append('')
    return '\n'.join(out)


def md_recortes():
    out = ['## Si el reloj aprieta: qué se recorta y en qué orden', '',
           'El PDF pide unos mínimos obligatorios y once puntos adicionales opcionales (PC-02: no hace falta hacerlos todos). El orden de recorte va de menos a más: primero cae el pipeline, después el frontend y al final las pruebas de integración. Lo que no se recorta nunca es el canal REST, el canal de eventos ni el compose.', '',
           '| Nivel | Qué entra | Qué se cae | Cómo se declara |', '|---|---|---|---|']
    for a, b, c, d in D.RECORTES:
        out.append(f'| **{md(a)}** | {md(b)} | {md(c)} | {md(d)} |')
    out += ['', '**Regla:** un recorte se anuncia, no se esconde. Queda en la bitácora, en RD-08 y en §16.2 de la especificación, que es la lista de deuda declarada.', '']
    return '\n'.join(out)


def build_md():
    tot, h, c, p = stats()
    partes = [
        '# Plan de implementación por fases', '',
        '**Prueba técnica · Líder Técnico Java — catálogo de productos financieros y solicitudes de apertura**', '',
        f'Versión {D.VERSION} · {D.FECHA} · español · sin emojis', '',
        '---', '',
        'Este archivo y [plan-implementacion.html](plan-implementacion.html) se generan del mismo dato, `AI CONTEXT/uml-build/plan_data.py`, con `python build_plan.py`. El avance se registra allí; aquí no se edita nada a mano.', '',
        f'El plan ordena en {len(D.FASES)} fases y {tot} tareas lo que describe [especificacion-implementacion.md](especificacion-implementacion.md). Los nombres de clases, tablas, rutas, estados y códigos de error son los de esa especificación y los de las páginas de análisis.', '',
        '---', '',
        md_avance(),
        md_como(),
        md_fases(),
        md_orden(),
        md_traz(),
        md_bitacora(),
        md_recortes(),
    ]
    return '\n'.join(partes).rstrip() + '\n'


# --------------------------------------------------------------------------- HTML


def build_html():
    tot, h, c, p = stats()
    rail = [
        ('Avance', [('#tablero', 'Tablero de avance'), ('#bitacora', 'Bitácora')]),
        ('El plan', [('#como-usar', 'Cómo se registra el avance'), ('#fases', 'Las 17 fases'), ('#orden', 'Orden y dependencias'),
                     ('#trazabilidad', 'Trazabilidad'), ('#recortes', 'Si el reloj aprieta')]),
        ('Bloques', [(f'#{b["id"]}', f'{b["n"]} · {b["t"]} ({b["rango"]})') for b in D.BLOQUES]),
    ]
    sections = [s_tablero(), s_como(), s_fases(), s_orden(), s_traz(), s_bitacora(), s_recortes()]
    return page.page(
        slug='plan-implementacion',
        title='Plan de implementación por fases · Prueba técnica Líder Técnico Java',
        eyebrow='Ejecución · Plan de implementación por fases',
        h1=f'Plan de implementación: {len(D.FASES)} fases, {tot} tareas y un registro de avance',
        lead='La especificación dice qué construir; este plan dice en qué orden, con qué entregable y cómo se sabe que una tarea está terminada. Cada fase tiene una puerta de salida y cada tarea un criterio que se puede enseñar: una prueba que pasa, un comando que responde o un archivo que existe. El avance se anota en un solo archivo y se regenera en el HTML y en el .md a la vez.',
        notices=['<strong>Este plan se actualiza solo:</strong> el estado de las tareas y la bitácora viven en <code>AI CONTEXT/uml-build/plan_data.py</code>; <code>python build_plan.py</code> escribe esta página y su versión .md con el porcentaje y las barras ya calculados.',
                 'Los nombres de clases, tablas, rutas, estados y códigos de error son los de las páginas de análisis y la especificación: aquí no se renombra nada.'],
        badges=[f'{len(D.FASES)} fases', f'{tot} tareas', f'{len(D.BLOQUES)} bloques', f'{h} {plural(h, "hecha", "hechas")} · {p} pendientes'],
        rail=rail,
        sections=sections,
        foot='Plan de implementación · Prueba técnica Líder Técnico Java · Dec 16, 2026. <a href="index.html">Volver al índice</a> · <a href="casos-de-uso.html">Casos de uso</a> · <a href="diagrama-de-clases.html">Diagrama de clases</a> · <a href="diagrama-de-secuencia.html">Diagrama de secuencia</a> · <a href="diagrama-de-estados.html">Diagrama de estados</a> · <a href="modelo-de-datos.html">Modelo de datos</a> · <a href="arquitectura.html">Arquitectura</a> · <a href="despliegue.html">Despliegue</a> · <a href="especificacion-implementacion.md">Especificación (.md)</a> · <a href="plan-implementacion.md">Plan (.md)</a>.',
        rail_foot=f'Ejecución · Plan por fases<br>{len(D.FASES)} fases · {tot} tareas<br>{h} {plural(h, "hecha", "hechas")} · {avance_total()} %',
        extra_links='<a class="back" href="especificacion-implementacion.md">Especificación (.md)</a>',
        extra_css=PLAN_CSS,
        brand='Ejecución',
    )


if __name__ == '__main__':
    html = build_html()
    io.open(OUT_HTML, 'w', encoding='utf-8').write(html)
    print('written', OUT_HTML, len(html), 'chars')
    markdown = build_md()
    io.open(OUT_MD, 'w', encoding='utf-8').write(markdown)
    print('written', OUT_MD, len(markdown), 'chars')
