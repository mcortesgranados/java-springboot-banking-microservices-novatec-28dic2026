# AI CONTEXT — Prueba técnica · Líder Técnico Java

Contexto de trabajo del hilo anterior, escrito para retomar en un hilo nuevo sin releer la conversación.
Actualizado: 2026-12-28. Idioma de trabajo y de todos los artefactos: **español**. Sin emojis en los entregables.

---

## 1. Qué existe y en dónde

Raíz del proyecto: `E:\java-springboot-banking-microservices-novatec-28dic2026` (repo Git en `main`, con remoto en GitHub). La carpeta `docs/` es la que publica GitHub Pages: **el nombre en plural es obligatorio**, porque Pages solo acepta `/` o `/docs`. Lleva `.nojekyll` para que Jekyll no procese `index.md` ni pise el `index.html`.

Publicado en GitHub Pages (fuente `main` / `docs`): <https://mcortesgranados.github.io/java-springboot-banking-microservices-novatec-28dic2026/>. El build que fallaba (`No such file or directory @ dir_chdir0 - /github/workspace/docs`) se debía a que el commit publicado aún tenía `doc/` en singular; se corrigió con el commit `2336a6c` (renombrado `doc/` → `docs/`, `.nojekyll` y rutas de `page.py`/`check.py`). El run `pages build and deployment` #2 terminó en `success` y las tres páginas responden 200.

| Archivo | Tamaño | Qué es |
|---|---|---|
| `docs/Prueba técnica Líder Técnico Java.pdf` | 48.944 B | Fuente original (5 páginas, Dec 16 2026, Martin). No se modifica. |
| `docs/index.html` | ~30 KB | Transcripción **literal** del PDF con el sistema de estilos de Technova. 62 identificadores. Incluye sección añadida `#uml` y enlaces a las dos páginas de análisis. |
| `docs/index.md` | ~10 KB | Misma transcripción en Markdown, con los mismos 62 IDs (prefijos en negrita, `- [ ]` para VER). **Sin** los enlaces al análisis UML. |
| `docs/casos-de-uso.html` | ~104 KB | Análisis UML: 5 diagramas de casos de uso, 27 casos (UC-01…UC-27), actores, catálogo y trazabilidad. |
| `docs/diagrama-de-clases.html` | ~166 KB | Análisis UML: 6 diagramas de clases (dominio, hexagonal, transversales, Angular), decisiones de diseño, cobertura PA y RN. |
| `AI CONTEXT/uml-build/` | 19 scripts Python | Generadores de las dos páginas anteriores. **Cualquier cambio en los diagramas se hace aquí y se regenera** (ver §5). |

Los HTML son autocontenidos: CSS embebido, SVG inline, sin CDN ni recursos externos. Se abren con doble clic (`file://`).

---

## 2. Esquema de identificadores

### 2.1 Requisitos del PDF (62 IDs, en `index.html` y `index.md`)

| Prefijo | Significado | Rango |
|---|---|---|
| `PC` | Plazo y condiciones | PC-01…PC-04 |
| `PRD` | Microservicio de productos | PRD-01…PRD-05 |
| `SOL` | Microservicio de solicitudes | SOL-01…SOL-03 |
| `COM` | Comunicación entre microservicios (COM-03 es la nota de caída del catálogo) | COM-01…COM-03 |
| `RN` | Reglas de negocio | RN-01…RN-06 |
| `RT` | Requisitos técnicos obligatorios | RT-01…RT-07 |
| `PA` | Puntos adicionales | PA-01…PA-11 |
| `ENT` | Entrega (ENT-06 es el párrafo de instalación) | ENT-01…ENT-06 |
| `RD` | README (los 8 puntos) | RD-01…RD-08 |
| `DIA` | Diagramas exigidos | DIA-01…DIA-03 |
| `VER` | Lista de verificación | VER-01…VER-06 |

### 2.2 Casos de uso (solo en `casos-de-uso.html`)

| Rango | Grupo |
|---|---|
| UC-01…UC-06 | Catálogo de productos (UC-06 Reactivar se deduce de RN-04) |
| UC-07…UC-11 | Solicitudes de apertura |
| UC-12…UC-17 | Transversales (PA-05…PA-08, PA-11) |
| UC-18…UC-21 | Detalle de productos: include/extend |
| UC-22…UC-27 | Detalle de solicitudes: include/extend |

