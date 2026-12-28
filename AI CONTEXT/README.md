# AI CONTEXT — Prueba técnica · Líder Técnico Java

Contexto de trabajo del hilo anterior, escrito para retomar en un hilo nuevo sin releer la conversación.
Actualizado: 2026-12-28. Idioma de trabajo y de todos los artefactos: **español**. Sin emojis en los entregables.

---

## 1. Qué existe y en dónde

Raíz del proyecto: `E:\java-springboot-banking-microservices-novatec-28dic2026` (repo Git en `main`, con remoto en GitHub). La carpeta `docs/` es la que publica GitHub Pages: **el nombre en plural es obligatorio**, porque Pages solo acepta `/` o `/docs`. Lleva `.nojekyll` para que Jekyll no procese `index.md` ni pise el `index.html`.

Publicado en GitHub Pages (fuente `main` / `docs`): <https://mcortesgranados.github.io/java-springboot-banking-microservices-novatec-28dic2026/>. El build que fallaba (`No such file or directory @ dir_chdir0 - /github/workspace/docs`) se debía a que el commit publicado aún tenía `doc/` en singular; se corrigió con el commit `2336a6c` (renombrado `doc/` → `docs/`, `.nojekyll` y rutas de `page.py`/`check.py`). El run `pages build and deployment` #2 terminó en `success` y las tres páginas respondían 200. La página de secuencia se publicó en el commit `0edcef6`: run #4 en `success` y las cuatro páginas responden 200 (comprobado el 2026-12-28). La página de estados se publicó en el commit `02d4a11`: run #6 en `success` y las cinco páginas responden 200 (comprobado el 2026-12-28). El modelo de datos se publicó en el commit `798bc54`: run #9 en `success` y las seis páginas responden 200 (comprobado el 2026-12-28).

| Archivo | Tamaño | Qué es |
|---|---|---|
| `docs/Prueba técnica Líder Técnico Java.pdf` | 48.944 B | Fuente original (5 páginas, Dec 16 2026, Martin). No se modifica. |
| `docs/index.html` | ~32 KB | Transcripción **literal** del PDF con el sistema de estilos de Technova. 62 identificadores. Incluye sección añadida `#uml` y enlaces a las cinco páginas de análisis. |
| `docs/index.md` | ~10 KB | Misma transcripción en Markdown, con los mismos 62 IDs (prefijos en negrita, `- [ ]` para VER). **Sin** los enlaces al análisis UML. |
| `docs/casos-de-uso.html` | ~104 KB | Análisis UML: 5 diagramas de casos de uso, 27 casos (UC-01…UC-27), actores, catálogo y trazabilidad. |
| `docs/diagrama-de-clases.html` | ~165 KB | Análisis UML: 6 diagramas de clases (dominio, hexagonal, transversales, Angular), decisiones de diseño, cobertura PA y RN. |
| `docs/diagrama-de-secuencia.html` | ~116 KB | Análisis UML: 4 diagramas de secuencia (crear con éxito, errores de creación, aprobación, evento e idempotencia), trazabilidad, participantes y decisiones. |
| `docs/diagrama-de-estados.html` | ~67 KB | Análisis UML: 3 máquinas de estados (`Solicitud`, `Producto` y el circuit breaker de PA-03), trazabilidad, tabla de estados y decisiones. |
| `docs/modelo-de-datos.html` | ~106 KB | Análisis UML: modelo de datos (DIA-02): tablas `producto`, `solicitud` y `evento_procesado` con columnas, tipos, índices y restricciones, el índice único parcial de RN-05 y la relación lógica entre las dos bases. |
| `AI CONTEXT/uml-build/` | 38 scripts Python | Generadores de las cinco páginas anteriores. **Cualquier cambio en los diagramas se hace aquí y se regenera** (ver §5). |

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
- `diagrama-de-secuencia.html`: `#como-leer` `#creacion` `#errores` `#aprobacion` `#evento` `#trazabilidad` `#participantes` `#decisiones`
- `diagrama-de-estados.html`: `#como-leer` `#solicitud` `#producto` `#circuito` `#trazabilidad` `#estados` `#decisiones`
- `modelo-de-datos.html`: `#como-leer` `#productos` `#solicitudes` `#relaciones` `#indices` `#rn-05` `#trazabilidad` `#decisiones`

