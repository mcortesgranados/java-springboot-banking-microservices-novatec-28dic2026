# AI CONTEXT — Prueba técnica · Líder Técnico Java

Contexto de trabajo del hilo anterior, escrito para retomar en un hilo nuevo sin releer la conversación.
Actualizado: 2026-12-28. Idioma de trabajo y de todos los artefactos: **español**. Sin emojis en los entregables.

---

## 1. Qué existe y en dónde

Raíz del proyecto: `E:\java-springboot-banking-microservices-novatec-28dic2026` (repo Git en `main`, con remoto en GitHub). La carpeta `docs/` es la que publica GitHub Pages: **el nombre en plural es obligatorio**, porque Pages solo acepta `/` o `/docs`. Lleva `.nojekyll` para que Jekyll no procese `index.md` ni pise el `index.html`.

Publicado en GitHub Pages (fuente `main` / `docs`): <https://mcortesgranados.github.io/java-springboot-banking-microservices-novatec-28dic2026/>. El build que fallaba (`No such file or directory @ dir_chdir0 - /github/workspace/docs`) se debía a que el commit publicado aún tenía `doc/` en singular; se corrigió con el commit `2336a6c` (renombrado `doc/` → `docs/`, `.nojekyll` y rutas de `page.py`/`check.py`). El run `pages build and deployment` #2 terminó en `success` y las tres páginas respondían 200. La página de secuencia se publicó en el commit `0edcef6`: run #4 en `success` y las cuatro páginas responden 200 (comprobado el 2026-12-28). La página de estados se publicó en el commit `02d4a11`: run #6 en `success` y las cinco páginas responden 200 (comprobado el 2026-12-28). El modelo de datos se publicó en el commit `798bc54`: run #9 en `success` y las seis páginas responden 200 (comprobado el 2026-12-28). La página de arquitectura se publicó en el commit `2290e3b` (run #11 en `success`); la corrección de la instantánea nullable, en `f4e4676` (run #12); la especificación en Markdown, en `b8572cc` (run #13); el README, en `a58e2ed` (run #14). Las siete páginas, `especificacion-implementacion.md` e `index.md` responden 200 (comprobado el 2026-12-28). El plan de implementación se publicó en el commit `ff6b908`: las ocho páginas, `plan-implementacion.md`, `especificacion-implementacion.md` e `index.md` responden 200 y todos los HTML enlazan ya el plan (comprobado el 2026-12-28). La página de despliegue y la figura 3 de arquitectura se publicaron en el commit `ec42d60`: las nueve páginas, `plan-implementacion.md`, `especificacion-implementacion.md` e `index.md` responden 200 y `despliegue.html` contiene «Nodos y artefactos» y `kafka-data` (comprobado el 2026-12-28). El README de esa pasada se subió en `fdc2885`.

| Archivo | Tamaño | Qué es |
|---|---|---|
| `docs/Prueba técnica Líder Técnico Java.pdf` | 48.944 B | Fuente original (5 páginas, Dec 16 2026, Martin). No se modifica. |
| `docs/index.html` | ~34 KB | Transcripción **literal** del PDF con el sistema de estilos de Technova. 62 identificadores. Incluye sección añadida `#uml` (8 tarjetas), enlaces a las siete páginas de análisis, al plan y a la especificación; el masthead lleva diez píldoras en una fila. |
| `docs/index.md` | ~11 KB | Misma transcripción en Markdown, con los mismos 62 IDs (prefijos en negrita, `- [ ]` para VER). Lleva al final los bloques «Análisis y diseño en UML» y «Plan de implementación» con enlaces. |
| `docs/casos-de-uso.html` | ~104 KB | Análisis UML: 5 diagramas de casos de uso, 27 casos (UC-01…UC-27), actores, catálogo y trazabilidad. |
| `docs/diagrama-de-clases.html` | ~165 KB | Análisis UML: 6 diagramas de clases (dominio, hexagonal, transversales, Angular), decisiones de diseño, cobertura PA y RN. |
| `docs/diagrama-de-secuencia.html` | ~116 KB | Análisis UML: 4 diagramas de secuencia (crear con éxito, errores de creación, aprobación, evento e idempotencia), trazabilidad, participantes y decisiones. |
| `docs/diagrama-de-estados.html` | ~67 KB | Análisis UML: 3 máquinas de estados (`Solicitud`, `Producto` y el circuit breaker de PA-03), trazabilidad, tabla de estados y decisiones. |
| `docs/modelo-de-datos.html` | ~110 KB | Análisis UML: modelo de datos (DIA-02): tablas `producto`, `solicitud` y `evento_procesado` con columnas, tipos, índices y restricciones (18, incluidos los dos CHECK de la instantánea), el índice único parcial de RN-05 y la relación lógica entre las dos bases. |
| `docs/arquitectura.html` | ~88 KB | Análisis UML: arquitectura (DIA-01): vista de componentes, los dos canales de comunicación (REST y eventos), paquetes y regla de dependencia (figura 3, PA-01), despliegue en docker compose, rutas, canales, contratos, contenedores y propiedades. 3 SVG. |
| `docs/despliegue.html` | ~62 KB | **Despliegue, la vista física** (extra, no lo pide el PDF): 2 figuras (nodos y artefactos con el host, la red del compose, los siete contenedores y los tres volúmenes; orden de arranque con `depends_on` y healthchecks), tabla de contenedores, tabla de variables, trazabilidad de 10 requisitos y 10 decisiones. 2 SVG. |
| `docs/especificacion-implementacion.md` | ~80 KB, 1.200 líneas | Especificación para la implementación: contratos de la API, dominio, reglas, flujos, DDL de Flyway, eventos, caché y resiliencia, estados, pruebas, frontend, compose y README de la entrega. Lo que las páginas no fijan va marcado como `(decisión)`; las diferencias con los diagramas están en su §16. |
| `docs/plan-implementacion.html` | ~157 KB | **Plan de implementación por fases** (ejecución, no UML): 17 fases y 81 tareas en 5 bloques, tablero de avance con barras, puerta de salida por fase, orden y dependencias, trazabilidad de 52 requisitos, bitácora y orden de recorte. La tabla de cada fase lleva siete columnas: ID, tarea y entregable, **detalle técnico** (≥300 caracteres por tarea), hecho cuando, refs, estado y **avance (%)**. Sin SVG. Se genera desde `plan_data.py` + `plan_detalle.py`. |
| `docs/plan-implementacion.md` | ~83 KB, 525 líneas | El mismo plan y el mismo avance en Markdown, generados en la misma ejecución: tablas de estado, fases con su tabla de tareas (con detalle técnico y avance), orden, trazabilidad, bitácora y recortes. |
| `AI CONTEXT/uml-build/` | 52 scripts Python | Generadores de las ocho páginas HTML anteriores y del plan (HTML y .md). **Cualquier cambio en los diagramas se hace aquí y se regenera** (ver §5). La especificación `.md` se escribe a mano; el plan y su `.md` se generan. `plan_detalle.py` guarda el detalle técnico de las 81 tareas y el mapa `AVANCE`. |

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
- `arquitectura.html`: `#como-leer` `#vista` `#comunicacion` `#paquetes` `#despliegue` `#trazabilidad` `#decisiones`
- `despliegue.html`: `#como-leer` `#nodos` `#arranque` `#contenedores` `#entorno` `#trazabilidad` `#decisiones`
- `plan-implementacion.html`: `#tablero` `#como-usar` `#fases` `#orden` `#trazabilidad` `#bitacora` `#recortes`; bloques `#b1`…`#b5` y una ancla por fase `#f0`…`#f16` (las tablas de `#orden` y `#trazabilidad` enlazan a ellas).