Total 27 (11 negocio + 6 transversales + 10 detalle).

### 2.3 Secciones (para enlaces profundos)

- `index.html`: `#plazo` `#contexto` `#productos` `#solicitudes` `#comunicacion` `#reglas` `#requisitos` `#adicionales` `#entrega` `#verificacion` `#sigue` `#uml`
- `casos-de-uso.html`: `#como-leer` `#general` `#actores` `#productos` `#solicitudes` `#transversales` `#catalogo` `#trazabilidad`
- `diagrama-de-clases.html`: `#como-leer` `#dominio-productos` `#dominio-solicitudes` `#hexagonal-productos` `#hexagonal-solicitudes` `#transversales` `#decisiones` `#pa` `#rn`

---

## 3. Decisiones tomadas (no volver a discutirlas sin motivo)

1. **Estilos**: se copió el bloque `<style>` real de `https://technovasoftware.website/articulos/nexsys-de-colombia/` (paleta navy/blue/cyan, Georgia en títulos, sidebar `.doc-rail`, tarjetas `section`). Las páginas nuevas **reutilizan** ese `<style>` leyéndolo de `docs/index.html` (función `page.base_style()`), así que si cambia el index hay que regenerar.
2. **Marca**: no se incluyó el logo de Technova ni sus KPIs; el documento es de una prueba técnica de un banco. Sí se mantiene la estética.
3. **Numeración de diagramas**: 1 = vista general, 2 = productos, 3 = crear solicitud, 4 = aprobar/consultar/evento, 5 = transversales (casos de uso). En clases: 1-2 dominio, 3-4 hexagonal, 5 transversales, 6 Angular. El texto de las páginas cita esos números.
4. **Trazabilidad**: cada caso de uso cita requisitos con píldoras `.rid`; los PA-01, PA-09 y PA-10 no tienen caso de uso (no son funcionales) y se derivan al diagrama de clases / entrega.
5. **Supuestos de diseño asumidos** (declarados en las páginas, por si el entrevistador pregunta):
   - UC-06 Reactivar existe porque RN-04 lo implica.
   - RN-05 (un cliente no puede tener dos pendientes del mismo producto) → 409 **sin** crear registro + índice único parcial `(documento, codigo_producto) WHERE estado='PENDIENTE'`.
   - La aprobación **revalida** el catálogo (cubrimos COM-03 en creación y en aprobación).
   - Cada microservicio tiene su propio `Monto`/`Moneda` (sin librería compartida).
   - La caché se invalida con `@CacheEvict(allEntries = true)` (PA-02).
   - `Solicitud` guarda una instantánea `ProductoConsultado` en vez de una referencia.
6. **Idioma y tono**: español, técnico, frases directas; sin superlativos ni relleno. Encabezados en`<h2>` con `class="sub"` cuando son secundarios.
7. **Git**: los commits se hacen y se suben a `origin/main` (GitHub). El commit `2336a6c` publica la carpeta `docs/` y activa GitHub Pages. Para publicar cualquier cambio de las páginas basta con commit + `git push origin main`; el build de Pages tarda ~1 minuto.

---

## 4. Sistema visual (resumen operativo)

- Variables CSS: `--navy:#071a35 --blue:#0f4c8a --cyan:#22d3ee --ink:#12223a --muted:#53647a --line:#d9e3ef --bg:#eff5fb --green:#047857`.
- Clases reutilizadas: `.page .masthead .brand .back .links .hero .eyebrow .lead .notice .badge .doc-shell .doc-rail__inner .doc-rail__nav .doc-rail__group .doc-rail__foot .doc-main .quick section .intro .rid .asks .ask .ask__n .ask__t .note .lit .checks .footer`.
- CSS añadido solo en las páginas nuevas (constante `EXTRA_CSS` en `uml-build/page.py`): `.uml`, `.uml__cap`, `.table-wrap`, `th/td`, `.matrix`, `.mark`, `.grid-cards`, `.mini`, `.dot`, `.steps-n`, `.step-n`.
- El index **no** tiene `.grid-cards`; por eso su sección `#uml` usa `.asks`/`.ask` como tarjetas.
- Rompe la rejilla a 980 px (sidebar oculta, aparece `.quick`) y a 620 px.