---

## 3. Decisiones tomadas (no volver a discutirlas sin motivo)

1. **Estilos**: se copió el bloque `<style>` real de `https://technovasoftware.website/articulos/nexsys-de-colombia/` (paleta navy/blue/cyan, Georgia en títulos, sidebar `.doc-rail`, tarjetas `section`). Las páginas nuevas **reutilizan** ese `<style>` leyéndolo de `docs/index.html` (función `page.base_style()`), así que si cambia el index hay que regenerar.
2. **Marca**: no se incluyó el logo de Technova ni sus KPIs; el documento es de una prueba técnica de un banco. Sí se mantiene la estética.
3. **Numeración de diagramas**: 1 = vista general, 2 = productos, 3 = crear solicitud, 4 = aprobar/consultar/evento, 5 = transversales (casos de uso). En clases: 1-2 dominio, 3-4 hexagonal, 5 transversales, 6 Angular. En secuencia: 1 = crear con éxito (DIA-03), 2 = los tres errores de la creación, 3 = aprobación con revalidación, 4 = evento de desactivación e idempotencia. En estados: 1 = `Solicitud`, 2 = `Producto`, 3 = circuit breaker (PA-03). En modelo de datos: 1 = tabla `producto`, 2 = tablas `solicitud` y `evento_procesado`, 3 = relación entre las dos bases. El texto de las páginas cita esos números.
4. **Trazabilidad**: cada caso de uso cita requisitos con píldoras `.rid`; los PA-01, PA-09 y PA-10 no tienen caso de uso (no son funcionales) y se derivan al diagrama de clases / entrega.
5. **Supuestos de diseño asumidos** (declarados en las páginas, por si el entrevistador pregunta):
   - UC-06 Reactivar existe porque RN-04 lo implica.
   - RN-05 (un cliente no puede tener dos pendientes del mismo producto) → 409 **sin** crear registro + índice único parcial `(documento, codigo_producto) WHERE estado='PENDIENTE'`.
   - La aprobación **revalida** el catálogo (cubrimos COM-03 en creación y en aprobación).
   - Cada microservicio tiene su propio `Monto`/`Moneda` (sin librería compartida).
   - La caché se invalida con `@CacheEvict(allEntries = true)` (PA-02).
   - `Solicitud` guarda una instantánea `ProductoConsultado` en vez de una referencia.
   - El alta de un producto puede nacer ACTIVO o INACTIVO: PRD-01 incluye `estado` entre los datos de registro. Por eso la máquina de `Producto` empieza con un rombo de elección (y no con una flecha fija) y la de `Solicitud` también (`crear` termina PENDIENTE o RECHAZADA según `validar()`).
   - La máquina del circuito no está en el PDF: es la lectura de PA-03 con Resilience4j. Parámetros de diseño, configurables en `ResilienciaConfig`: ventana de 10 llamadas, umbral 50 %, 30 s en ABIERTO y 3 sondas en SEMI_ABIERTO. El circuit breaker envuelve la llamada con sus dos reintentos: la ventana cuenta llamadas lógicas, no intentos. Un 4xx cuenta como éxito (hubo respuesta); 5xx, error de conexión o timeout agotado cuentan como fallo.
   - La reactivación de `Producto` (UC-06) existe en el dominio y en el caso de uso (`reactivar()`), pero el `ProductoController` publicado en el diagrama de clases solo tiene cinco operaciones (POST, GET por código, GET con filtros, PUT, DELETE). La ruta HTTP de reactivación queda declarada como deuda en la página de estados.
   - **Modelo de datos**: motor PostgreSQL en dos bases, `ms_productos` y `ms_solicitudes`, con migraciones Flyway (`V1` crea, `V2` añade el índice parcial de RN-05 en solicitudes). Columnas en snake_case; el `eventoId` del diagrama de clases es la columna `evento_id`.
   - `producto.id` (uuid) es la PK técnica que genera el servicio; `codigo` es la clave de negocio con `UNIQUE`. `descripcion` va NOT NULL y `motivo_rechazo` es la única columna nullable de todo el modelo, atada al estado por `ck_solicitud_motivo`.
   - La instantánea `ProductoConsultado` se mapea como `@Embedded` en cinco columnas `producto_nombre`, `producto_moneda`, `producto_monto_minimo`, `producto_tasa_anual` y `producto_activo`; el `codigo` del objeto de valor no se duplica: es `codigo_producto`.
   - Los enums se guardan como `varchar` con CHECK de dominio; `numeric(19,2)` para montos, `numeric(5,2)` para la tasa, `timestamptz` para las fechas y `bigint` para `version`. Las longitudes de los `varchar` (20, 120, 500, 32) son valores de diseño.
   - Índices de apoyo: `ix_solicitud_documento (documento, creado_en DESC)` para el listado por cliente (SOL-03) e `ix_solicitud_producto (codigo_producto) WHERE estado = 'PENDIENTE'` para el UPDATE del evento (COM-02). `producto` no lleva más índices que la PK y el UNIQUE del código: el catálogo es pequeño y el listado sale de la caché.
   - Límite declarado: `documento` se guarda tal cual llega, sin normalizar; dos formatos del mismo documento serían dos clientes para RN-05.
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