---

## 3. Decisiones tomadas (no volver a discutirlas sin motivo)

1. **Estilos**: se copió el bloque `<style>` real de `https://technovasoftware.website/articulos/nexsys-de-colombia/` (paleta navy/blue/cyan, Georgia en títulos, sidebar `.doc-rail`, tarjetas `section`). Las páginas nuevas **reutilizan** ese `<style>` leyéndolo de `docs/index.html` (función `page.base_style()`), así que si cambia el index hay que regenerar.
2. **Marca**: no se incluyó el logo de Technova ni sus KPIs; el documento es de una prueba técnica de un banco. Sí se mantiene la estética.
3. **Numeración de diagramas**: 1 = vista general, 2 = productos, 3 = crear solicitud, 4 = aprobar/consultar/evento, 5 = transversales (casos de uso). En clases: 1-2 dominio, 3-4 hexagonal, 5 transversales, 6 Angular. En secuencia: 1 = crear con éxito (DIA-03), 2 = los tres errores de la creación, 3 = aprobación con revalidación, 4 = evento de desactivación e idempotencia. En estados: 1 = `Solicitud`, 2 = `Producto`, 3 = circuit breaker (PA-03). En modelo de datos: 1 = tabla `producto`, 2 = tablas `solicitud` y `evento_procesado`, 3 = relación entre las dos bases. En arquitectura: 1 = vista de componentes (DIA-01), 2 = los dos canales de comunicación (REST y eventos), 3 = paquetes y regla de dependencia (PA-01). En despliegue: 1 = nodos y artefactos, 2 = orden de arranque. El texto de las páginas cita esos números.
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
   - `producto.id` (uuid) es la PK técnica que genera el servicio; `codigo` es la clave de negocio con `UNIQUE`. `descripcion` va NOT NULL. **Seis columnas admiten NULL**: `motivo_rechazo` (nulo salvo en RECHAZADA, `ck_solicitud_motivo`) y las cinco `producto_*`, que van juntas (`ck_solicitud_instantanea`: `num_nonnulls(...) IN (0,5)`) y solo faltan cuando el motivo es `PRODUCTO_NO_EXISTE` (`ck_solicitud_sin_producto`). El motivo: la secuencia 2 exige guardar RECHAZADA una solicitud cuyo producto no existe, y ahí no hay instantánea que copiar. La primera versión del modelo la tenía NOT NULL; se corrigió en `f4e4676`.
   - La instantánea `ProductoConsultado` se mapea como `@Embedded` en cinco columnas `producto_nombre`, `producto_moneda`, `producto_monto_minimo`, `producto_tasa_anual` y `producto_activo`; el `codigo` del objeto de valor no se duplica: es `codigo_producto`.
   - Los enums se guardan como `varchar` con CHECK de dominio; `numeric(19,2)` para montos, `numeric(5,2)` para la tasa, `timestamptz` para las fechas y `bigint` para `version`. Las longitudes de los `varchar` (20, 120, 500, 32) son valores de diseño.
   - Índices de apoyo: `ix_solicitud_documento (documento, creado_en DESC)` para el listado por cliente (SOL-03) e `ix_solicitud_producto (codigo_producto) WHERE estado = 'PENDIENTE'` para el UPDATE del evento (COM-02). `producto` no lleva más índices que la PK y el UNIQUE del código: el catálogo es pequeño y el listado sale de la caché.
   - Límite declarado: `documento` se guarda tal cual llega, sin normalizar; dos formatos del mismo documento serían dos clientes para RN-05.
   - **Arquitectura (página `arquitectura.html` y §1–§3, §9, §10 y §14 de la especificación)**: puertos de diseño (gateway 8080, ms-productos 8081, ms-solicitudes 8082, frontend 4200, PostgreSQL 5432 por base, Kafka 9092); contenedores `frontend`, `api-gateway`, `ms-productos`, `ms-solicitudes`, `db-productos`, `db-solicitudes`, `kafka`; rutas estáticas del gateway (sin Eureka ni Consul); la llamada REST entre servicios va directa a `http://ms-productos:8081` con *token relay* (Autorización reenviada) y `X-Correlation-Id`; por eso `GET /api/productos/{codigo}` admite ASESOR además de ADMINISTRADOR y CLIENTE; JWT HS256 con `JWT_SECRET` y `JWT_ISSUER` para que el compose arranque sin proveedor de identidad; Kafka en KRaft de un nodo, topic `productos.eventos`, grupo `ms-solicitudes`, clave `codigoProducto`.
   - **Decisiones de implementación que fija la especificación `.md`** (todas marcadas `(decisión)` o listadas en su §16): catálogo de códigos de error con `ErrorRespuesta(codigo, mensaje, correlationId)`; `DELETE` idempotente (204 sin evento si ya estaba inactivo); aprobación con revalidación fallida → 200 con RECHAZADA; la idempotencia se implementa con `insert into evento_procesado ... on conflict (evento_id) do nothing` (un INSERT que viola la PK aborta la transacción en PostgreSQL); `IdempotenciaStore.procesarUnaVez` recibe también `productoId`; `Solicitud.actualizarInstantanea(ProductoConsultado)` refresca la instantánea al revalidar; `ProductoCatalogoPort.obtenerProducto` devuelve `ProductoConsultado` (anulable si 404); `ValidadorSolicitud.validar` devuelve `Optional<MotivoRechazo>`; los UPDATE masivos incrementan `version`.
   - Los diagramas se copian a la entrega en `docs/diagramas/` (VER-05): DIA-01 = arquitectura, DIA-02 = modelo de datos, DIA-03 = diagrama 1 de secuencia.
   - **Vista física (página `despliegue.html`, extra)**: el PDF no la pide, pero es la que se juega RT-06 y VER-02. Siete contenedores, solo 4200 y 8080 publicados, tres volúmenes nombrados, healthchecks en las dos bases (`pg_isready`, 5 s, 20 intentos) y en los dos servicios (`wget` a `/actuator/health`, 10 s, 12 intentos); el gateway, el frontend y Kafka no llevan healthcheck porque nadie los espera (`frontend` depende de `api-gateway` con `service_started`; `kafka` se usa con `service_started`). Kafka KRaft de un nodo con la auto-creación desactivada y el topic creado por `NewTopic` en ms-productos. Imágenes multi-etapa: `maven:3.9-eclipse-temurin-17` → `eclipse-temurin:17-jre-alpine`, y `node:20-alpine` → `nginx:1.27-alpine` en el frontend.