---

## 5. Cómo se generan las páginas

Todo el HTML de `casos-de-uso.html` y `diagrama-de-clases.html` es **generado**: no editar esos dos archivos a mano (se pierde al regenerar). Editar los scripts y ejecutar:

```powershell
cd "E:\java-springboot-banking-microservices-novatec-28dic2026\AI CONTEXT\uml-build"
python build_casos.py     # escribe doc\casos-de-uso.html
python build_clases.py    # escribe doc\diagrama-de-clases.html
python check.py           # enlaces/anclas, nº de SVG, filas del catálogo, mojibake
```

Para ver un diagrama aislado: `python t_svg.py uc_d2` → escribe `t_svg.html` en la carpeta actual; abrirlo y capturar con Chrome (ver §6).

### Mapa de scripts

| Script | Contenido |
|---|---|
| `svgkit.py` | Primitivas: `cbox` (caja de clase con compartimentos), `usecase` (elipse), `actor`, `conn`, `label`, `note`, `legend`, `ell_edge`, `defs` (marcadores), `WARNINGS` (avisos de desbordamiento de texto). |
| `ucrel.py` | `rel(a,b,...)` dibuja «include»/«extend» entre elipses con la punta correcta. |
| `uc_d1..d4.py` | Los 5 diagramas de casos de uso (`build(uid)` devuelve el `<svg>`). |
| `cd1..cd6.py` | Los 6 diagramas de clases. |
| `htmlkit.py` | `rid()`, `table()`, `uml()` (figura + leyenda). |
| `page.py` | Plantilla de página: lee el `<style>` de `docs/index.html`, añade `EXTRA_CSS`, arma masthead/hero/rail/quick/footer y el JS de scroll-spy. **Ruta `DOC` hardcodeada** al proyecto. |
| `build_casos.py` / `build_clases.py` | Textos de las secciones + tablas + llamadas a los `build()`. |
| `check.py` | Verificación estructural. |

### Convenciones de los diagramas SVG

- `viewBox` con `width:100%` y `min-width:900px` dentro de `.uml{overflow-x:auto}` → en móvil hace scroll horizontal en vez de ilegible.
- Los IDs de marcadores van prefijados por `uid` (`uc1-open`, `cd3-tri`…) para que no choquen varios SVG en la misma página.
- Colores: agregado `#0b3d70`, objeto de valor `#0f766e`, enum `#e9f9f2`, puerto `#e8f2fb`, servicio `#0f4c8a`, adaptador `#3f4f63`, transversal/borde ámbar `#b45309`; include `#2f74ad`, extend `#b45309`.
- Las aristas de actor hacia una columna de elipses van **al punto más a la izquierda** (`cx-rx`), no a `ell_edge`: si no, la línea atraviesa la elipse de al lado.
- `svgkit.WARNINGS` avisa si un texto no cabe en su caja. Al generar, leer la salida: `WARNINGS:` debe salir vacío.

---

## 6. Verificación hecha y cómo repetirla