Todo el HTML de `casos-de-uso.html`, `diagrama-de-clases.html`, `diagrama-de-secuencia.html`, `diagrama-de-estados.html` y `modelo-de-datos.html` es **generado**: no editar esos archivos a mano (se pierde al regenerar). Editar los scripts y ejecutar:

```powershell
cd "E:\java-springboot-banking-microservices-novatec-28dic2026\AI CONTEXT\uml-build"
python build_casos.py      # escribe docs\casos-de-uso.html
python build_clases.py     # escribe docs\diagrama-de-clases.html
python build_secuencia.py  # escribe docs\diagrama-de-secuencia.html
python build_estados.py    # escribe docs\diagrama-de-estados.html
python build_datos.py      # escribe docs\modelo-de-datos.html
python check.py            # enlaces/anclas, nº de SVG, filas del catálogo, mojibake
```

Para ver diagramas aislados: `python t_svg.py uc_d2` (clases y casos de uso), `python t_sd.py sd1 sd2 sd3 sd4` (secuencia), `python t_st.py st1 st2 st3` (estados) o `python t_er.py er1 er2 er3` (modelo de datos) → escriben HTML en `%TEMP%\umlbuild\`; capturar con Chrome (ver §6).

### Mapa de scripts

| Script | Contenido |
|---|---|
| `svgkit.py` | Primitivas: `cbox` (caja de clase con compartimentos), `usecase` (elipse), `actor`, `conn`, `label`, `note`, `legend`, `ell_edge`, `defs` (marcadores), `WARNINGS` (avisos de desbordamiento de texto). |
| `sdkit.py` | Primitivas de secuencia: `participant` (cabecera de línea de vida), `lifeline`, `act` (barra de activación), `msg` (mensaje/retorno), `selfmsg` (autollamada, `side='left'` para etiquetas largas), `frame`/`else_bar` (marcos `alt`), `band`, `mark` (commit/ack), `defs`. |
| `stkit.py` | Primitivas de estados: `state` (caja redondeada con nombre y línea de apoyo; `final=True` añade la diana), `initial`, `final_mark`, `choice` (rombo), `arrow`, `loop` (autotransición en arco sobre la caja), `tlabel` (etiqueta de transición por líneas, con tipos `t` disparador / `g` guarda / `e` efecto / `p` texto). Reutiliza `defs` de `sdkit`. |
| `ucrel.py` | `rel(a,b,...)` dibuja «include»/«extend» entre elipses con la punta correcta. |
| `uc_d1..d4.py` | Los 5 diagramas de casos de uso (`build(uid)` devuelve el `<svg>`). |
| `cd1..cd6.py` | Los 6 diagramas de clases. |
| `sd1..sd4.py` | Las 4 secuencias: crear con éxito, errores de creación, aprobación y evento idempotente. Cada una fija `W`, `H`, `XS` (centros de las líneas de vida) y las `y` de cada mensaje. |
| `st1..st3.py` | Las 3 máquinas de estados: `Solicitud`, `Producto` y circuit breaker. Cada una fija `W`, `H` y las coordenadas de estados, pseudostados, flechas y notas. |
| `erkit.py` | Primitivas de modelo de datos: `table` (caja de tabla con cabecera, filas de columna con marca `PK`/`UQ`/`UX`/`LOG`/`IX`/`CK`, separadores de grupo con etiqueta y compartimento de índices que decide solo si la definición cabe en la línea), `row_center` (y de una fila para anclar enlaces), `db_box` (contenedor de base con icono), `logical_link` (línea discontinua con marca de «uno» y pata de gallo), `legend`, `badge`, `mw` (ancho monoespaciado). |
| `er1..er3.py` | Las 3 figuras de datos: `producto` (figura 1), `solicitud` + `evento_procesado` (figura 2) y la relación lógica entre las dos bases (figura 3). |
| `htmlkit.py` | `rid()`, `table()`, `uml()` (figura + leyenda). |
| `page.py` | Plantilla de página: lee el `<style>` de `docs/index.html`, añade `EXTRA_CSS`, arma masthead/hero/rail/quick/footer y el JS de scroll-spy. **Ruta `DOC` hardcodeada** al proyecto. |
| `build_casos.py` / `build_clases.py` / `build_secuencia.py` / `build_estados.py` / `build_datos.py` | Textos de las secciones + tablas + llamadas a los `build()`. |
| `check.py` | Verificación estructural de las seis páginas. |
| `t_svg.py` / `t_sd.py` / `t_st.py` / `t_er.py` | Render aislado de un diagrama para revisarlo con Chrome. |

### Convenciones de los diagramas SVG

- `viewBox` con `width:100%` y `min-width:900px` dentro de `.uml{overflow-x:auto}` → en móvil hace scroll horizontal en vez de ilegible.
- Los IDs de marcadores van prefijados por `uid` (`uc1-open`, `cd3-tri`…) para que no choquen varios SVG en la misma página.
- Colores: agregado `#0b3d70`, objeto de valor `#0f766e`, enum `#e9f9f2`, puerto `#e8f2fb`, servicio `#0f4c8a`, adaptador `#3f4f63`, transversal/borde ámbar `#b45309`; include `#2f74ad`, extend `#b45309`.
- Las aristas de actor hacia una columna de elipses van **al punto más a la izquierda** (`cx-rx`), no a `ell_edge`: si no, la línea atraviesa la elipse de al lado.
- `svgkit.WARNINGS` avisa si un texto no cabe en su caja. Al generar, leer la salida: `WARNINGS:` debe salir vacío.