6. **Idioma y tono**: español, técnico, frases directas; sin superlativos ni relleno. Encabezados en`<h2>` con `class="sub"` cuando son secundarios.
7. **Git**: los commits se hacen y se suben a `origin/main` (GitHub). El commit `2336a6c` publica la carpeta `docs/` y activa GitHub Pages. Para publicar cualquier cambio de las páginas basta con commit + `git push origin main`; el build de Pages tarda ~1 minuto.
8. **Plan de implementación**: `docs/plan-implementacion.html` y `docs/plan-implementacion.md` son **generados** por `build_plan.py` desde `plan_data.py`; no se editan a mano. El avance se registra cambiando el estado de la tarea (`HECHO`, `CURSO`, `PEND`) y añadiendo una fila a `BITACORA`, y se regenera. El plan no es un diagrama: no lleva SVG y su CSS propio (`PLAN_CSS` en `build_plan.py`) se pasa por el parámetro `extra_css` de `page.page()`. El plan numera 17 fases (F0…F16) en 5 bloques y 81 tareas (F0-T1 … F16-T5); el orden de recorte está en su sección `#recortes`.
   - **Detalle técnico y avance por tarea** (añadido el 2026-12-28): cada tarea tiene `t['d']` (texto técnico de ≥300 caracteres, en `plan_detalle.py`) y `t['a']` (porcentaje 0…100). El avance se deriva del estado —`HECHO` 100, `CURSO` 50, `PEND` 0— salvo que la tarea esté en el mapa `AVANCE` de `plan_detalle.py` (avance parcial a mano). `plan_data.py` pega `d` y `a` a cada ficha al cargar el módulo. El porcentaje de una fase (`fase_avance`) y el del plan (`avance_total`) son la media de los avances de sus tareas, no el cociente de hechas; con los estados actuales coinciden (1/81 = 1 %). El HTML pinta la columna «Avance» con barra y cifra (`bar()` + `<b>n %</b>`) y la tabla de tareas pasa a 7 columnas: ID, Tarea y entregable, Detalle técnico, Hecho cuando, Refs, Estado, Avance. El `.md` lleva las mismas 7 columnas.

---

## 4. Sistema visual (resumen operativo)

- Variables CSS: `--navy:#071a35 --blue:#0f4c8a --cyan:#22d3ee --ink:#12223a --muted:#53647a --line:#d9e3ef --bg:#eff5fb --green:#047857`.
- Clases reutilizadas: `.page .masthead .brand .back .links .hero .eyebrow .lead .notice .badge .doc-shell .doc-rail__inner .doc-rail__nav .doc-rail__group .doc-rail__foot .doc-main .quick section .intro .rid .asks .ask .ask__n .ask__t .note .lit .checks .footer`.
- CSS añadido solo en las páginas nuevas (constante `EXTRA_CSS` en `uml-build/page.py`): `.uml`, `.uml__cap`, `.table-wrap`, `th/td`, `.matrix`, `.mark`, `.grid-cards`, `.mini`, `.dot`, `.steps-n`, `.step-n`.
- El plan añade su propio `PLAN_CSS` por el parámetro `extra_css` (`.bar`, `.chip`, `.phase-meta`, `h4.phase`, `td:first-child` sin salto); no vive en `EXTRA_CSS` para no engordar las demás páginas. `despliegue.html` no añade CSS.
- El index **no** tiene `.grid-cards`; por eso su sección `#uml` usa `.asks`/`.ask` como tarjetas.
- Rompe la rejilla a 980 px (sidebar oculta, aparece `.quick`) y a 620 px.

---

## 5. Cómo se generan las páginas

Todo el HTML de `casos-de-uso.html`, `diagrama-de-clases.html`, `diagrama-de-secuencia.html`, `diagrama-de-estados.html`, `modelo-de-datos.html`, `arquitectura.html`, `despliegue.html` y `plan-implementacion.html` es **generado**: no editar esos archivos a mano (se pierde al regenerar). Editar los scripts y ejecutar:

```powershell
cd "E:\java-springboot-banking-microservices-novatec-28dic2026\AI CONTEXT\uml-build"
python build_casos.py      # escribe docs\casos-de-uso.html
python build_clases.py     # escribe docs\diagrama-de-clases.html
python build_secuencia.py  # escribe docs\diagrama-de-secuencia.html
python build_estados.py    # escribe docs\diagrama-de-estados.html
python build_datos.py      # escribe docs\modelo-de-datos.html
python build_arquitectura.py  # escribe docs\arquitectura.html
python build_despliegue.py # escribe docs\despliegue.html
python build_plan.py       # escribe docs\plan-implementacion.html y docs\plan-implementacion.md
python check.py            # enlaces/anclas, nº de SVG, filas del catálogo, mojibake
```