- `check.py`: 0 anclas rotas, 5 SVG en casos de uso, 6 en clases, 27 filas de catálogo, 0 `mojibake`. El único aviso (`Prueba%20t...pdf` inexistente) es **falso positivo**: la ruta va URL-encoded; `urllib.parse.unquote` confirma que el PDF existe.
- Capturas con Chrome headless (ruta fija): `C:\Program Files\Google\Chrome\Application\chrome.exe --headless=new --disable-gpu --hide-scrollbars --user-data-dir=<perfil> --screenshot=<ruta absoluta> --window-size=1440,9000 "file:///E:/.../docs/xxx.html"`. Luego recortar con PIL por franjas para revisar.
- **Ojo**: Chrome headless en esta máquina no baja de ~500 px de ancho de layout; a 390 px se ve cortado incluso el `index.html` original. No es un bug de las páginas. La vista móvil se valida a 500 px.
- Capturas de referencia (temporales, en `C:\Users\user\AppData\Local\Temp\umlbuild\`): `p1_s*.png`, `p2_s*.png`, `idx_bottom3.png`, `m500.png`.

---

## 7. Errores ya cometidos y cómo evitarlos

1. **PowerShell no tiene heredocs** (`python - <<'PY'` falla) y las comillas anidadas en `python -c` se rompen. Para parches: usar la herramienta de edición o escribir un `.py` con `write` y ejecutarlo.
2. Un `types.py` ajeno en `%TEMP%` raíz ensombrecía el módulo estándar: **no ejecutar scripts Python desde la raíz de `%TEMP%`**, usar subcarpeta (`umlbuild`) y `Push-Location`.
3. Chrome a veces responde `Failed to write file ... Access is denied` y deja el PNG viejo: usar **ruta absoluta y nombre nuevo** en cada captura; comprobar `LastWriteTime`.
4. Los `note()` y las cajas tienen ancho fijo: si una línea excede, se sale del recuadro. `svgkit` avisa; recortar texto en vez de ensanchar a ciegas.
5. Un `extend` lleva la flecha hacia el **caso base** (`rel(extension, base)`); un `include`, hacia el **caso incluido**.
6. No usar `Move-Item` sin verificar; en este proyecto ya se movió `index.html` a `docs/` y no debe volver a la raíz.
7. Contar bien: 27 = 11 + 6 + 10. Ya se corrigió un "once de detalle" que era "diez".

---

## 8. Lo que queda pendiente

**Inmediato / deuda:**
- `docs/index.md` no enlaza a las páginas nuevas (solo el HTML). Si se quiere, añadir al final un bloque de 2 líneas.
- Sin `.gitattributes`: Git avisa de LF → CRLF en los `.md` y los `.py`. Cosmético.
- Regenerar capturas finales es opcional; no hay cambios visuales pendientes conocidos.

**Hecho el 2026-12-28 (no repetir):** GitHub Pages publicado desde `docs/` con `.nojekyll`; sitio verificado en línea (index, casos de uso y diagrama de clases).

**Siguientes diagramas UML (lo que pidió el usuario: "comencemos por…"):**
1. **Diagrama de secuencia** de creación de solicitud (equivale a DIA-03, y el más importante para la entrevista): Angular → Gateway → Solicitudes → Productos → BD, con los casos de error (producto inexistente, moneda, monto, 503 por circuit breaker) y el evento de desactivación.
2. **Diagrama de estados** de `Solicitud` (PENDIENTE → APROBADA / RECHAZADA) y de `Producto` (ACTIVO ⇄ INACTIVO).
3. **Modelo de datos / entidad-relación** de cada microservicio (DIA-02): tablas `producto`, `solicitud`, `evento_procesado`, índices y único parcial de RN-05.
4. **Diagrama de arquitectura / componentes** (DIA-01): los dos servicios, sus BD, el broker, el gateway y el frontend.
5. Opcional: **máquina de estados del circuito** (Resilience4j) y **secuencia del consumo idempotente** del evento.

Cada uno, en su propio HTML en `docs/`, con el mismo patrón: `hero` + rail + `figure.uml` + tablas de trazabilidad, y **enlazado desde `index.html`** (grupo "Análisis y diseño · UML" del rail, `.links` del masthead, footer y la sección `#uml`). Recordar actualizar también `#uml` y, si aplica, la tarjeta de la página nueva.

**Ideas de contenido para la entrega real (no pedidas aún):** README.md del repo con los 8 puntos, colección Postman, `docker-compose.yml`, pipeline. Nada de eso se ha creado: el trabajo hasta ahora es solo documental.

---

## 9. Cómo retomar

1. Leer este README y abrir `docs/index.html` para ver el estado visual.
2. Para tocar un diagrama: editar `AI CONTEXT/uml-build/uc_d*.py` o `cd*.py` (coordenadas y textos están en los `build()`), regenerar con `build_casos.py` / `build_clases.py`, y revisar que `WARNINGS` salga vacío y que `check.py` siga sin problemas.
3. Si el cambio es de estilo del index (no debería), reejecutar ambos builds: el `<style>` se copia en cada generación.