---

## 6. Verificación hecha y cómo repetirla

- `check.py`: 0 anclas rotas, 5 SVG en casos de uso, 6 en clases, 4 en secuencia, 3 en estados, 3 en modelo de datos, 27 filas de catálogo, 0 `mojibake`. El único aviso (`Prueba%20t...pdf` inexistente) es **falso positivo**: la ruta va URL-encoded; `urllib.parse.unquote` confirma que el PDF existe.
- `diagrama-de-secuencia.html` revisada con capturas: 4 SVG sin `WARNINGS`, página completa a 1440 px (`sec_full3.png`, alto real ≈ 9.950 px) y cada diagrama aislado a tamaño real (`shot_sd1..4.png`).
- `diagrama-de-estados.html` revisada con capturas: 3 SVG sin `WARNINGS`, diagramas aislados a tamaño real (`shot_st1_a.png`, `shot_st2_a.png`, `shot_st3_a.png`) y página completa a 1440 px (`est_full2.png`, alto real ≈ 7.100 px; barra de pie en 6.972–7.015 px; franjas `est_p_0..7.png`, `est_tail1.png`). Tarjeta 4 de `#uml` y masthead del index comprobados en `idx_est_uml2.png` e `idx_est_top.png`.
- `modelo-de-datos.html` revisada con capturas: 3 SVG sin `WARNINGS`, figuras aisladas a tamaño real (`shot2_er1..3.png`; el enlace de la figura 3 ampliado en `er3_zoom.png`) y página completa a 1440 px (`dat_full2.png`, 1440 × 12.000; el contenido termina en ≈ 9.320 px con la barra de pie; franjas `dat_p_0..8.png`, cola `dat_tail1.png`). Índice comprobado en `idx_dat_top.png` (masthead con «Modelo de datos»), `idx_dat_uml2.png` (tarjeta 5 de `#uml`) e `idx_dat_bot.png` (footer); cabecera de estados con el enlace nuevo en `est_dat_top.png`.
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
8. En secuencia, las autollamadas de la última línea de vida (Kafka, ProductoClienteRest) no caben a la derecha: `selfmsg(..., side='left')`. Las etiquetas de mensaje largas llevan un rectángulo blanco detrás que tapa la línea de vida o la barra que cruzan; es intencional.
9. Las etiquetas de las notas (`note()`): el ancho útil es `w - 22` y cada carácter pesa ≈ 5,78 px a 10,8. Si no cabe, recortar texto; `WARNINGS` lo avisa.
10. En estados, `tlabel()` pinta un rectángulo blanco detrás de cada etiqueta: si una flecha pasa por debajo, la tapa. Por eso las dos verticales de PENDIENTE a RECHAZADA van separadas (x=400 y x=560) y cada etiqueta se ancla al lado exterior de su flecha (`anchor='end'` / `'start'`). Si se mueve una caja, revisar que ninguna etiqueta cruce la flecha vecina.
11. Un estado final se marca con `state(..., final=True)` (diana en la esquina), no con un pseudostado de fin aparte: la página es más compacta y `esFinal()` se lee en la caja. Los estados que el PDF no pide no se dibujan.
12. En `erkit.table` la etiqueta del separador de grupo **no** se pasa a mayúsculas: se escribe ya en el caso deseado (`'IDENTIDAD'`, `'INSTANTÁNEA · ProductoConsultado'`). Si se forzara `upper()`, los nombres de clase saldrían como `PRODUCTOCONSULTADO`. El compartimento de índices decide solo si una definición cabe en la línea; a las largas se les pasa una lista de líneas.
13. En `er3`, el corredor entre los dos contenedores debe medir ≥ 220 px para que quepa la etiqueta de dos líneas (`codigo_producto = producto.codigo`) sin pisar los bordes; el enlace se ancla con `row_center` a la fila real de cada tabla. La pata de gallo va en el lado «muchos» y la marca perpendicular en el «uno».
14. Chrome lanzado dentro de un bucle `foreach` de PowerShell devuelve el control antes de escribir el PNG: ejecutar una captura por llamada (o esperar) y comprobar `Test-Path` antes de recortar.