Para ver diagramas aislados: `python t_svg.py uc_d2` (clases y casos de uso), `python t_sd.py sd1 sd2 sd3 sd4` (secuencia), `python t_st.py st1 st2 st3` (estados), `python t_er.py er1 er2 er3` (modelo de datos), `python t_ar.py ar1 ar2 ar3` (arquitectura) o `python t_dep.py dep1 dep2` (despliegue) → escriben HTML en `%TEMP%\umlbuild\`; capturar con Chrome (ver §6).

La especificación `docs/especificacion-implementacion.md` **no se genera**: se escribe a mano y se revisa contra las páginas. Si cambia un nombre en un diagrama, hay que corregirlo también en el `.md` (y al revés).

El plan **sí** se genera, y en dos formatos a la vez: `plan_data.py` es el dato (fases, tareas, estados, bitácora, trazabilidad, recortes), `plan_detalle.py` es el detalle técnico y el mapa de avance por tarea, y `build_plan.py` escribe `docs/plan-implementacion.html` y `docs/plan-implementacion.md`. Para registrar avance se cambia el estado de la tarea en `plan_data.py` (último campo de `T(...)`: `HECHO`, `CURSO` o `PEND`), se añade la fila a `BITACORA` y se ejecuta `python build_plan.py`. Si se quiere un porcentaje parcial distinto del derivado del estado, se añade la tarea a `AVANCE` en `plan_detalle.py`. No se edita ninguno de los dos archivos de salida.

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
| `arkit.py` | Primitivas de arquitectura: `box` (caja de componente con cabecera de color, estereotipo, píldora de puerto y líneas mono), `db` (cilindro de base o de broker), `arrow`, `lab` (etiqueta con fondo), `card` (tarjeta de canal), `code` (tarjeta de código oscura), `legend_row`, `chip` y `layer` (caja de capa con su ruta y fichas de lo que contiene), `defs`. Ojo: los rellenos degradados usan el `uid` que recibe `box`; hay que pasárselo. |
| `ar1..ar3.py` | Las 3 figuras de arquitectura: vista de componentes (DIA-01), los dos canales de comunicación (REST y eventos) y los paquetes con su regla de dependencia (PA-01). |
| `depkit.py` | Primitivas de despliegue: `node` (nodo UML en perspectiva con estereotipo y líneas mono; devuelve svg y alto), `volume` (cilindro de volumen), `frame` (marco `«device»` o `«network»`), `sbox` (caja del orden de arranque), `arrow`, `lab`. |
| `dep1..dep2.py` | Las 2 figuras de despliegue: nodos y artefactos (host, red del compose, siete contenedores, tres volúmenes, notas) y orden de arranque (cuatro columnas con los `depends_on`). |
| `t_dep.py` | Render aislado de un diagrama de despliegue. |
| `htmlkit.py` | `rid()`, `table()`, `uml()` (figura + leyenda). |
| `page.py` | Plantilla de página: lee el `<style>` de `docs/index.html`, añade `EXTRA_CSS`, arma masthead/hero/rail/quick/footer y el JS de scroll-spy. Acepta `extra_css` (solo el plan lo usa) y `brand` (el texto que sigue a «Líder Técnico Java» en la marca: «Análisis y diseño» por defecto, «Ejecución» en el plan). **Ruta `DOC` hardcodeada** al proyecto. |
| `build_casos.py` / `build_clases.py` / `build_secuencia.py` / `build_estados.py` / `build_datos.py` / `build_arquitectura.py` / `build_despliegue.py` | Textos de las secciones + tablas + llamadas a los `build()`. |
| `plan_data.py` | **Datos del plan**: `BLOQUES` (5), `FASES` (17, cada una con objetivo, `deps`, `reqs`, `spec`, `puerta` y `tareas`), `BITACORA`, `TRAZ` (52 requisitos) y `RECORTES`. Los estados son `HECHO` / `CURSO` / `PEND`. Al cargar, pega a cada tarea su detalle (`t['d']`, de `plan_detalle.py`) y su avance (`t['a']` = `AVANCE[id]` o 100/50/0 según el estado). |
| `plan_detalle.py` | **Detalle técnico por tarea** (añadido el 2026-12-28): `DETALLE` (81 textos, uno por tarea, de 336 a 508 caracteres; mínimo exigido 300) y `AVANCE` (mapa opcional id → % para avances parciales a mano; vacío hoy). Se importa desde `plan_data.py`. Texto plano en español, sin `|`, `<` ni `>` sueltos; admite el mismo marcado mínimo que `plan_data.py`. |
| `build_plan.py` | **Generador del plan**: `build_html()` y `build_md()` sobre `plan_data.py`; `PLAN_CSS` (barras, chips, cajas de fase, `td:first-child` sin salto, y las clases de las columnas nuevas: `.tdet`, `.ttask`, `.tdone`, `.tav`, más el ajuste de padding de `#fases`); convierte el marcado mínimo de los datos a Markdown con `md()`. Calcula el avance con `avance_total()` y `fase_avance()` (media de los avances de las tareas), el estado por fase y el grafo inverso (`desbloquea`). |
| `check.py` | Verificación estructural de las nueve páginas (incluye `despliegue.html` y el plan). |
| `t_svg.py` / `t_sd.py` / `t_st.py` / `t_er.py` / `t_ar.py` | Render aislado de un diagrama para revisarlo con Chrome. |

### Convenciones de los diagramas SVG

- `viewBox` con `width:100%` y `min-width:900px` dentro de `.uml{overflow-x:auto}` → en móvil hace scroll horizontal en vez de ilegible.
- Los IDs de marcadores van prefijados por `uid` (`uc1-open`, `cd3-tri`…) para que no choquen varios SVG en la misma página.
- Colores: agregado `#0b3d70`, objeto de valor `#0f766e`, enum `#e9f9f2`, puerto `#e8f2fb`, servicio `#0f4c8a`, adaptador `#3f4f63`, transversal/borde ámbar `#b45309`; include `#2f74ad`, extend `#b45309`.
- Las aristas de actor hacia una columna de elipses van **al punto más a la izquierda** (`cx-rx`), no a `ell_edge`: si no, la línea atraviesa la elipse de al lado.
- `svgkit.WARNINGS` avisa si un texto no cabe en su caja. Al generar, leer la salida: `WARNINGS:` debe salir vacío.

---

## 6. Verificación hecha y cómo repetirla

- `check.py`: 0 anclas rotas, 5 SVG en casos de uso, 6 en clases, 4 en secuencia, 3 en estados, 3 en modelo de datos, 3 en arquitectura, 2 en despliegue, 0 en el plan, 27 filas de catálogo, 0 `mojibake`. El único aviso (`Prueba%20t...pdf` inexistente) es **falso positivo**: la ruta va URL-encoded; `urllib.parse.unquote` confirma que el PDF existe. `check.py` no analiza los `.md`.
- `diagrama-de-secuencia.html` revisada con capturas: 4 SVG sin `WARNINGS`, página completa a 1440 px (`sec_full3.png`, alto real ≈ 9.950 px) y cada diagrama aislado a tamaño real (`shot_sd1..4.png`).
- `diagrama-de-estados.html` revisada con capturas: 3 SVG sin `WARNINGS`, diagramas aislados a tamaño real (`shot_st1_a.png`, `shot_st2_a.png`, `shot_st3_a.png`) y página completa a 1440 px (`est_full2.png`, alto real ≈ 7.100 px; barra de pie en 6.972–7.015 px; franjas `est_p_0..7.png`, `est_tail1.png`). Tarjeta 4 de `#uml` y masthead del index comprobados en `idx_est_uml2.png` e `idx_est_top.png`.
- `modelo-de-datos.html` revisada con capturas: 3 SVG sin `WARNINGS`, figuras aisladas a tamaño real (`shot2_er1..3.png`; el enlace de la figura 3 ampliado en `er3_zoom.png`) y página completa a 1440 px (`dat_full2.png`, 1440 × 12.000; el contenido termina en ≈ 9.320 px con la barra de pie; franjas `dat_p_0..8.png`, cola `dat_tail1.png`). Índice comprobado en `idx_dat_top.png` (masthead con «Modelo de datos»), `idx_dat_uml2.png` (tarjeta 5 de `#uml`) e `idx_dat_bot.png` (footer); cabecera de estados con el enlace nuevo en `est_dat_top.png`.
- `arquitectura.html` revisada con capturas: 2 SVG sin `WARNINGS`, figuras aisladas a tamaño real (`shot_ar1c.png`, `shot_ar2.png`) y página completa a 1440 px (`arq_full2.png`, 1440 × 7.600; el contenido termina en ≈ 7.030 px con la barra de pie; franjas `arq_p_0..6.png`, cola `arq_tail.png`). Índice comprobado en `idx_arq_top.png` (el masthead pasó a dos filas al añadir la octava píldora; se añadió `.masthead .links .back { padding:.35rem .55rem; font-size:.74rem }` a `index.html` y quedó en una fila en `idx_arq_top2.png`) y `idx_arq_uml.png` (tarjeta 6 de `#uml`).
- `modelo-de-datos.html` con la corrección de la instantánea: `er2` regenerada y revisada a tamaño real (`shot3_er2.png`): las cinco `producto_*` salen con `NULL` y el compartimento lista `ck_solicitud_instantanea` y `ck_solicitud_sin_producto`.
- `especificacion-implementacion.md`: 1.200 líneas, ≈ 80 KB; se comprobó en línea (200, `text/plain`) que contiene el DDL, el `on conflict (evento_id) do nothing` y los nombres de las restricciones. Las referencias cruzadas internas se revisaron con una búsqueda de `sección N` (se corrigió una «8.4» que era «8.3»).
- `plan-implementacion.html` y `plan-implementacion.md`: revisados con capturas a 1440 px (página completa en `plan_full3.png`, alto real ≈ 16.600 px con la barra de pie; franjas `planr_0..14.png`), a 500 px (`plan_m500.png`: la barra rápida muestra los 12 accesos y las tablas hacen scroll horizontal) y en el índice (`idx_plan_top.png`: el masthead aguanta las nueve píldoras en una fila). Se comprobaron por script (`mdcheck_plan.py`): 81 tareas en `plan_data.py`, 81 filas en el `.md` y 81 en el HTML, en el mismo orden; 17 fases en los dos; 0 restos de marcado HTML en el `.md`; 0 vallas de código; estados 1 hecho y 80 pendientes. `check.py` incluye la octava página: 0 anclas rotas y 0 `mojibake`. En línea: 200 y contiene «Tablero de avance» y `F16-T5`.
- `plan-implementacion.html` con las columnas **Detalle técnico** y **Avance** (2026-12-28): `DETALLE` tiene 81 entradas (0 faltan, 0 sobran), la más corta de 336 caracteres y la más larga de 508, sin `|`, `<` ni `>` sueltos. El HTML tiene 81 filas de 7 celdas (81 `tdet`, 81 `tav`, 81 `ttask`), 17 tablas de fase con las cabeceras nuevas; el `.md` tiene 81 filas de tarea con `| Detalle técnico |`, 81 porcentajes y 0 restos de etiquetas HTML. Capturas: `plan6_c.png` y `plan6_d.png` (1440 px: la tabla de F0 y la de F1 caben enteras, con la columna «Avance» visible, barra y cifra; F0-T1 al 100 % y el resto al 0 %), `plan6_m500_c.png` (500 px: la vista estrecha no se rompe). Tablero: F0 1/5 · 20 %, plan 1 de 81 · 1 %.
- `despliegue.html`: figuras aisladas (`shot_dep1.png`, `shot_dep2.png`, sin `WARNINGS`) y página completa a 1440 px (`dep_full.png`, franjas `dep_p_0..7.png`; el contenido termina en ≈ 8.100 px con la barra de pie). La figura de paquetes se revisó aislada (`shot_ar3b.png`, sin `WARNINGS`) y dentro de `arquitectura.html` (`arq3_full.png`, franjas `arq3_p_3.png` y `arq3_p_4.png`: figura 3 y su tabla de capas). Índice: `idx_dep_top2.png` (diez píldoras en una fila tras ajustar `.masthead .links .back` y el `gap`) e `idx_dep_bot.png` (tarjetas 7 y 8 de `#uml` y footer con «despliegue»). En línea: 200 y contiene «Nodos y artefactos» y `kafka-data`.
- Capturas con Chrome headless (ruta fija): `C:\Program Files\Google\Chrome\Application\chrome.exe --headless=new --disable-gpu --hide-scrollbars --user-data-dir=<perfil> --screenshot=<ruta absoluta> --window-size=1440,9000 "file:///E:/.../docs/xxx.html"`. Luego recortar con PIL por franjas para revisar.
- **Maven y JDK para compilar** (F0-T3, 2026-12-28): `mvn` no está en el PATH. La distribución 3.9.16 está en la caché del wrapper: `C:\Users\user\.m2\wrapper\dists\apache-maven-3.9.16\0daed3be3ebd1c706f0e69e8b07c6b73f5cc4ea3dfce72a8d0ec2e849ca2ddb0\bin\mvn.cmd`. El `JAVA_HOME` de la sesión apunta a JDK 25 (`C:\Java\jdk-25`); para compilar el proyecto se pone `$env:JAVA_HOME='C:\Java\jdk-17'` (hay JDK 17 en `C:\Java\jdk-17`). Los jars quedan en `target/` de cada módulo (ignorado por Git). El repositorio local `C:\Users\user\.m2\repository` ya trae Spring Boot 3.5.x, springdoc 2.8.13 y Flyway 11.7.2; Spring Cloud y Resilience4j se descargaron al construir.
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
15. En `arkit.box` los rellenos degradados son `url(#<uid>-gent)` y `url(#<uid>-gsvc)`: si no se pasa `uid=uid` a cada caja, el SVG pide `url(#ar-gent)` y el `defs` define `ar1-gent`; el resultado es una cabecera blanca con el título blanco invisible, sin ningún `WARNING`. Al añadir una figura, pasar el `uid` a todas las cajas y mirar la captura.
16. Coherencia entre páginas: antes de escribir la especificación se cruzó la secuencia 2 («con cualquier motivo la solicitud se guarda RECHAZADA») con el modelo de datos (instantánea NOT NULL) y apareció el hueco de `PRODUCTO_NO_EXISTE`. El modelo se corrigió (seis columnas nullables con dos CHECK). Cuando se añada un flujo, repetir ese cruce: cada motivo de rechazo debe tener una representación posible en la tabla.
17. En PostgreSQL un `INSERT` que viola la clave primaria **aborta la transacción**: la idempotencia por PK no se implementa capturando la excepción sino con `insert … on conflict (evento_id) do nothing`, que devuelve 0 filas. Y un `UPDATE` masivo sobre JPA debe incrementar `version` a mano (`s.version = s.version + 1`) o el bloqueo optimista no ve el cambio. Las dos cosas están en la especificación (§7.3 y §8.3).
18. `page.page()` tenía el CSS añadido y la marca («Análisis y diseño») fijos. Para el plan se le añadieron dos parámetros opcionales, `extra_css` y `brand`: los seis builders de diagramas no cambian y las otras páginas no engordan con el CSS del plan (barras, chips, cajas de fase). Si se añade otra página con estilo propio, se pasa por `extra_css`.
19. Coherencia de nombres entre plan y especificación: el plan escribía `DatoInvalidoException` y la especificación dice `DatosInvalidosException`. Se corrigió el plan y, además, se añadieron a la §3.2 de la especificación las subclases de `ErrorDeNegocio` que el plan nombra y el `.md` no traía (`CodigoDuplicadoException`, `VersionDesactualizadaException`, `ProductoNoEncontradoException`, `SolicitudNoEncontradaException`, `SolicitudPendienteDuplicadaException`). Antes de dar por bueno un nombre nuevo, buscarlo en el `.md` con `grep`.
20. El `.md` del plan se genera desde los mismos textos HTML: `md()` tiene que desescapar `&lt;`, `&gt;` y `&amp;` y convertir `<code>` a backticks. Si se añade otra etiqueta a los datos, hay que ampliar `md()` o el `.md` saldrá con basura. `mdcheck_plan.py` cuenta los restos de etiquetas y las filas de los dos formatos.
21. En las tablas del plan, la primera columna (ID de tarea, fecha, código) lleva `white-space:nowrap` en `PLAN_CSS`; sin eso «F0-T1» y «2026-12-28» se parten en dos líneas y la tabla se estira.
22. El masthead del índice es una fila flexible: con diez píldoras se partía en dos filas. Se resolvió con `.masthead .links .back { padding:.3rem .45rem; font-size:.71rem }` y `gap:.3rem` en `.links` (ver `idx_dep_top2.png`). Si se añade otra página, medir antes de dar por buena la fila.
23. `page.page()` acepta ahora `extra_css` y `brand`; el plan usa `brand='Ejecución'` y el resto se queda con «Análisis y diseño». La marca se imprime en el masthead: no hace falta tocar la plantilla para una página nueva.
24. En `dep2` el gateway llevaba «/actuator/health» como si tuviera healthcheck y el compose de la especificación (§14.1) no se lo pone: solo lo llevan las dos bases y los dos servicios. Se cambió la línea por «rutas por prefijo». Antes de dibujar un healthcheck, mirar el YAML de la §14.1.
25. El `.md` del plan tiene textos propios (no solo los de los datos): el párrafo de `#trazabilidad` estaba duplicado en `md_traz()` y se quedó sin la mención a despliegue. Cuando se cambie un párrafo de `s_traz`, cambiar también `md_traz`. Además `md()` convierte ahora `<a href="x">t</a>` en `[t](x)` para que los enlaces sobrevivan al Markdown.
26. El detalle técnico de cada tarea (`plan_detalle.py`) es texto plano: **no** usar `|` (rompe la tabla del `.md`), ni `<` o `>` sueltos (rompen el HTML y los lee `md()` como etiquetas). Los genéricos se escriben con palabras («un Optional con el MotivoRechazo», no `Optional<MotivoRechazo>`). Tampoco llevar `<code>` largos: `td code { white-space:nowrap }` ensancha la columna. Longitud mínima 300 caracteres; se comprueba con un script antes de regenerar.
27. Con 7 columnas la tabla de tareas del plan no cabía a 1440 px: la columna «Avance» quedaba cortada y hacía scroll horizontal. Se ajustó con `.tdet`/`.ttask`/`.tdone` más estrechos (16–20 rem, 10,5–13 rem, 10,5–13,5 rem), `.tav` de 4,2 rem y `#fases .table-wrap table.compact td { padding:.34rem .42rem }`. Si se añade otra columna, medir la captura a 1440 px antes de dar la tabla por buena.
28. La bitácora se muestra de la más reciente a la más antigua, pero en `plan_data.py` se añade **al final** de `BITACORA`: `s_bitacora()` y `md_bitacora()` recorren la lista con `reversed`. Si se pinta `BITACORA` en orden, la fila nueva sale la última y contradice el texto de la sección.