---

## 8. Lo que queda pendiente

**Inmediato / deuda:**
- Sin `.gitattributes`: Git avisa de LF → CRLF en los `.md` y los `.py`. Cosmético.
- Regenerar capturas finales es opcional; no hay cambios visuales pendientes conocidos.

**Hecho el 2026-12-28 (no repetir):** GitHub Pages publicado desde `docs/` con `.nojekyll`; sitio verificado en línea. Página **`docs/diagrama-de-secuencia.html`** creada con `sdkit.py` + `sd1..sd4.py` + `build_secuencia.py`: 4 secuencias (creación con éxito DIA-03; tres errores de creación con marco `alt`; aprobación con revalidación y ramas 409/503; evento de desactivación con idempotencia y ramas primera entrega/reenvío). Enlazada desde `index.html` (masthead, rail, tarjeta 3 de `#uml`, footer), `casos-de-uso.html` (footer + viñeta en el diagrama 3/4) y `diagrama-de-clases.html` (masthead y footer). `check.py` incluye ya la cuarta página.

Página **`docs/diagrama-de-estados.html`** creada con `stkit.py` + `st1..st3.py` + `build_estados.py`: 3 máquinas (Solicitud con alta por rombo, aprobar, rechazar al revalidar y cierre por evento; Producto con alta por rombo, actualizar, desactivar y reactivar; circuit breaker CERRADO/ABIERTO/SEMI_ABIERTO), sección `#estados` y tabla de trazabilidad. Enlazada desde `index.html` (masthead, rail, tarjeta 4 de `#uml`, footer), `casos-de-uso.html` (footer + viñeta), `diagrama-de-clases.html` y `diagrama-de-secuencia.html` (footers y enlaces de cabecera; la frase que remitía la máquina del circuito al diagrama de clases 5 ahora apunta a `diagrama-de-estados.html#circuito`). `check.py` incluye las cinco páginas.