---

## 8. Lo que queda pendiente

**Inmediato / deuda:**
- Sin `.gitattributes`: Git avisa de LF → CRLF en los `.md` y los `.py`. Cosmético.
- Regenerar capturas finales es opcional; no hay cambios visuales pendientes conocidos.

**Plan con detalle técnico y avance por tarea (2026-12-28, pedido del usuario):** la tabla de cada fase de `docs/plan-implementacion.html` pasó de 5 a 7 columnas —ID, Tarea y entregable, **Detalle técnico**, Hecho cuando, Refs, Estado, **Avance**— y el `.md` lleva las mismas. El detalle de las 81 tareas vive en `AI CONTEXT/uml-build/plan_detalle.py` (`DETALLE`, 81 textos de 336 a 508 caracteres, mínimo 300; y `AVANCE`, mapa opcional de porcentaje manual, vacío hoy); `plan_data.py` lo importa y pega `t['d']` y `t['a']` a cada ficha al cargar. El avance se deriva del estado (hecho 100, en curso 50, pendiente 0) y `build_plan.py` calcula con él la media de la fase (`fase_avance`) y la del plan (`avance_total`): F0 1/5 · 20 %, plan 1 de 81 · 1 %. También se actualizaron los textos de `#tablero`, `#como-usar` y `#fases` (HTML y `.md`) que decían que una tarea en curso no contaba en el porcentaje. El README se actualizó en §1, §3.8, §5 (mapa de scripts: 52), §6 y §7 (lecciones 26 y 27).

**Esqueleto del monorepo (F0-T2, commit `a707357`):** se crearon `api-gateway/`, `ms-productos/`, `ms-solicitudes/`, `frontend/`, `postman/` y `docs/diagramas/`; en los tres módulos Java, el paquete base (`com.banca.tecnica.gateway`, `productos` y `solicitudes`), `src/main/resources` y `src/test/java`; en los dos servicios, `resources/db/migration`. Git no versiona carpetas vacías, así que cada hoja lleva un `.gitkeep` (13 archivos, 22 líneas en el commit). El `.gitignore` de la raíz cubre `target/`, `build/`, `node_modules/`, `dist/`, `.angular/`, `.env`, `.idea/`, `*.iml`, `.vscode/`, `__pycache__/`, `*.pyc`, `.DS_Store` y `Thumbs.db`; comprobado con `git check-ignore` sobre rutas de prueba. Los subpaquetes de §2.2 (`domain`, `application`, `infrastructure`) se crean en F1–F4 cuando llega su primera clase. El tablero queda en 2/81 (2 %) y F0 en 2/5 · 40 %; la bitácora ganó su segunda fila y el generador la invierte para mostrar la más reciente primero (lección 28).

**POM de los tres módulos (F0-T3, commit `d0ada68`):** `ms-productos/pom.xml`, `ms-solicitudes/pom.xml` y `api-gateway/pom.xml`, cada uno con `spring-boot-starter-parent` 3.5.16, `java.version` 17 y las dependencias de §3.1. Decisiones de versión (la especificación §3.1 se actualizó en el mismo commit): **Spring Boot 3.5.16** en los tres; **Spring Cloud 2025.0.3** (Northfields) por BOM importado solo en el gateway, con `spring-cloud-starter-gateway` 4.3.5 (la especificación decía 2023.x, que solo admite Boot 3.2/3.3; 3.5.16 + 2025.0.3 es la pareja que corresponde y además es la que había en la caché local); `springdoc-openapi-starter-webmvc-ui` 2.8.13 en los servicios y `springdoc-openapi-starter-webflux-ui` 2.8.13 en el gateway; `resilience4j-spring-boot3` 2.4.0 en ms-solicitudes; `spring-security-test` añadido a las pruebas (lo pide F3-T6 con `@WithMockUser`); `flyway-database-postgresql` y `caffeine` sin versión (las gestiona el BOM de Boot). El `spring-boot-maven-plugin` **no** está todavía: sin clase `main` su `repackage` rompería `mvn package`; entra en F3, F8 y F10. Verificado con Maven 3.9.16 y JDK 17: `mvn -q -DskipTests package` produce `ms-productos-1.0.0.jar`, `ms-solicitudes-1.0.0.jar` y `api-gateway-1.0.0.jar` (jars vacíos, ~2–3 KB) y `mvn dependency:tree` sale sin ninguna línea «omitted for conflict»; el gateway resuelve `spring-boot-starter-webflux` + `reactor-netty` sin `spring-webmvc` ni `tomcat-embed-core` (solo `tomcat-embed-el`, que viene de hibernate-validator). Tablero: 3/81 (4 %), F0 3/5 · 60 %.

**Hecho el 2026-12-28 (no repetir):** GitHub Pages publicado desde `docs/` con `.nojekyll`; sitio verificado en línea. Página **`docs/diagrama-de-secuencia.html`** creada con `sdkit.py` + `sd1..sd4.py` + `build_secuencia.py`: 4 secuencias (creación con éxito DIA-03; tres errores de creación con marco `alt`; aprobación con revalidación y ramas 409/503; evento de desactivación con idempotencia y ramas primera entrega/reenvío). Enlazada desde `index.html` (masthead, rail, tarjeta 3 de `#uml`, footer), `casos-de-uso.html` (footer + viñeta en el diagrama 3/4) y `diagrama-de-clases.html` (masthead y footer). `check.py` incluye ya la cuarta página.

Página **`docs/diagrama-de-estados.html`** creada con `stkit.py` + `st1..st3.py` + `build_estados.py`: 3 máquinas (Solicitud con alta por rombo, aprobar, rechazar al revalidar y cierre por evento; Producto con alta por rombo, actualizar, desactivar y reactivar; circuit breaker CERRADO/ABIERTO/SEMI_ABIERTO), sección `#estados` y tabla de trazabilidad. Enlazada desde `index.html` (masthead, rail, tarjeta 4 de `#uml`, footer), `casos-de-uso.html` (footer + viñeta), `diagrama-de-clases.html` y `diagrama-de-secuencia.html` (footers y enlaces de cabecera; la frase que remitía la máquina del circuito al diagrama de clases 5 ahora apunta a `diagrama-de-estados.html#circuito`). `check.py` incluye las cinco páginas.

Página **`docs/modelo-de-datos.html`** (DIA-02) creada con `erkit.py` + `er1..er3.py` + `build_datos.py`: 3 figuras (tabla `producto` con sus 12 columnas, PK/UQ y 6 CHECK; tablas `solicitud` y `evento_procesado` con la instantánea `producto_*`, el índice único parcial de RN-05 y `ck_solicitud_motivo`; relación lógica entre las dos bases con pata de gallo y marca de «uno», sin FK), secciones `#indices` (16 índices y restricciones con la operación que los usa; 18 tras añadir `ck_solicitud_instantanea` y `ck_solicitud_sin_producto`), `#rn-05` (recorrido de cinco inserciones sobre el mismo documento y producto + SQL de Flyway), `#trazabilidad` (20 requisitos) y `#decisiones` (10 pasos). Enlazada desde `index.html` (masthead, rail, tarjeta 5 de `#uml`, footer) y desde los footers de las otras cuatro páginas; `diagrama-de-estados.html` añade el enlace de cabecera «Modelo de datos →». `docs/index.md` lleva ya el bloque «Análisis y diseño en UML» con las cinco páginas. `check.py` incluye las seis páginas.

**Corrección del modelo de datos (`f4e4676`):** la secuencia 2 guarda RECHAZADA una solicitud cuyo producto no existe (201, motivo `PRODUCTO_NO_EXISTE`), pero no hay producto que copiar a la instantánea y el modelo la tenía toda NOT NULL. Las cinco `producto_*` pasan a nullable con `ck_solicitud_instantanea` (`num_nonnulls(...) IN (0,5)`) y `ck_solicitud_sin_producto` (`(producto_nombre IS NULL) = (motivo_rechazo IS NOT DISTINCT FROM 'PRODUCTO_NO_EXISTE')`). En `er2` eso añadió dos entradas al compartimento; la figura creció de ~718 a ~844 px y se revisó en `shot3_er2.png`. Textos actualizados en `build_datos.py` (cómo leer, viñeta de la figura 2, TBL_SOL, TBL_IDX, TRAZ, decisión 3).