Página **`docs/modelo-de-datos.html`** (DIA-02) creada con `erkit.py` + `er1..er3.py` + `build_datos.py`: 3 figuras (tabla `producto` con sus 12 columnas, PK/UQ y 6 CHECK; tablas `solicitud` y `evento_procesado` con la instantánea `producto_*`, el índice único parcial de RN-05 y `ck_solicitud_motivo`; relación lógica entre las dos bases con pata de gallo y marca de «uno», sin FK), secciones `#indices` (16 índices y restricciones con la operación que los usa), `#rn-05` (recorrido de cinco inserciones sobre el mismo documento y producto + SQL de Flyway), `#trazabilidad` (20 requisitos) y `#decisiones` (10 pasos). Enlazada desde `index.html` (masthead, rail, tarjeta 5 de `#uml`, footer) y desde los footers de las otras cuatro páginas; `diagrama-de-estados.html` añade el enlace de cabecera «Modelo de datos →». `docs/index.md` lleva ya el bloque «Análisis y diseño en UML» con las cinco páginas. `check.py` incluye las seis páginas.

**Siguientes diagramas UML:**
1. **Diagrama de arquitectura / componentes** (DIA-01): los dos servicios, sus BD, el broker, el gateway y el frontend.

Cada uno, en su propio HTML en `docs/`, con el mismo patrón: `hero` + rail + `figure.uml` + tablas de trazabilidad, y **enlazado desde `index.html`** (grupo "Análisis y diseño · UML" del rail, `.links` del masthead, footer y la sección `#uml`). Recordar actualizar también `#uml` y, si aplica, la tarjeta de la página nueva.

**Ideas de contenido para la entrega real (no pedidas aún):** README.md del repo con los 8 puntos, colección Postman, `docker-compose.yml`, pipeline. Nada de eso se ha creado: el trabajo hasta ahora es solo documental.

---

## 9. Cómo retomar

1. Leer este README y abrir `docs/index.html` para ver el estado visual.
2. Para tocar un diagrama: editar `AI CONTEXT/uml-build/uc_d*.py`, `cd*.py`, `sd*.py`, `st*.py` o `er*.py` (coordenadas y textos están en los `build()`), regenerar con `build_casos.py` / `build_clases.py` / `build_secuencia.py` / `build_estados.py` / `build_datos.py`, y revisar que `WARNINGS` salga vacío y que `check.py` siga sin problemas.
3. Si el cambio es de estilo del index (no debería), reejecutar los cuatro builds: el `<style>` se copia en cada generación.