Página **`docs/arquitectura.html`** (DIA-01) creada con `arkit.py` + `ar1..ar2.py` + `build_arquitectura.py` y ampliada después con la figura 3 de paquetes (`ec42d60`): 2 figuras (vista de componentes: navegador → frontend :4200 → api-gateway :8080 → ms-productos :8081 y ms-solicitudes :8082 con su PostgreSQL y Kafka; y los dos canales: REST síncrono con timeout de 2 s, dos reintentos, circuit breaker y fallback 503, más el evento `ProductoDesactivado` por `productos.eventos` con su payload y el consumo idempotente), secciones `#vista` (tabla de 9 rutas con rol y respuestas), `#comunicacion` (canales y contratos), `#despliegue` (7 contenedores, 12 propiedades), `#trazabilidad` (16 requisitos) y `#decisiones` (10 pasos). Enlazada desde `index.html` (masthead, rail, tarjeta 6 de `#uml`, footer), desde los footers de las demás páginas y con «Arquitectura →» en la cabecera del modelo de datos.

**Especificación `docs/especificacion-implementacion.md`** (1.200 líneas, ≈ 80 KB), escrita a mano y derivada de las seis páginas: §0 cómo usarla y mapa de documentos; §1 resumen; §2 repositorio y paquetes; §3 convenciones (errores, JWT en dos capas, correlación, paginación); §4 dominio y puertos; §5 contratos de los 9 endpoints con JSON; §6 reglas RN-01…RN-06 y validaciones; §7 flujos (crear, aprobar, consumir evento) en pseudocódigo; §8 DDL de Flyway, mapeo JPA y repositorios; §9 eventos; §10 caché y resiliencia; §11 estados; §12 pruebas (37 casos listados); §13 frontend; §14 compose, propiedades y README de la entrega; §15 matriz RT/PA/DIA/VER; §16 **diferencias declaradas** con los diagramas (9), deuda (10) y supuestos; §17 índice de nombres publicados. Lo que las páginas no fijan va marcado `(decisión)`. Enlazada desde `index.html` (nota de `#uml` y footer), desde el footer de las ocho páginas generadas y desde `index.md`.

**Los tres diagramas que exige el PDF están hechos** (DIA-01 arquitectura, DIA-02 modelo de datos, DIA-03 secuencia). No queda ninguno pendiente de la lista original.

**Plan de implementación (`ff6b908`)**: `docs/plan-implementacion.html` y `docs/plan-implementacion.md`, generados por `build_plan.py` desde `plan_data.py`. 17 fases (F0…F16) en 5 bloques y 81 tareas, cada una con entregable, criterio de hecho, requisitos y estado; por fase, objetivo, dependencias, requisitos que cierra y puerta de salida. Secciones `#tablero` (4 indicadores, barra global y tabla por fase con barra y estado calculado), `#como-usar` (el procedimiento de registro y los tres estados), `#fases`, `#orden` (camino crítico en 5 pasos y grafo inverso «desbloquea»), `#trazabilidad` (52 requisitos: RT, PA, PRD, SOL, COM, RN, ENT, DIA, VER, PC-01 y PC-04), `#bitacora` (una fila, la publicación) y `#recortes` (tres niveles si el reloj aprieta). Al publicarlo se pasó F0-T1 a `HECHO`: el tablero queda en 1/81 (1 %). Enlazado desde `index.html` (píldora «Plan» del masthead, grupo «Ejecución» del rail, tarjeta 8 de `#uml`, footer), `index.md` (bloque «Plan de implementación»), los pies de las seis páginas de análisis y la §0.1 de la especificación. En la misma pasada, la §3.2 de la especificación recibió la lista de subclases de `ErrorDeNegocio` (10, una por código) que el plan ya nombraba.

**Página `docs/despliegue.html` y figura 3 de arquitectura (`ec42d60`)**: la vista física, que el PDF no pide (los tres diagramas obligatorios ya estaban) pero que es la que se juega RT-06 y VER-02. Dos figuras sin `WARNINGS`: nodos y artefactos (host `«device»`, red `«network»`, siete nodos UML en perspectiva con imagen, artefacto y puerto, tres volúmenes colgados, notas de puertos/entorno/imágenes y leyenda) y orden de arranque (cuatro columnas con los `depends_on` etiquetados `healthy` o `started`). Secciones `#como-leer`, `#nodos`, `#arranque`, `#contenedores` (7 filas), `#entorno` (7 variables), `#trazabilidad` (10 requisitos) y `#decisiones` (10 pasos, incluidos los límites dichos: sin réplicas, sin límites de recursos, sin TLS, sin vault). En `arquitectura.html` se añadió la figura 3 (paquetes de los dos servicios en tres capas, con la flecha roja tachada que no se permite) y su tabla de capas; la página pasa a 3 SVG y ~88 KB, y su viñeta de arranque remite ya a `despliegue.html#arranque` (el topic lo crea `NewTopic`, el broker no auto-crea). Primitivas nuevas: `arkit.chip` y `arkit.layer`, y el módulo `depkit.py` (`node`, `volume`, `frame`, `sbox`). El índice quedó con ocho tarjetas en `#uml` (7 despliegue, 8 plan) y diez píldoras en una fila tras ajustar el masthead.

**Para la entrega real (no pedido aún):** el código Java/Angular, el README del repo con los 8 puntos, la colección Postman, el `docker-compose.yml` y el pipeline. La especificación es el plano y el plan es el orden: F0 (esqueleto) es lo primero que se tocaría. Nada de eso se ha creado: el trabajo hasta ahora es documental.

---

## 9. Cómo retomar

1. Leer este README y abrir `docs/index.html` para ver el estado visual.
2. Para tocar un diagrama: editar `AI CONTEXT/uml-build/uc_d*.py`, `cd*.py`, `sd*.py`, `st*.py`, `er*.py`, `ar*.py` o `dep*.py` (coordenadas y textos están en los `build()`), regenerar con `build_casos.py` / `build_clases.py` / `build_secuencia.py` / `build_estados.py` / `build_datos.py` / `build_arquitectura.py` / `build_despliegue.py`, y revisar que `WARNINGS` salga vacío y que `check.py` siga sin problemas.
3. Si el cambio toca un nombre, una regla o un contrato, actualizar también `docs/especificacion-implementacion.md` en la sección que corresponda (y su §16 si cambia una diferencia declarada): el `.md` no se genera.
4. Para registrar avance en el plan: editar `plan_data.py` (estado de la tarea y fila nueva en `BITACORA`) y, si se quiere un porcentaje parcial distinto del derivado del estado, añadir la tarea a `AVANCE` en `plan_detalle.py`; ejecutar `python build_plan.py`; después `python check.py`.
5. Si el cambio es de estilo del index (no debería), reejecutar los ocho builds: el `<style>` se copia en cada generación.
6. Para empezar la implementación: leer `docs/plan-implementacion.html` y atacar F0-T2 (esqueleto del monorepo). El orden, las puertas de salida y el estado viven en `plan_data.py`; el diseño, en `docs/especificacion-implementacion.md`.
