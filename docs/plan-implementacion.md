# Plan de implementación por fases

**Prueba técnica · Líder Técnico Java — catálogo de productos financieros y solicitudes de apertura**

Versión 1.0 · 2026-12-28 · español · sin emojis

---

Este archivo y [plan-implementacion.html](plan-implementacion.html) se generan del mismo dato, `AI CONTEXT/uml-build/plan_data.py`, con `python build_plan.py`. El avance se registra allí; aquí no se edita nada a mano.

El plan ordena en 17 fases y 81 tareas lo que describe [especificacion-implementacion.md](especificacion-implementacion.md). Los nombres de clases, tablas, rutas, estados y códigos de error son los de esa especificación y los de las páginas de análisis.

---

## Avance

El porcentaje de cada tarea sale de su estado (hecho 100, en curso 50, pendiente 0) o del mapa `AVANCE` de `plan_detalle.py`; el de la fase es la media de sus tareas y el del plan, la media de las 81.

| Fase | Nombre | Tareas | Avance | Estado |
|---|---|---|---|---|
| F0 | Preparación del repositorio y del entorno | 5 | 4/5 · 94 % | en curso |
| F1 | ms-productos: dominio | 5 | 5/5 · 100 % | hecho |
| F2 | ms-productos: persistencia | 5 | 5/5 · 100 % | hecho |
| F3 | ms-productos: aplicación y web | 6 | 6/6 · 100 % | hecho |
| F4 | ms-productos: seguridad, caché y eventos | 5 | 5/5 · 100 % | hecho |
| F5 | ms-solicitudes: dominio | 5 | 5/5 · 100 % | hecho |
| F6 | ms-solicitudes: persistencia e idempotencia | 5 | 5/5 · 100 % | hecho |
| F7 | ms-solicitudes: cliente REST y resiliencia | 5 | 5/5 · 100 % | hecho |
| F8 | ms-solicitudes: aplicación, web y seguridad | 6 | 6/6 · 100 % | hecho |
| F9 | ms-solicitudes: consumo del evento | 5 | 5/5 · 100 % | hecho |
| F10 | api-gateway | 4 | 0/4 · 0 % | pendiente |
| F11 | frontend Angular | 5 | 0/5 · 0 % | pendiente |
| F12 | contenedores y docker compose | 5 | 0/5 · 0 % | pendiente |
| F13 | pruebas de integración y cobertura | 4 | 0/4 · 0 % | pendiente |
| F14 | pipeline de integración continua | 2 | 0/2 · 0 % | pendiente |
| F15 | README, Postman y supuestos | 4 | 0/4 · 0 % | pendiente |
| F16 | cierre: verificación y entrega | 5 | 0/5 · 0 % | pendiente |

**Total:** 81 tareas · 51 hechas · 1 en curso · 29 pendientes · 64 %.

## Cómo se registra el avance

El plan, el tablero y la bitácora salen del mismo archivo de datos. No se edita el HTML ni este .md a mano:
se cambia el estado de la tarea y se regenera.

1. Se edita `AI CONTEXT/uml-build/plan_data.py`. El estado de cada tarea es su último campo (`HECHO`, `CURSO` o `PEND`) y su porcentaje sale del estado (100, 50 o 0) o del mapa `AVANCE` de `plan_detalle.py`; cada avance se añade como una fila nueva al final de `BITACORA`.
2. Se ejecuta `python build_plan.py`: escribe a la vez `docs/plan-implementacion.html` y `docs/plan-implementacion.md`.
3. Se ejecuta `python check.py`, y luego `git commit` y `git push`.
4. Al cerrar una fase se anota en la bitácora la fecha, la fase, qué cambió y el commit.

| Estado | Qué significa |
|---|---|
| pendiente | No se ha empezado. El criterio de la columna «Hecho cuando» no se cumple. Avance 0 %. |
| en curso | Hay trabajo hecho, pero el criterio no se cumple entero. Aporta su porcentaje parcial: 50 % por defecto, o el que fije `AVANCE` en `plan_detalle.py`. |
| hecho | El criterio se puede enseñar: una prueba que pasa, un comando que responde, un archivo que existe. Avance 100 %. |

- Una tarea no se marca hecha por estar escrita, sino cuando su criterio se puede enseñar.
- Una fase se cierra cuando su puerta de salida pasa.
- Lo que se corta no se borra: queda pendiente, se anota en la bitácora y se declara en RD-08 y en §16.2 de la especificación.
- Nada se renombra: clases, tablas, rutas, estados y códigos de error son los de las páginas y la especificación.

## Las 17 fases, una por una

### Bloque B1 · Cimientos (F0)

El repositorio, el build vacío y este mismo plan. Nada de negocio todavía: lo que se cierra aquí es que los tres módulos compilan y que la configuración existe.

#### F0 · Preparación del repositorio y del entorno — en curso

**Objetivo.** Dejar el monorepo con la forma que fija la especificación y un build que compila vacío. Es la única fase que no toca negocio.

**Depende de.** —

**Puerta de salida.** Los tres módulos compilan vacíos con `mvn -q -DskipTests package` y `docker compose config` valida el esqueleto

**Requisitos.** ENT-01, ENT-04, ENT-05, RT-01, RT-05

**Especificación.** §2, §3.1

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F0-T1 | **Publicar el plan y su registro de avance.** Entregable: esta página, `docs/plan-implementacion.html`, y su versión `docs/plan-implementacion.md`, generadas por `build_plan.py` desde `plan_data.py`. | El tablero, las fases, la trazabilidad y la bitácora se generan desde plan_data.py con build_plan.py, que escribe a la vez el HTML y el Markdown; los dos formatos no pueden divergir. La página reutiliza el bloque de estilos de index.html mediante page.page() y añade su propio CSS (barras, chips, cajas de fase) por el parámetro extra_css. check.py valida anclas, enlaces y número de SVG; el commit y el push publican en GitHub Pages en cerca de un minuto. | la página está enlazada desde `index.html` y `check.py` sale limpio | — | hecho | 100 % |
| F0-T2 | **Crear el esqueleto del monorepo.** Entregable: carpetas `api-gateway/`, `ms-productos/`, `ms-solicitudes/`, `frontend/`, `postman/` y `docs/diagramas/`, más `.gitignore`. | Se crean las carpetas api-gateway, ms-productos, ms-solicitudes, frontend, postman y docs/diagramas, con los paquetes base com.banca.tecnica.productos, com.banca.tecnica.solicitudes y com.banca.tecnica.gateway. El .gitignore deja fuera target/, build/, node_modules/, dist/, .env, .idea y *.iml. Git no versiona carpetas vacías: cada hoja lleva su primer archivo real o un .gitkeep hasta que lleguen los pom.xml de F0-T3. | el árbol coincide con el de la especificación (§2.1) y `git status` no ofrece `target/`, `node_modules/`, `.env` ni `dist/` | ENT-01, ENT-05 | hecho | 100 % |
| F0-T3 | **POM de cada módulo.** Entregable: `pom.xml` de `ms-productos`, `ms-solicitudes` y `api-gateway` con las dependencias de §3.1 (Resilience4j en ms-solicitudes; Spring Cloud Gateway en el gateway). | Cada módulo es un proyecto Maven independiente con spring-boot-starter-parent 3.5.16 y java.version 17: ms-productos y ms-solicitudes usan web, data-jpa, validation, security, oauth2-resource-server, actuator, cache, caffeine, spring-kafka, postgresql en runtime, flyway-core, flyway-database-postgresql y springdoc 2.8.13; ms-solicitudes añade resilience4j-spring-boot3 2.4.0; el gateway importa el BOM Spring Cloud 2025.0.3 y usa spring-cloud-starter-gateway 4.3.5, oauth2-resource-server, actuator y springdoc-openapi-starter-webflux-ui. Pruebas: starter-test, spring-security-test, spring-kafka-test y testcontainers 1.21.4. El spring-boot-maven-plugin entra en F3, F8 y F10, cuando exista la clase main. | `mvn -q -DskipTests package` produce un jar en los tres módulos y `mvn -q dependency:tree` resuelve sin conflictos | RT-01, RT-05 | hecho | 100 % |
| F0-T4 | **application.yml base de los tres módulos.** Entregable: los tres `application.yml` con `server.port` (8080, 8081, 8082), datasource, flyway, kafka, jwt, actuator y springdoc, con los valores de §14.2. | Cada application.yml fija server.port (8080, 8081, 8082), datasource hacia db-productos o db-solicitudes con credenciales por variables de entorno, flyway.enabled=true, kafka en kafka:9092, jwt.secret y jwt.issuer tomados de JWT_SECRET y JWT_ISSUER, management.endpoints.web.exposure.include=health,info, springdoc.swagger-ui.path=/swagger-ui.html y el patrón de log con %X{correlationId}. ms-productos declara spring.cache (Caffeine, productos, 600 s); ms-solicitudes, productos.catalogo.url y resilience4j. | cada módulo arranca con `mvn spring-boot:run` sin fallos de enlace de propiedades y escucha en su puerto | RT-01 | en curso | 70 % |
| F0-T5 | **Variables de entorno de ejemplo.** Entregable: `.env.example` con `POSTGRES_USER`, `POSTGRES_PASSWORD`, `JWT_SECRET` y `JWT_ISSUER`; `.env` dentro de `.gitignore`. | El archivo versionado lleva POSTGRES_USER, POSTGRES_PASSWORD, JWT_SECRET (al menos 32 caracteres para HS256) y JWT_ISSUER con valores de ejemplo que se cambian en cada máquina. El compose los inyecta como variables y ninguna contraseña se escribe en el YAML ni en el código; .env está en .gitignore y se copia con cp .env.example .env antes del primer docker compose up. Así se cumple ENT-04 y se deja listo VER-06. | `.env.example` se versiona, `.env` no, y ninguna contraseña aparece en el YAML ni en el código | ENT-04, VER-06 | hecho | 100 % |

### Bloque B2 · ms-productos (F1–F4)

El catálogo completo: dominio con sus reglas, persistencia con Flyway, API REST con errores y correlación, seguridad, caché y publicación del evento de desactivación.

#### F1 · ms-productos: dominio — hecho

**Objetivo.** El agregado y sus objetos de valor con todas las reglas del PDF, probados sin levantar Spring. Si esta fase sale mal, las reglas quedan repartidas por el controlador y ya no se pueden probar.

**Depende de.** F0

**Puerta de salida.** `mvn -q test -Dtest=ProductoTest` verde y `domain.model` sin imports de Spring ni de JPA (`domain.port` usa `Page` y `domain.exception` usa `HttpStatus`, publicados en §4.1 y §3.2)

**Requisitos.** PRD-01, RN-01, RN-02, RN-03, RN-04, RT-04

**Especificación.** §4.1, §6.1

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F1-T1 | **Objetos de valor del catálogo.** Entregable: `CodigoProducto`, `TasaInteres`, `Monto`, `Moneda`, `TipoProducto` con `admite(moneda)` y `EstadoProducto`. | CodigoProducto exige de 2 a 20 caracteres con el patrón [A-Z0-9][A-Z0-9-]* y no normaliza; TasaInteres admite de 0 a 100 con escala 2; Monto es no negativo con escala 2 y ofrece esMayorQue y sumar; TipoProducto declara los cinco valores y admite(moneda) devuelve true para COP y solo CUENTA_AHORROS o CDT para USD; Moneda y EstadoProducto son enums. Todos son clases finales o records con equals y hashCode por valor, BigDecimal y RoundingMode.HALF_UP. | cada constructor rechaza con `DatosInvalidosException` lo que fija §4.1 (código de 2 a 20 con su patrón, tasa entre 0 y 100, monto no negativo) y `equals`/`hashCode` son por valor | RN-01, RN-02, RN-03 | hecho | 100 % |
| F1-T2 | **Agregado Producto.** Entregable: `Producto` con `registrar`, `actualizar`, `desactivar`, `reactivar`, `estaActivo` y los privados `validarActualizable` y `validarMonedaPermitida`. | Producto.registrar construye los objetos de valor, comprueba tipo.admite(moneda) y asigna id UUID y creadoEn igual a actualizadoEn; nace ACTIVO o INACTIVO según el estado recibido. actualizar llama primero a validarActualizable (409 si no está ACTIVO) y reemplaza nombre, descripcion, tasaAnual, montoMinimo y moneda sin tocar codigo, tipo ni estado. desactivar sobre un inactivo no cambia actualizadoEn y reactivar devuelve a ACTIVO renovando la fecha. | `registrar` asigna id y fechas; `actualizar` no toca código, tipo ni estado y falla en INACTIVO; `desactivar` sobre un inactivo no cambia `actualizadoEn` | PRD-01, PRD-04, PRD-05, RN-04 | hecho | 100 % |
| F1-T3 | **Excepciones de dominio.** Entregable: `ErrorDeNegocio` como base y sus hijas `DatosInvalidosException`, `ProductoInactivoException`, `CodigoDuplicadoException`, `VersionDesactualizadaException` y `ProductoNoEncontradoException`. | ErrorDeNegocio es la base con codigo, mensaje y HttpStatus; de ella heredan DatosInvalidosException (400), ProductoNoEncontradoException (404), CodigoDuplicadoException, ProductoInactivoException y VersionDesactualizadaException (409). Cada subclase fija su código estable de la tabla de §3.2 y su texto en español. El paquete domain no importa Spring ni JPA: la anotación web vive en el manejador, no en la excepción. | cada excepción lleva `codigo`, `mensaje` y `HttpStatus` de la tabla de §3.2, y el dominio no importa nada de Spring | RT-07, PA-01 | hecho | 100 % |
| F1-T4 | **Pruebas del agregado.** Entregable: `ProductoTest` con las 9 pruebas de §12.1: alta activa e inactiva, tasa, monto, USD por tipo, código, actualizar en inactivo, código inmutable, desactivar y reactivar. | ProductoTest es una prueba JUnit 5 sin contexto de Spring que cubre los nueve casos de §12.1: alta activa e inactiva, tasa fuera de rango en -0.01 y 100.01 con 0 y 100 aceptados, monto mínimo negativo, USD con los cinco tipos, código inválido (vacío, un carácter, con espacio, 21 caracteres), actualizar en inactivo, código inmutable tras actualizar y el ciclo desactivar y reactivar. Las aserciones usan AssertJ y cada prueba lleva el nombre publicado. | `mvn -q test -Dtest=ProductoTest` sale verde y las 9 pruebas existen con esos nombres | RT-04 | hecho | 100 % |
| F1-T5 | **Puertos de dominio.** Entregable: `GestionProductosUseCase`, `ProductoRepository`, `ProductoEventoPublisher` con `publicar(evento)` y el record `Evento`. | Los puertos de salida viven en domain.port.out y los de entrada en domain.port.in: GestionProductosUseCase expone registrar, consultarPorCodigo, listar, actualizar y desactivar; ProductoRepository, guardar, buscar, existePorCodigo y listar con Pageable; ProductoEventoPublisher, publicar(Evento). El record Evento lleva id, codigoProducto, ocurridoEn y correlationId, sin el agregado. La regla de dependencia de PA-01 queda así: application conoce domain y los adaptadores implementan sus puertos. | las firmas coinciden con el diagrama de clases y el paquete `domain` no depende de `infrastructure` | PA-01 | hecho | 100 % |

#### F2 · ms-productos: persistencia — hecho

**Objetivo.** La tabla `producto` tal como la dibuja el modelo de datos, con sus restricciones como última línea de defensa, y el adaptador JPA que implementa el puerto del dominio.

**Depende de.** F1

**Puerta de salida.** `ProductoJpaAdapterIT` verde contra PostgreSQL 16 en Testcontainers

**Requisitos.** PRD-03, RN-01, RT-02, DIA-02

**Especificación.** §8.1, §8.2, §8.3

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F2-T1 | **Migración V1 de productos.** Entregable: `db/migration/V1__crear_producto.sql` con la tabla `producto`, `uq_producto_codigo` y los 6 CHECK de §8.1. | V1__crear_producto.sql crea la tabla producto con las doce columnas del modelo de datos: id uuid como PK, codigo varchar(20), nombre varchar(120), tipo varchar(20), descripcion varchar(500), tasa_anual numeric(5,2), monto_minimo numeric(19,2), moneda varchar(3), estado varchar(10), creado_en y actualizado_en timestamptz y version bigint. Añade uq_producto_codigo y los seis CHECK con nombre: ck_producto_tasa, ck_producto_monto, ck_producto_usd, ck_producto_tipo, ck_producto_moneda y ck_producto_estado. | Flyway aplica sobre una base vacía y la tabla queda con 12 columnas y las 7 restricciones con los nombres del modelo de datos | DIA-02, RT-02 | hecho | 100 % |
| F2-T2 | **Entidad y mapper.** Entregable: `ProductoEntity` con `@Version`, `@Enumerated(STRING)` y `codigo` no actualizable; `ProductoMapper` de ida y vuelta. | ProductoEntity es la clase JPA con @Id UUID, @Version long version, @Enumerated(EnumType.STRING) en tipo, moneda y estado, codigo con updatable igual a false y fechas Instant; los nombres de columna siguen CamelCaseToUnderscores. ProductoMapper traduce en los dos sentidos y es el único sitio donde se construyen CodigoProducto, TasaInteres y Monto desde la fila, de modo que el dominio nunca ve tipos de JPA ni anotaciones. | el viaje entidad a agregado y de vuelta conserva `version`, fechas y objetos de valor | PA-01 | hecho | 100 % |
| F2-T3 | **Repositorio Spring Data.** Entregable: `ProductoJpaRepository` con `findByCodigo`, `existsByCodigo` y `JpaSpecificationExecutor`; una `Specification` por criterio no nulo y orden por `codigo`. | ProductoJpaRepository extiende JpaRepository y JpaSpecificationExecutor; declara findByCodigo y existsByCodigo. El listado se arma con una Specification por criterio no nulo (tipo, estado, tasaMin y tasaMax con mayor o igual y menor o igual) combinadas con Specification.where, y PageRequest.of(page, size, Sort.by("codigo").ascending()). Un parámetro nulo no añade predicado; un rango invertido se rechaza antes, en el caso de uso. | el listado filtra por tipo, estado y rango de tasa, y pagina con `Pageable` | PRD-03 | hecho | 100 % |
| F2-T4 | **Adaptador JPA.** Entregable: `ProductoJpaAdapter` que implementa `ProductoRepository`, guarda con `saveAndFlush` y traduce la violación de `uq_producto_codigo` a `CodigoDuplicadoException`. | ProductoJpaAdapter implementa ProductoRepository: guardar hace saveAndFlush para que la versión y las fechas vuelvan al agregado en la misma transacción, y traduce DataIntegrityViolationException sobre uq_producto_codigo a CodigoDuplicadoException, que el manejador convierte en 409 CODIGO_DUPLICADO. buscar devuelve Optional y listar delega en la Specification con el Pageable que llega del caso de uso. | un alta con código repetido responde 409 y no 500 | RN-01, RT-07 | hecho | 100 % |
| F2-T5 | **Prueba de integración de persistencia.** Entregable: `ProductoJpaAdapterIT` con Testcontainers PostgreSQL 16. | ProductoJpaAdapterIT levanta un PostgreSQL 16 con Testcontainers y aplica las migraciones Flyway reales. Comprueba guardar y buscar por código, que un código repetido produce 409 y no 500, que dos actualizaciones con la misma versión hacen saltar el bloqueo optimista con ObjectOptimisticLockingFailureException y que los filtros por tipo, estado y rango de tasa paginan con el orden por código. | cubre guardar y buscar por código, el duplicado, `@Version` y los filtros del listado | PA-09, RT-04 | hecho | 100 % |

#### F3 · ms-productos: aplicación y web — hecho

**Objetivo.** El caso de uso, las cinco rutas de §5.1 a §5.5, el JSON único de error y el filtro que pone el `X-Correlation-Id` en el MDC. Al terminar, el catálogo se puede usar por HTTP.

**Depende de.** F1, F2

**Puerta de salida.** `ProductoControllerTest` verde y las cinco rutas visibles en `/swagger-ui.html`

**Requisitos.** PRD-01, PRD-02, PRD-03, PRD-04, PRD-05, RT-07, PA-07, PA-08

**Especificación.** §5.1–5.5, §6.1

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F3-T1 | **Servicio de aplicación.** Entregable: `GestionProductosServicio` con `registrar`, `consultarPorCodigo`, `listar(filtro, pagina)`, `actualizar`, `desactivar` y `reactivar`. | GestionProductosServicio implementa GestionProductosUseCase con @Transactional en las escrituras y readOnly en las lecturas. registrar comprueba existePorCodigo y lanza 409 antes de guardar; actualizar busca, compara producto.version con cmd.version y lanza VersionDesactualizadaException si difieren, luego actualiza y guarda; desactivar solo publica el evento si el producto estaba activo. El correlationId sale del MDC al construir el Evento. | registrar comprueba `existePorCodigo` antes de guardar y actualizar compara el `version` recibido, lanzando `VersionDesactualizadaException` si no coincide | PRD-01, PRD-04, PRD-05 | hecho | 100 % |
| F3-T2 | **DTO de entrada y salida.** Entregable: `ProductoRequest`, `ProductoActualizarRequest` (con `version`), `ProductoResponse`, `FiltroProducto`, `PaginaRespuesta` y `ProductoWebMapper`. | ProductoRequest y ProductoActualizarRequest son records con las validaciones de Jakarta (obligatorios, tamaños, tasa entre 0 y 100, monto no negativo); este último lleva version y no admite codigo, tipo ni estado. ProductoResponse reproduce el JSON de §5.1 con dos decimales, fechas ISO-8601 y version. FiltroProducto agrupa tipo, estado, tasaMin y tasaMax, y PaginaRespuesta genérica expone contenido, pagina, tamano, totalElementos y totalPaginas. ProductoWebMapper convierte sin lógica de negocio. | los JSON de §5.1 a §5.4 se leen y escriben con esos campos, en camelCase y con dos decimales en importes y tasa | §3.5, §5 | hecho | 100 % |
| F3-T3 | **Controlador de productos.** Entregable: `ProductoController` con las cinco rutas, `@PreAuthorize` por método y `Location` en el 201. | ProductoController publica las cinco rutas de §5.1 a §5.5: POST devuelve 201 con Location: /api/productos/{codigo}; GET por código y GET con filtros; PUT y DELETE. Cada método lleva @PreAuthorize con hasRole ADMINISTRADOR salvo las lecturas, y en el listado el criterio estado se fuerza a ACTIVO cuando el usuario no es ADMINISTRADOR. DELETE responde 204 sin cuerpo. Las anotaciones @Tag, @Operation y @ApiResponse documentan cada respuesta para springdoc. | POST devuelve 201 con `Location: /api/productos/{codigo}`; el listado fuerza `estado = ACTIVO` si el rol no es ADMINISTRADOR; DELETE responde 204 | PRD-01, PRD-02, PRD-03, PRD-05 | hecho | 100 % |
| F3-T4 | **Errores con el JSON único.** Entregable: `ErrorRespuesta` y `ManejadorErrores` con `@RestControllerAdvice`, cubriendo los 11 códigos de §3.2. | ErrorRespuesta es un record con codigo, mensaje y correlationId. ManejadorErrores, anotado con @RestControllerAdvice, captura las subclases de ErrorDeNegocio, MethodArgumentNotValidException y DataIntegrityViolationException y devuelve el mismo JSON con el código HTTP de cada una: 400 DATOS_INVALIDOS, 404 PRODUCTO_NO_ENCONTRADO, 409 CODIGO_DUPLICADO, PRODUCTO_INACTIVO o VERSION_DESACTUALIZADA. El correlationId se toma del MDC y también viaja en la cabecera. | 400, 404 y 409 devuelven `{codigo, mensaje, correlationId}` con el mismo formato que usará ms-solicitudes | RT-07 | hecho | 100 % |
| F3-T5 | **Filtro de correlación.** Entregable: `CorrelationIdFilter` con `HEADER = "X-Correlation-Id"`, MDC y limpieza en `finally`; patrón de log con `%X{correlationId}`. | CorrelationIdFilter es un OncePerRequestFilter con la constante HEADER igual a X-Correlation-Id: lee la cabecera, genera un UUID si falta, lo guarda en el MDC con la clave correlationId, lo devuelve en la respuesta y lo limpia en el finally para que no se herede entre hilos del pool. El patrón de log incluye %X{correlationId}, de modo que cada línea de la petición se puede seguir desde el gateway hasta la base. | sin cabecera se genera un UUID, se devuelve en la respuesta y aparece en cada línea de log de la petición | PA-07 | hecho | 100 % |
| F3-T6 | **Prueba del controlador.** Entregable: `ProductoControllerTest` con `@WebMvcTest`. | ProductoControllerTest usa @WebMvcTest con el controlador y el manejador de errores, y seguridad simulada con @WithMockUser o un JwtDecoder de prueba. Verifica 401 sin token, 403 cuando CLIENTE intenta POST o PUT, 201 con ADMINISTRADOR y cabecera Location, y que el listado de un CLIENTE llega al caso de uso con estado ACTIVO forzado aunque pida INACTIVO. No levanta base ni Kafka. | 401 sin token, 403 con rol CLIENTE en POST, 201 con ADMINISTRADOR y listado con estado forzado para CLIENTE | RT-04 | hecho | 100 % |

#### F4 · ms-productos: seguridad, caché y eventos — hecho

**Objetivo.** Cerrar el servicio: el token se valida aquí aunque ya lo haya validado el gateway, la consulta por código sale de la caché y la desactivación publica el evento que mueve a ms-solicitudes.

**Depende de.** F3

**Puerta de salida.** `KafkaEventoPublisherIT` verde y las pruebas de F1 y F3 siguen pasando

**Requisitos.** COM-02, PA-02, PA-06, RN-06, RT-03

**Especificación.** §3.3, §9, §10.1

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F4-T1 | **Seguridad del servicio.** Entregable: `SeguridadConfig` con `securityFilterChain`, rutas públicas de Swagger y actuator, `@EnableMethodSecurity`; `JwtAuthenticationFilter` y el mapeo de la claim `roles` a `ROLE_*`. | SeguridadConfig declara el SecurityFilterChain: csrf desactivado por ser una API sin sesión, sesiones stateless, rutas públicas de Swagger, /actuator/health y /actuator/info, autenticación obligatoria en el resto y @EnableMethodSecurity para @PreAuthorize. JwtAuthenticationFilter valida firma HS256, vigencia y emisor con JwtDecoder, y el converter mapea la claim roles a autoridades ROLE_ADMINISTRADOR, ROLE_ASESOR y ROLE_CLIENTE. Sin token o con token inválido responde 401; con rol insuficiente, 403. | con token ADMINISTRADOR la escritura pasa; con CLIENTE responde 403; sin token, 401 | PA-06 | hecho | 100 % |
| F4-T2 | **Configuración de caché.** Entregable: `CacheConfig` con `@EnableCaching`, `CaffeineCacheManager`, la caché `productos` y `ttl` de 10 minutos. | CacheConfig lleva @EnableCaching y expone un CaffeineCacheManager con la caché productos; los valores viven en application.yml: maximumSize=1000 y expireAfterWrite=600s, que es el ttl de 10 minutos publicado. Caffeine es una dependencia local, no un servidor de caché, así que el compose no gana contenedores. La caché guarda objetos de dominio y páginas, y se invalida por completo en cada escritura. | dos consultas seguidas del mismo código llegan una sola vez al repositorio | PA-02, RN-06 | hecho | 100 % |
| F4-T3 | **Anotaciones de caché en el servicio.** Entregable: `@Cacheable("productos")` en `consultarPorCodigo` y `listar`; `@CacheEvict(allEntries = true)` en registrar, actualizar, desactivar y reactivar. | consultarPorCodigo y listar llevan @Cacheable("productos") y las cuatro escrituras (registrar, actualizar, desactivar, reactivar) llevan @CacheEvict(value = "productos", allEntries = true). La clave la deriva Spring de los argumentos: el código en la consulta puntual, el filtro y la página en el listado. El TTL de 10 minutos es la red de seguridad si alguna escritura no pasara por el servicio; tras un PUT la siguiente lectura devuelve el valor nuevo. | tras un PUT la siguiente consulta devuelve el valor nuevo y no el de la caché | PA-02 | hecho | 100 % |
| F4-T4 | **Publicador de eventos.** Entregable: `KafkaEventoPublisher` con `KafkaTemplate`, topic `productos.eventos` por configuración, bean `NewTopic` y publicación después del commit. | KafkaEventoPublisher implementa ProductoEventoPublisher con KafkaTemplate de clave String y valor Evento; el topic viene de productos.eventos.topic (productos.eventos) y la clave de partición es codigoProducto. El envío se hace después del commit con TransactionSynchronizationManager o un evento de aplicación, para que no salga un aviso de algo que la transacción acabó revirtiendo. KafkaTopicoConfig declara el bean NewTopic con una partición y réplica 1; el productor usa acks=all e idempotencia. El value-serializer es EventoJsonSerializer, un JsonSerializer con ObjectMapper propio (JavaTimeModule y WRITE_DATES_AS_TIMESTAMPS desactivado) para que ocurridoEn salga como texto ISO-8601 y no como número epoch. | al desactivar un producto activo sale un mensaje con `id`, `codigoProducto`, `ocurridoEn` y el `correlationId` del MDC, con clave `codigoProducto` | COM-02, RT-03 | hecho | 100 % |
| F4-T5 | **Prueba del publicador.** Entregable: `KafkaEventoPublisherIT` con Testcontainers Kafka. | KafkaEventoPublisherIT arranca un Kafka de Testcontainers con el topic creado por el bean NewTopic y un consumidor de prueba que espera el mensaje. Comprueba que al desactivar un producto ACTIVO llega un JSON con id, codigoProducto, ocurridoEn y correlationId, que la clave es codigoProducto y que el correlationId es el del MDC. Desactivar un producto que ya estaba INACTIVO no produce mensaje. Es la prueba que respalda COM-02. No usa org.testcontainers.kafka.KafkaContainer porque con apache/kafka:3.9.0 omite CONTROLLER en advertised.listeners y el broker sale con código 1; monta un GenericContainer con las variables de §14.1 y un puerto libre del host. | el mensaje llega al topic con los cuatro campos y la clave; desactivar un producto ya inactivo no publica nada | COM-02, PA-09 | hecho | 100 % |

### Bloque B3 · ms-solicitudes (F5–F9)

Las solicitudes: dominio y validador, persistencia con el índice único parcial, cliente REST con timeout, reintentos y circuit breaker, API y consumo idempotente del evento.

#### F5 · ms-solicitudes: dominio — hecho

**Objetivo.** El agregado `Solicitud`, la instantánea del producto consultado y el validador con su orden estable de motivos. Se prueba sin Spring, igual que el dominio del catálogo.

**Depende de.** F0

**Puerta de salida.** `ValidadorSolicitudTest` y `SolicitudTest` verdes

**Requisitos.** SOL-01, SOL-02, RN-01, RN-02, RN-03, RT-04

**Especificación.** §4.2, §6.2

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F5-T1 | **Objetos de valor locales.** Entregable: `DocumentoCliente`, `Monto`, `Moneda`, `CodigoProducto` y `TasaInteres` como copias propias, sin librería compartida. | ms-solicitudes no depende de ms-productos: DocumentoCliente (de 6 a 20 caracteres alfanuméricos, sin normalizar), Monto, Moneda, CodigoProducto y TasaInteres son copias locales con las mismas reglas que el catálogo. Es la decisión de PA-01 de no compartir librería entre servicios: cada uno evoluciona su modelo sin acoplar el despliegue. Los constructores rechazan con DatosInvalidosException, que el manejador traduce a 400 DATOS_INVALIDOS. | `DocumentoCliente` admite de 6 a 20 caracteres alfanuméricos y el resto replica las reglas de ms-productos | RN-01, RN-02, PA-01 | hecho | 100 % |
| F5-T2 | **Instantánea del producto.** Entregable: `ProductoConsultado` con `cubreMonto(importe)` y `monedaCoincide(moneda)`. | ProductoConsultado es la instantánea inmutable del producto que devolvió el catálogo: codigo, nombre, moneda, montoMinimo, tasaAnual y activo. cubreMonto(importe) compara importe mayor o igual que montoMinimo, de modo que el importe exacto al mínimo cubre; monedaCoincide compara moneda.name() con el texto que trajo el catálogo. Se persiste incrustada en cinco columnas producto_* y admite null cuando el motivo es PRODUCTO_NO_EXISTE. | un importe igual al mínimo cubre, y la moneda se compara con el texto que devolvió el catálogo | COM-01 | hecho | 100 % |
| F5-T3 | **Agregado Solicitud.** Entregable: `Solicitud` con `crear`, `aprobar`, `rechazar`, `estaPendiente`, `esDelProducto`, `actualizarInstantanea` y `exigirEstadoPendiente`. | Solicitud.crear valida el documento, asigna id y fechas, nace PENDIENTE sin motivo y guarda la instantánea, que puede ser null. aprobar y rechazar llaman a exigirEstadoPendiente, que lanza SolicitudNoPendienteException si el estado es APROBADA o RECHAZADA; rechazar exige motivo no nulo. actualizarInstantanea reemplaza la copia del producto al revalidar y admite null. esDelProducto compara el código y estaPendiente mira el enum. exigirEstadoPendiente es público porque lo llama el servicio antes de consultar el catálogo (secuencia 3, paso 5) y rehidratar reconstruye el agregado para el mapper de JPA. | `crear` deja PENDIENTE sin motivo; aprobar o rechazar sobre un estado final lanza `SolicitudNoPendienteException`; `actualizarInstantanea` admite null | SOL-01, SOL-02 | hecho | 100 % |
| F5-T4 | **Validador de solicitudes.** Entregable: `ValidadorSolicitud` como componente sin estado, con `validar(producto, monto, moneda)` devolviendo `Optional`. | ValidadorSolicitud es un componente sin estado con validar(producto, monto, moneda) que devuelve un Optional con el MotivoRechazo y aplica el orden estable publicado: primero producto nulo (PRODUCTO_NO_EXISTE), después inactivo (PRODUCTO_INACTIVO), luego moneda distinta (MONEDA_NO_COINCIDE) y por último importe por debajo del mínimo (MONTO_INSUFICIENTE). Devuelve Optional.empty() si todo cumple; el primer motivo gana, y por eso el orden es contrato y no detalle. | el orden es el de §4.2 (producto nulo, inactivo, moneda y monto) y devuelve vacío cuando todo cumple | COM-01, RN-03 | hecho | 100 % |
| F5-T5 | **Enums y pruebas de dominio.** Entregable: `EstadoSolicitud` con `esFinal()`, `MotivoRechazo` con sus cinco valores, `ValidadorSolicitudTest` y `SolicitudTest`. | EstadoSolicitud declara PENDIENTE, APROBADA y RECHAZADA con esFinal() verdadero para las dos últimas; MotivoRechazo tiene los cinco valores, incluido PRODUCTO_DESACTIVADO, que solo llega por evento. ValidadorSolicitudTest y SolicitudTest cubren las siete pruebas de §12.2 sin Spring: orden de motivos, importe exacto al mínimo, alta PENDIENTE, rechazo con motivo, operar sobre una cerrada, documento inválido y refresco de la instantánea con null. | las 7 pruebas de §12.2 pasan, incluido el orden de motivos y el importe exacto al mínimo | RT-04 | hecho | 100 % |

#### F6 · ms-solicitudes: persistencia e idempotencia — hecho

**Objetivo.** Las tablas `solicitud` y `evento_procesado`, el índice único parcial de RN-05 y las dos piezas que no se pueden hacer con JPA de libro: el UPDATE masivo que sube `version` y el INSERT que no falla con un evento repetido.

**Depende de.** F5

**Puerta de salida.** `SolicitudJpaAdapterIT` verde con las restricciones y el índice parcial

**Requisitos.** RN-05, RT-02, PA-04, DIA-02

**Especificación.** §8.1, §8.2, §8.3

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F6-T1 | **Migración V1 de solicitudes.** Entregable: `V1__crear_solicitud.sql` con las tablas `solicitud` y `evento_procesado` y los 5 CHECK de §8.1. | V1__crear_solicitud.sql crea solicitud (id uuid, documento varchar(20), codigo_producto, monto_inicial numeric(19,2), moneda, estado, motivo_rechazo varchar(32), las cinco producto_* anulables, creado_en, actualizado_en y version) y evento_procesado (evento_id uuid PK, producto_id uuid, procesado_en timestamptz). Los cinco CHECK: ck_solicitud_motivo, ck_solicitud_instantanea con num_nonnulls entre 0 y 5, ck_solicitud_sin_producto, ck_solicitud_estado y ck_solicitud_moneda. | Flyway aplica sobre una base vacía y el esquema coincide con la figura 2 del modelo de datos | DIA-02, RT-02 | hecho | 100 % |
| F6-T2 | **Índices de solicitud.** Entregable: `V2__indice_pendiente.sql` con `ux_solicitud_pendiente` (único parcial), `ix_solicitud_documento` e `ix_solicitud_producto`. | V2__indice_pendiente.sql crea ux_solicitud_pendiente como índice único parcial sobre (documento, codigo_producto) con WHERE estado = PENDIENTE, más ix_solicitud_documento (documento, creado_en DESC) para el listado por cliente e ix_solicitud_producto sobre codigo_producto con el mismo filtro para el UPDATE del evento. El índice parcial es la última defensa de RN-05: dos PENDIENTE iguales chocan, pero una APROBADA o RECHAZADA antigua convive con una nueva PENDIENTE. | dos PENDIENTE del mismo documento y código fallan por el índice, y una APROBADA convive con una PENDIENTE | RN-05 | hecho | 100 % |
| F6-T3 | **Entidad con instantánea incrustada.** Entregable: `SolicitudEntity` con `@Version` y `@Embedded ProductoConsultadoEmbeddable` con las cinco columnas `producto_*` anulables. | SolicitudEntity mapea la tabla con @Version y un @Embedded ProductoConsultadoEmbeddable con @AttributeOverrides a producto_nombre, producto_moneda, producto_monto_minimo, producto_tasa_anual y producto_activo, las cinco nullables. Hibernate trata el componente como null cuando todas sus columnas lo son, que es exactamente el caso PRODUCTO_NO_EXISTE; el código del producto no se duplica en la instantánea y se reconstruye desde codigo_producto. | con instantánea nula el viaje de ida y vuelta devuelve null, y con datos devuelve el objeto de valor completo | PA-01 | hecho | 100 % |
| F6-T4 | **Repositorio y adaptador.** Entregable: `SolicitudJpaRepository` con `existsByDocumentoAndCodigoProductoAndEstado`, `findByDocumentoOrderByCreadoEnDesc` y el UPDATE masivo con `s.version = s.version + 1`; `SolicitudJpaAdapter` traduce `ux_solicitud_pendiente` a 409. | SolicitudJpaRepository declara existsByDocumentoAndCodigoProductoAndEstado, findByDocumentoOrderByCreadoEnDesc y el UPDATE masivo rechazarPendientes con @Modifying(clearAutomatically, flushAutomatically) que asigna estado RECHAZADA, motivo, actualizadoEn y version = version + 1 a todas las PENDIENTE de un código; sin ese incremento el bloqueo optimista no vería el cambio. SolicitudJpaAdapter hace saveAndFlush y traduce ux_solicitud_pendiente a 409 SOLICITUD_PENDIENTE_DUPLICADA. | `rechazarPendientes` devuelve las filas afectadas y sube `version` en cada una | RN-05 | hecho | 100 % |
| F6-T5 | **Idempotencia en la base.** Entregable: `EventoProcesado` y `EventoProcesadoRepository.insertarSiNoExiste` con `insert … on conflict (evento_id) do nothing`. | EventoProcesadoRepository.insertarSiNoExiste es una consulta nativa: insert into evento_procesado (evento_id, producto_id, procesado_en) values (...) on conflict (evento_id) do nothing, que devuelve 0 filas si el evento ya estaba. No se captura la excepción de PK porque en PostgreSQL un INSERT fallido aborta la transacción en curso y el UPDATE posterior ya no podría ejecutarse; con ON CONFLICT la transacción sigue viva y la base decide sin ventana de carrera. | dos inserciones del mismo evento dejan una sola fila y la segunda devuelve 0 | PA-04 | hecho | 100 % |

#### F7 · ms-solicitudes: cliente REST y resiliencia — hecho

**Objetivo.** La llamada al catálogo con su contrato: 2 s de espera, dos reintentos, circuit breaker por fuera y un fallback que se convierte en 503. Es la parte que exige COM-01, COM-03 y PA-03.

**Depende de.** F5

**Puerta de salida.** `ProductoClienteRestTest` verde con `MockRestServiceServer`

**Requisitos.** COM-01, COM-03, PA-03, PA-07, RT-04

**Especificación.** §10.2, §3.3, §3.4

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F7-T1 | **Cliente del catálogo.** Entregable: `ProductoClienteRest` con `RestClient`, URL base `productos.catalogo.url`, espera de 2 s y `obtenerProducto(codigo)`. | ProductoClienteRest usa RestClient con la URL base productos.catalogo.url (http://ms-productos:8081), un ClientHttpRequestFactory con 2 s de conexión y 2 s de lectura, y el método obtenerProducto(codigo) que llama a GET /api/productos/{codigo}. Un 200 se mapea a ProductoConsultado, un 404 devuelve null (PRODUCTO_NO_EXISTE) y un 5xx, un error de conexión o un timeout lanzan CatalogoNoDisponibleException, que termina en 503. | 200 devuelve `ProductoConsultado`, 404 devuelve null y 5xx o timeout lanzan `CatalogoNoDisponibleException` | COM-01, COM-03 | hecho | 100 % |
| F7-T2 | **Configuración de resiliencia.** Entregable: `ResilienciaConfig` con `circuitBreakerFactory` y `retryRegistry`; instancia `catalogo` con los valores de §10.2 (ventana de 10 llamadas, 50 %, 30 s abierto, 3 sondas, 3 intentos). | ResilienciaConfig declara los beans de Resilience4j y la instancia catalogo: ventana deslizante COUNT_BASED de 10 llamadas, umbral de fallos del 50 %, 30 s en abierto, 3 llamadas permitidas en semiabierto y transición automática; retry con maxAttempts 3 y espera de 500 ms. El circuit breaker envuelve al reintento, así que la ventana cuenta llamadas lógicas y no intentos. Un 4xx no es fallo: hubo respuesta. | el circuit breaker envuelve al reintento: la ventana cuenta llamadas lógicas y no intentos | PA-03 | hecho | 100 % |
| F7-T3 | **Fallback y traducción a 503.** Entregable: `fallback(codigo, ex)`, que lanza `CatalogoNoDisponibleException`, y su traducción a 503 en el manejador de errores. | El fallback(codigo, ex) del circuit breaker no devuelve un producto por defecto: lanza CatalogoNoDisponibleException para que la petición HTTP responda 503 CATALOGO_NO_DISPONIBLE con mensaje y correlationId, sin guardar ni modificar nada. Con el circuito abierto no sale ninguna petición al catálogo. Así se cumple COM-03: si el catálogo no responde, la solicitud no se aprueba ni se pierde, y al crear no se guarda nada. | con el circuito abierto no sale ninguna petición y la respuesta es 503 con mensaje y `correlationId` | COM-03, RT-07 | hecho | 100 % |
| F7-T4 | **Correlación y token en la llamada saliente.** Entregable: `CorrelationIdInterceptor`, que añade `X-Correlation-Id` desde el MDC, y el reenvío de la cabecera `Authorization`. | CorrelationIdInterceptor es un ClientHttpRequestInterceptor que copia el valor del MDC a la cabecera X-Correlation-Id de cada llamada saliente; el Authorization de la petición que atiende ms-solicitudes se reenvía tal cual (token relay), por eso GET /api/productos/{codigo} admite al ASESOR. El catálogo responde con el mismo identificador y su log se puede correlacionar con el de la solicitud original en la aprobación o en la creación. | el catálogo recibe las dos cabeceras y el `X-Correlation-Id` de la respuesta coincide con el de la petición original | PA-07, PA-06 | hecho | 100 % |
| F7-T5 | **Prueba del cliente.** Entregable: `ProductoClienteRestTest` con `MockRestServiceServer`. | ProductoClienteRestTest usa MockRestServiceServer para simular al otro microservicio sin red: 200 con JSON de producto se convierte en ProductoConsultado, 404 se traduce en null, 500 lanza CatalogoNoDisponibleException tras agotar los reintentos, el timeout también, y con el circuito abierto se verifica que no sale petición y que se ejecuta el fallback. Es la prueba que exige RT-04 al pedir simular la respuesta del otro servicio. | cubre 200, 404, 500, timeout y circuito abierto; es la prueba que simula la respuesta del otro microservicio | RT-04, PA-03 | hecho | 100 % |

#### F8 · ms-solicitudes: aplicación, web y seguridad — hecho

**Objetivo.** Los casos de uso de crear, aprobar, consultar y listar, con la revalidación del catálogo al aprobar, más las cuatro rutas de §5.6 a §5.9 y la misma seguridad y el mismo JSON de error que el otro servicio.

**Depende de.** F6, F7

**Puerta de salida.** `GestionSolicitudesServicioTest` y `SolicitudControllerTest` verdes

**Requisitos.** SOL-01, SOL-02, SOL-03, PA-06, RT-07

**Especificación.** §5.6–5.9, §7.1, §7.2

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F8-T1 | **Caso de uso crear.** Entregable: `GestionSolicitudesServicio.crear`: valida el documento, comprueba `existePendiente` antes de llamar al catálogo, consulta, valida y guarda PENDIENTE o RECHAZADA con motivo. | GestionSolicitudesServicio.crear sigue el orden de §7.1: construye DocumentoCliente, Monto y CodigoProducto; si existePendiente ya es cierto lanza 409 sin llamar al catálogo; consulta el catálogo; valida con ValidadorSolicitud; crea la solicitud con la instantánea; si hay motivo la rechaza; guarda con saveAndFlush y devuelve el estado resultante. Un fallo del catálogo lanza 503 antes de guardar, y un rechazo por reglas guarda igualmente y responde 201. | los seis casos de creación de §12.2 pasan, incluido el 409 sin llamada al catálogo y el 503 sin guardar | SOL-01, RN-05, COM-01, COM-03 | hecho | 100 % |
| F8-T2 | **Caso de uso aprobar.** Entregable: `aprobar(id, asesor)`: exige PENDIENTE, revalida el catálogo, actualiza la instantánea y aprueba o rechaza según `validar`. | aprobar(id, asesor) busca la solicitud o lanza 404, exige estado PENDIENTE, revalida contra el catálogo actual, refresca la instantánea con lo que respondió y, si validar devuelve motivo, rechaza con ese motivo; si no, aprueba y anota el asesor en el log. Un 503 del catálogo no toca nada. La respuesta es 200 con el estado resultante, APROBADA o RECHAZADA, y dos aprobaciones simultáneas chocan por version. | si al revalidar aparece un motivo, la solicitud queda RECHAZADA con ese motivo y la respuesta es 200 | SOL-02 | hecho | 100 % |
| F8-T3 | **Consultas.** Entregable: `consultar(id)` y `listarPorCliente(documento, pagina)` en transacciones de solo lectura. | consultar(id) y listarPorCliente(documento, pagina) corren en transacciones de solo lectura; la primera devuelve 404 SOLICITUD_NO_ENCONTRADA si el id no existe y comprueba que un CLIENTE solo vea solicitudes cuyo documento coincide con el sub de su token (403 SIN_PERMISO si no). El listado usa ix_solicitud_documento y devuelve la página ordenada por creadoEn descendente con el sobre PaginaRespuesta. | una solicitud inexistente da 404 y el listado sale ordenado por fecha de creación descendente | SOL-03 | hecho | 100 % |
| F8-T4 | **Controlador de solicitudes.** Entregable: `SolicitudController` con las cuatro rutas, `@PreAuthorize` y los DTO `CrearSolicitudRequest` y `SolicitudResponse`. | SolicitudController expone las cuatro rutas de §5.6 a §5.9 con @PreAuthorize por método: crear es de CLIENTE, aprobar de ASESOR, consultar y listar de ASESOR y CLIENTE. CrearSolicitudRequest lleva documento, codigoProducto, montoInicial y moneda con validaciones Jakarta; la respuesta es SolicitudResponse con producto anulable. El 201 lleva Location con el id y el cuerpo con estado y motivoRechazo tal como quedaron. | los códigos y cuerpos de §5.6 a §5.9 se cumplen, incluido el 201 con el estado resultante | SOL-01, SOL-02, SOL-03 | hecho | 100 % |
| F8-T5 | **Seguridad, errores y correlación del servicio.** Entregable: `SeguridadConfig`, `JwtAuthenticationFilter`, `CorrelationIdFilter` y `ManejadorErrores` con el mismo JSON que ms-productos. | El servicio repite la seguridad del catálogo: SeguridadConfig con rutas públicas de Swagger y actuator, JwtAuthenticationFilter con el mismo JwtDecoder HS256, CorrelationIdFilter con X-Correlation-Id y ManejadorErrores con ErrorRespuesta(codigo, mensaje, correlationId) y los mismos códigos. CLIENTE en la aprobación recibe 403, ASESOR 200, y un 409 devuelve los tres campos con el correlationId de la petición. | CLIENTE en la aprobación recibe 403, ASESOR 200, y un 409 devuelve los tres campos | PA-06, PA-07, RT-07 | hecho | 100 % |
| F8-T6 | **Pruebas de servicio y controlador.** Entregable: `GestionSolicitudesServicioTest` (9 casos) y `SolicitudControllerTest`. | GestionSolicitudesServicioTest usa Mockito para el repositorio y el puerto del catálogo: cubre los nueve casos de §12.2, entre ellos crearConProductoSimulado, que es la prueba de RT-04, el 409 sin llamada al catálogo con verify(catalogo, never()), el 503 sin guardar y la aprobación que revalida a RECHAZADA. SolicitudControllerTest, con @WebMvcTest, comprueba 403, 200, 409, 503 y la consulta de una solicitud ajena. | pasan, y en el caso duplicado se verifica que el catálogo no se llamó | RT-04 | hecho | 100 % |

#### F9 · ms-solicitudes: consumo del evento — hecho

**Objetivo.** El extremo consumidor de COM-02: llega `ProductoDesactivado`, se registra una sola vez y las solicitudes pendientes de ese producto pasan a RECHAZADA con motivo `PRODUCTO_DESACTIVADO`.

**Depende de.** F6, F8

**Puerta de salida.** `ProductoDesactivadoListenerIT` verde, incluido el reenvío

**Requisitos.** COM-02, PA-04

**Especificación.** §7.3, §9

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F9-T1 | **Mensaje propio del consumidor.** Entregable: `EventoProductoDesactivado` y la configuración del consumidor: `JsonDeserializer` sin cabeceras de tipo, grupo `ms-solicitudes` y paquetes de confianza. | EventoProductoDesactivado es el record propio del consumidor con id, codigoProducto, ocurridoEn y correlationId; no comparte clase con el productor. La configuración usa JsonDeserializer con spring.json.trusted.packages apuntando al paquete de messaging, spring.json.value.default.type con esa clase y spring.json.add.type.headers desactivado en el productor, de modo que el JSON publicado se deserializa sin cabeceras de tipo y sin acoplar paquetes entre servicios. | un JSON con los cuatro campos publicado en el topic se deserializa a ese record | COM-02 | hecho | 100 % |
| F9-T2 | **Tienda de idempotencia.** Entregable: `IdempotenciaStore.procesarUnaVez(eventoId, productoId, accion)` sobre `insertarSiNoExiste`. | IdempotenciaStore.procesarUnaVez(eventoId, productoId, accion) llama a insertarSiNoExiste dentro de la transacción del listener: si el insert devuelve 0 filas, el evento ya se había procesado y la acción no se ejecuta; si devuelve 1, ejecuta la acción y devuelve true. La firma lleva productoId porque evento_procesado.producto_id es NOT NULL y el almacén es quien inserta la fila, como declara §16.1. | si el insert devuelve 0 filas la acción no se ejecuta y el reenvío no cambia nada | PA-04 | hecho | 100 % |
| F9-T3 | **Escucha del evento.** Entregable: `ProductoDesactivadoListener.onProductoDesactivado(evento)`: escribe el `correlationId` en el MDC y ejecuta el rechazo dentro de `procesarUnaVez`. | ProductoDesactivadoListener.onProductoDesactivado se anota con @KafkaListener sobre productos.eventos con groupId ms-solicitudes y @Transactional: escribe el correlationId del evento en el MDC, lo limpia en el finally y ejecuta el rechazo dentro de procesarUnaVez. El offset se confirma cuando el método vuelve sin excepción, es decir, después del commit; el INSERT en evento_procesado y el UPDATE de las pendientes se confirman juntos o no se confirma ninguno. | el insert en `evento_procesado` y el update de las pendientes se confirman juntos o no se confirma ninguno | COM-02, PA-04, PA-07 | hecho | 100 % |
| F9-T4 | **Rechazo masivo en el caso de uso.** Entregable: `rechazarPendientes(codigo, eventoId)` transaccional, que llama al repositorio y devuelve las filas afectadas. | rechazarPendientes(codigo, eventoId) es transaccional y delega en el UPDATE masivo del repositorio: todas las solicitudes PENDIENTE de ese código pasan a RECHAZADA con motivo PRODUCTO_DESACTIVADO, actualizadoEn nuevo y version incrementada. Las APROBADA y RECHAZADA no se tocan, y el método devuelve el número de filas afectadas para el log. El eventoId identifica el aviso que provocó el cambio. | solo cambia solicitudes PENDIENTE de ese código; las APROBADA y RECHAZADA quedan intactas | COM-02 | hecho | 100 % |
| F9-T5 | **Prueba de integración del consumo.** Entregable: `ProductoDesactivadoListenerIT` con Testcontainers PostgreSQL y Kafka. | ProductoDesactivadoListenerIT levanta PostgreSQL 16 y Kafka con Testcontainers: publica un ProductoDesactivado real, espera a que el listener lo consuma y comprueba que las PENDIENTE del código quedan RECHAZADA con PRODUCTO_DESACTIVADO y que las APROBADA siguen igual. Después reenvía el mismo evento y verifica que no cambia nada y que evento_procesado tiene una sola fila con ese evento_id. | un evento rechaza las pendientes con `PRODUCTO_DESACTIVADO` y el reenvío del mismo evento deja una sola fila en `evento_procesado` | PA-04, PA-09 | hecho | 100 % |

### Bloque B4 · Entrada y frontend (F10–F12)

El API Gateway como entrada única, la SPA Angular y el docker compose que levanta los siete contenedores con un comando.

#### F10 · api-gateway — pendiente

**Objetivo.** La entrada única: dos rutas por prefijo y un filtro que valida el token y decide el rol antes de que la petición llegue al servicio. Se puede construir en paralelo con B2 y B3; se prueba cuando F3 y F8 están en pie.

**Depende de.** F0

**Puerta de salida.** Las nueve rutas responden por el 8080 con los códigos de rol de §5

**Requisitos.** PA-05, PA-06, PA-07, PA-08

**Especificación.** §1, §3.3, §14.2

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F10-T1 | **Rutas del gateway.** Entregable: `RutasGateway` en `application.yml`: `/api/productos/**` a `http://ms-productos:8081` y `/api/solicitudes/**` a `http://ms-solicitudes:8082`. | El gateway es Spring Cloud Gateway en modo reactivo con spring-cloud-starter-gateway y dos rutas declaradas en application.yml: /api/productos/** con uri http://ms-productos:8081 y /api/solicitudes/** con uri http://ms-solicitudes:8082. No hay Eureka ni Consul: los nombres resuelven por DNS de la red del compose. Solo el 8080 se publica, de modo que 8081 y 8082 no son alcanzables desde fuera y PA-05 queda cerrado. | una petición a `/api/productos` por el 8080 llega al servicio y devuelve su respuesta | PA-05 | pendiente | 0 % |
| F10-T2 | **Filtro global de JWT.** Entregable: `JwtGlobalFilter`: valida firma HS256, vigencia y emisor; 401 si falta o no vale; regla de rol por prefijo y método; 403 si el rol no alcanza. | JwtGlobalFilter es un GlobalFilter que valida con el JwtDecoder HS256 firma, vigencia y emisor antes de reenviar; si falta o no vale responde 401 NO_AUTENTICADO. Con el token válido aplica la matriz de roles de §5 por prefijo y método: ADMINISTRADOR para POST, PUT y DELETE de /api/productos; CLIENTE para POST /api/solicitudes; ASESOR para la aprobación; lectura para los roles que la tabla indica. Un rol insuficiente es 403 SIN_PERMISO. | la matriz de roles de §5 se cumple en el gateway, antes de llegar al servicio | PA-06 | pendiente | 0 % |
| F10-T3 | **Propagación de cabeceras.** Entregable: el gateway reenvía `Authorization` y `X-Correlation-Id`, y genera el identificador si el cliente no lo manda. | El gateway reenvía Authorization y X-Correlation-Id sin tocarlos, y si el cliente no manda el identificador lo genera él antes de enrutar; la respuesta devuelve el mismo valor que entró. Con eso el servicio de destino lo encuentra en su MDC y las líneas de log del gateway y del microservicio comparten identificador. Los servicios siguen validando el token por su cuenta: la seguridad es de dos capas, no se delega. | la respuesta trae el mismo `X-Correlation-Id` que entró y el servicio lo ve en su MDC | PA-07 | pendiente | 0 % |
| F10-T4 | **Documentación y salud.** Entregable: springdoc con la especificación agregada de los dos servicios en `/swagger-ui.html` y `/actuator/health`. | springdoc se configura en el gateway con la especificación agregada de los dos servicios, de modo que /swagger-ui.html en el 8080 lista las nueve rutas y permite probarlas con el token; /actuator/health queda expuesto para VER-02. Cada servicio conserva su propio Swagger en 8081 y 8082. El gateway no lleva healthcheck en el compose porque nadie lo espera con condición de sano. | el Swagger del gateway lista las nueve rutas y el health responde UP | PA-08 | pendiente | 0 % |

#### F11 · frontend Angular — pendiente

**Objetivo.** La SPA de PA-11: catálogo con filtros, formulario de solicitud y el interceptor que pone el token y el identificador de correlación en cada llamada. Sin pantalla de login: el token se carga en `sessionStorage`.

**Depende de.** F10

**Puerta de salida.** El catálogo y el formulario funcionan en el navegador contra el compose

**Requisitos.** PA-11, PA-06, PA-07

**Especificación.** §13

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F11-T1 | **Proyecto Angular y rutas.** Entregable: proyecto en `frontend/` con `proxy.conf.json`, rutas `/catalogo` y `/solicitudes/nueva/:codigo` y redirección al catálogo. | El proyecto Angular vive en frontend/ con Angular 17 o superior y componentes standalone; proxy.conf.json reenvía /api a http://localhost:8080 para ng serve. Las rutas son /catalogo hacia CatalogoComponent, /solicitudes/nueva/:codigo hacia SolicitudFormComponent y el resto redirige a /catalogo. En el contenedor no hay proxy: nginx sirve la SPA y reenvía /api al gateway. | `ng serve` levanta en 4200 y las llamadas a `/api` salen hacia el gateway | PA-11 | pendiente | 0 % |
| F11-T2 | **Modelos y servicios HTTP.** Entregable: `Producto`, `Solicitud` y `FiltroCatalogo`; `ProductoService` con `listar` y `obtener`; `SolicitudService` con `crear` y `listar`. | Los modelos Producto, Solicitud y FiltroCatalogo reproducen los JSON de §5 en camelCase, con producto anulable en Solicitud y los enums como uniones de cadenas. ProductoService expone listar(filtros) y obtener(codigo) contra /api/productos; SolicitudService expone crear(solicitud) y listar(documento) contra /api/solicitudes. Los dos devuelven Observables y no conocen URLs de microservicios, solo /api. | los campos coinciden con los JSON de §5 y el proyecto compila | PA-11 | pendiente | 0 % |
| F11-T3 | **Interceptor y sesión.** Entregable: `AuthInterceptor`, que añade `Authorization: Bearer` y `X-Correlation-Id`; token en `sessionStorage` con clave `token`. | AuthInterceptor es un HttpInterceptor funcional que clona cada petición y añade Authorization: Bearer con el token de sessionStorage (clave token) y X-Correlation-Id con crypto.randomUUID(); si no hay token, la petición sale igual y el gateway responde 401. El servicio de sesión mínimo lee y guarda ese token; no hay pantalla de login en la entrega y el README explica cómo obtenerlo. | cada llamada sale con las dos cabeceras y siempre hacia `/api` | PA-06, PA-07 | pendiente | 0 % |
| F11-T4 | **Pantalla de catálogo.** Entregable: `CatalogoComponent` con `productos`, `filtro`, `ngOnInit`, `buscar` y `abrirSolicitud`. | CatalogoComponent mantiene productos y filtro, y en ngOnInit carga con ProductoService.listar; buscar(filtro) recarga con los criterios de tipo, estado y rango de tasa, y abrirSolicitud(codigo) navega a /solicitudes/nueva/:codigo con el Router. La tabla muestra código, nombre, tipo, tasa, monto mínimo, moneda y estado, y un error 401 o 503 se enseña como aviso con su correlationId. | lista los productos activos, filtra y navega al formulario con el código elegido | PRD-03 | pendiente | 0 % |
| F11-T5 | **Formulario de solicitud.** Entregable: `SolicitudFormComponent` con `form`, `enviando`, `enviar` y `manejarError`. | SolicitudFormComponent tiene un FormGroup con documento, montoInicial y moneda; el código del producto llega por la ruta. enviar() marca enviando, llama a SolicitudService.crear y muestra el estado resultante: PENDIENTE con su mensaje o RECHAZADA con el motivo traducido a texto legible. manejarError(respuesta) convierte 400, 409 y 503 en un mensaje claro y muestra el correlationId para poder rastrearlo en los logs. | muestra PENDIENTE, RECHAZADA con su motivo y los errores 400, 409 y 503 con mensaje legible y `correlationId` | SOL-01, RT-07 | pendiente | 0 % |

#### F12 · contenedores y docker compose — pendiente

**Objetivo.** Los siete contenedores y el arranque ordenado de RT-06. Al terminar esta fase, `docker compose up --build` es la única instrucción que necesita quien evalúa (ENT-06).

**Depende de.** F3, F8, F9, F10, F11

**Puerta de salida.** `docker compose up --build` deja los siete contenedores sanos y la prueba de humo pasa

**Requisitos.** RT-06, VER-02, COM-02

**Especificación.** §14.1

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F12-T1 | **Imágenes de los servicios.** Entregable: `Dockerfile` multi-etapa en los tres módulos Java (maven 3.9 con JDK 17 para compilar, JRE 17 alpine para ejecutar) y en `frontend` (node 20 alpine y nginx 1.27 alpine). | Cada módulo Java lleva un Dockerfile multi-etapa: maven:3.9-eclipse-temurin-17 compila y empaqueta con mvn -DskipTests package, y eclipse-temurin:17-jre-alpine ejecuta el jar con un usuario no root. El frontend usa node:20-alpine para ng build y nginx:1.27-alpine para servir dist con nginx.conf. Las imágenes se construyen con docker compose build y cada contenedor arranca escuchando en su puerto interno. | cada imagen construye con `docker build` y el contenedor arranca | RT-06 | pendiente | 0 % |
| F12-T2 | **docker-compose completo.** Entregable: siete servicios con healthchecks, `depends_on` con condición de sano, volúmenes `pg-productos`, `pg-solicitudes` y `kafka-data`, y solo 4200 y 8080 publicados. | docker-compose.yml declara los siete servicios en la red por defecto: db-productos y db-solicitudes con postgres:16-alpine y healthcheck pg_isready, kafka con apache/kafka en KRaft de un nodo, ms-productos y ms-solicitudes con healthcheck wget a /actuator/health, api-gateway y frontend. depends_on usa condition service_healthy donde importa, los volúmenes son pg-productos, pg-solicitudes y kafka-data, y solo 4200 y 8080 se publican. | `docker compose config` valida y los siete contenedores quedan sanos | RT-06 | pendiente | 0 % |
| F12-T3 | **Kafka en KRaft y creación del topic.** Entregable: broker `apache/kafka` de un nodo con auto-creación desactivada y el bean `NewTopic` en ms-productos. | Kafka corre como apache/kafka en modo KRaft de un solo nodo (KAFKA_NODE_ID=1, roles broker y controller, listener PLAINTEXT://kafka:9092) con KAFKA_AUTO_CREATE_TOPICS_ENABLE=false. El topic productos.eventos lo crea ms-productos al arrancar con el bean NewTopic de KafkaAdmin, una partición y réplica 1, así que el orden del compose garantiza que exista antes de que el consumidor se suscriba o el productor publique. | el topic `productos.eventos` existe al arrancar y el consumidor recibe lo que publica ms-productos | COM-02 | pendiente | 0 % |
| F12-T4 | **nginx del frontend.** Entregable: `nginx.conf` con `try_files $uri $uri/ /index.html` y `location /api/` hacia `http://api-gateway:8080`. | nginx.conf sirve la SPA con try_files $uri $uri/ /index.html para que recargar /catalogo no dé 404, y declara location /api/ con proxy_pass http://api-gateway:8080, de modo que el navegador solo habla con el 4200 y nunca con un microservicio. Cabeceras de proxy estándar (Host, X-Real-IP, X-Forwarded-For) y caché desactivada para index.html. | recargar `/catalogo` en el navegador no da 404 y las llamadas a `/api` llegan al gateway | PA-11, PA-05 | pendiente | 0 % |
| F12-T5 | **Prueba de humo del compose.** Entregable: guion de comprobaciones con `curl`: crear producto, consultarlo, crear una solicitud PENDIENTE y otra RECHAZADA, aprobar, desactivar y ver el rechazo por evento. | El guion de humo encadena con curl el recorrido completo contra el 8080: crear producto como ADMINISTRADOR, consultarlo, crear una solicitud PENDIENTE y otra RECHAZADA por moneda, aprobar como ASESOR, desactivar el producto y comprobar que la PENDIENTE restante pasa a RECHAZADA con PRODUCTO_DESACTIVADO. Se repite desde cero con docker compose down -v y up --build, que es la prueba de VER-02. | las llamadas devuelven los códigos esperados y `docker compose down -v && docker compose up --build` repite el resultado desde cero | VER-02, VER-03, RT-06 | pendiente | 0 % |

### Bloque B5 · Cierre (F13–F16)

Pruebas de integración con Testcontainers, cobertura, pipeline, README con los ocho puntos y la entrega.

#### F13 · pruebas de integración y cobertura — pendiente

**Objetivo.** Lo que no se puede probar con dobles: PostgreSQL de verdad para las restricciones y Kafka de verdad para el mensaje. Testcontainers y JaCoCo son PA-09.

**Depende de.** F2, F4, F6, F9

**Puerta de salida.** `mvn verify` verde en los dos servicios y reporte de JaCoCo generado

**Requisitos.** PA-09, RT-04

**Especificación.** §12

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F13-T1 | **Testcontainers y failsafe.** Entregable: dependencias de Testcontainers y `maven-failsafe-plugin`, para que `*IT` corra en `verify` y `*Test` en `test`. | Los pom incorporan las dependencias de Testcontainers (postgresql, kafka y junit-jupiter) en ámbito test y el maven-failsafe-plugin enlazado a la fase verify con includes *IT.java; surefire sigue con *Test.java en test. Así mvn test corre solo lo rápido y mvn verify añade las pruebas de integración con contenedores reales, que necesitan Docker en la máquina. | `mvn verify` ejecuta unitarias y de integración en los dos servicios | PA-09, RT-04 | pendiente | 0 % |
| F13-T2 | **Integración de persistencia.** Entregable: `ProductoJpaAdapterIT` y `SolicitudJpaAdapterIT`. | ProductoJpaAdapterIT y SolicitudJpaAdapterIT son las pruebas de integración de persistencia: las dos usan Testcontainers PostgreSQL 16 y Flyway real. La de productos cubre el duplicado y los filtros; la de solicitudes cubre ux_solicitud_pendiente con una PENDIENTE y una APROBADA conviviendo, los tres CHECK de la instantánea y del motivo, y que rechazarPendientes incrementa version en cada fila. | cubren los CHECK, el índice único parcial y el incremento de `version` en el update masivo | PA-09, RN-05 | pendiente | 0 % |
| F13-T3 | **Integración de mensajería.** Entregable: `KafkaEventoPublisherIT` y `ProductoDesactivadoListenerIT`. | KafkaEventoPublisherIT y ProductoDesactivadoListenerIT usan un Kafka de Testcontainers y validan el contrato del evento de punta a punta: los cuatro campos del JSON, la clave codigoProducto, el correlationId propagado y el reenvío del mismo evento, que no cambia nada y deja una sola fila en evento_procesado. Son las pruebas que sostienen COM-02 y PA-04 con infraestructura real y no con dobles. | cubren los cuatro campos, la clave del mensaje y el reenvío idempotente | PA-04, PA-09 | pendiente | 0 % |
| F13-T4 | **Cobertura.** Entregable: `jacoco-maven-plugin` con `prepare-agent` y `report` en `verify`. | El jacoco-maven-plugin se declara con prepare-agent en initialize y report en verify, de modo que mvn verify deja el informe en target/site/jacoco/index.html con cobertura por paquete y por clase. No se fija un umbral que rompa el build: el informe se adjunta como evidencia de PA-09 y el README lo enlaza. El reporte no se versiona; lo genera cada ejecución. | el reporte queda en `target/site/jacoco/index.html` y el README lo enlaza | PA-09 | pendiente | 0 % |

#### F14 · pipeline de integración continua — pendiente

**Objetivo.** Que las pruebas corran solas en cada push. Es PA-10, el punto adicional que el PDF marca como opcional; va después de F13 porque el pipeline ejecuta lo que F13 dejó verde.

**Depende de.** F11, F13

**Puerta de salida.** El workflow termina en verde en GitHub Actions

**Requisitos.** PA-10

**Especificación.** §12, §14.3

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F14-T1 | **Workflow de integración continua.** Entregable: `.github/workflows/ci.yml` con `mvn -B verify` en los dos servicios y `npm test` en el frontend. | .github/workflows/ci.yml define un job con actions/checkout, actions/setup-java 17 con caché de Maven y actions/setup-node 20; ejecuta mvn -B verify en ms-productos y en ms-solicitudes y npm ci seguido de npm test en frontend. Se dispara en push y en pull_request, y falla si falla cualquier prueba. Testcontainers funciona en los runners ubuntu-latest, que traen Docker. Es PA-10, opcional, pero el coste es bajo. | corre en cada push y falla si una prueba falla | PA-10 | pendiente | 0 % |
| F14-T2 | **Pruebas del frontend.** Entregable: al menos una prueba de servicio o de componente para `ProductoService` o `CatalogoComponent`. | La prueba del frontend es un spec de Jasmine o Jest con HttpClientTestingModule que verifica que ProductoService.listar llama a /api/productos con los parámetros del filtro y que CatalogoComponent pinta las filas que devuelve el servicio. npm test la ejecuta en local y el pipeline en cada push, con lo que RD-05 se puede enseñar en la entrevista. | `npm test` corre en local y en el pipeline | PA-10, RD-05 | pendiente | 0 % |

#### F15 · README, Postman y supuestos — pendiente

**Objetivo.** Los ocho puntos de RD-01 a RD-08. Es la única puerta de entrada que tiene quien evalúa: si el README no basta, el resto no se mira (ENT-06).

**Depende de.** F12

**Puerta de salida.** Una persona con Git y Docker sigue el README y llega a la SPA sin preguntar

**Requisitos.** RD-01, RD-02, RD-03, RD-04, RD-05, RD-06, RD-07, RD-08, ENT-06, VER-04, VER-05

**Especificación.** §14.3

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F15-T1 | **README: solución y decisiones.** Entregable: RD-01 con Kafka frente a RabbitMQ, dos bases, el índice parcial de RN-05, gateway y doble capa, e instantánea del producto. | RD-01 describe la solución y cada decisión con su alternativa descartada: Kafka frente a RabbitMQ porque el aviso no es una cola de trabajo y basta un topic con un consumidor; una base por servicio por autonomía de despliegue; el índice único parcial para RN-05; gateway y doble capa de seguridad; e instantánea del producto para que la solicitud no dependa del catálogo al consultarse. | cada decisión dice también qué alternativa se descartó y por qué | RD-01 | pendiente | 0 % |
| F15-T2 | **README: requisitos, arranque y puertos.** Entregable: RD-02, RD-03 y RD-04: Docker con Compose v2, `cp .env.example .env`, `docker compose up --build`, URLs, usuarios de prueba con token y cómo regenerarlo. | RD-02, RD-03 y RD-04: requisitos (Docker con Compose v2; JDK 17, Maven 3.9 y Node 20 si se compila fuera), pasos (clonar, cp .env.example .env, docker compose up --build), URLs (http://localhost:4200, http://localhost:8080/actuator/health, Swagger en /swagger-ui.html) y los tres usuarios de prueba con su token y el comando que lo regenera. La prueba es que alguien con Git y Docker llegue a la SPA. | alguien con Git y Docker sigue el README en una máquina limpia y llega a la SPA | RD-02, RD-03, RD-04, ENT-06 | pendiente | 0 % |
| F15-T3 | **README: pruebas, ejemplos y adicionales.** Entregable: RD-05, RD-06 y RD-07: comandos de prueba, colección `postman/banco-tecnica.postman_collection.json` con variable `token` y PA-01 a PA-11 con una línea y dónde verlo. | RD-05, RD-06 y RD-07: comandos de prueba (mvn test, mvn verify, npm test), la colección postman/banco-tecnica.postman_collection.json con la variable token y peticiones encadenadas que crean producto, consultan, crean solicitudes, aprueban y desactivan, y la lista PA-01 a PA-11 con una línea y el archivo o la URL donde se ve cada uno. | la colección importa en Postman y corre de arriba abajo contra el compose | RD-05, RD-06, RD-07 | pendiente | 0 % |
| F15-T4 | **README: supuestos, mejoras y diagramas.** Entregable: RD-08 con los supuestos de §16 y los de cada página, qué se mejoraría con más tiempo, y los tres diagramas (más la vista de despliegue) enlazados o copiados a `docs/diagramas/`. | RD-08 reúne los supuestos de §16 y los declarados en cada página, lo que se mejoraría con más tiempo (outbox, DLT, proveedor de identidad real, lista de solicitudes en la SPA) y los diagramas: DIA-01 arquitectura, DIA-02 modelo de datos y DIA-03 secuencia de creación, copiados a docs/diagramas/ o enlazados desde el README, que es lo que pide VER-05. | DIA-01, DIA-02 y DIA-03 son alcanzables desde el README y los supuestos coinciden con la especificación | RD-08, VER-05 | pendiente | 0 % |

#### F16 · cierre: verificación y entrega — pendiente

**Objetivo.** Repasar la lista de verificación con evidencia, cruzar el código contra el diseño y entregar. Es la fase que evita que un requisito cumplido se pierda por no poder demostrarlo.

**Depende de.** F13, F14, F15

**Puerta de salida.** La lista VER-01 a VER-06 está marcada con evidencia y el tag v1.0.0 existe

**Requisitos.** VER-01, VER-02, VER-03, VER-04, VER-05, VER-06

**Especificación.** §15, §16

| ID | Tarea y entregable | Detalle técnico | Hecho cuando | Refs | Estado | Avance |
|---|---|---|---|---|---|---|
| F16-T1 | **Repaso de la lista de verificación.** Entregable: checklist de VER-01 a VER-06 con la evidencia de cada punto: compilación, compose desde cero, pruebas, diagramas, README y secretos. | El repaso recorre VER-01 a VER-06 y anota al lado de cada punto la evidencia reproducible: el enlace al repositorio, la salida de docker compose up --build desde cero, mvn verify y npm test en verde, el README con los ocho puntos, los tres diagramas en docs/diagramas y la búsqueda de secretos en el código. Un punto sin comando o enlace no se marca. | cada punto tiene un comando o un enlace que lo demuestra | VER-01, VER-02, VER-03, VER-04, VER-05, VER-06 | pendiente | 0 % |
| F16-T2 | **Revisión de coherencia con el diseño.** Entregable: cruce de nombres, rutas, estados, códigos de error y tablas contra las páginas y la especificación. | El cruce revisa que clases, paquetes, tablas, columnas, restricciones, rutas, estados y códigos de error del código coincidan con las páginas y con §17 de la especificación. Cualquier diferencia tiene que estar en la lista de §16.1 o en la deuda de §16.2; si no, se corrige el código o se documenta la diferencia antes de entregar. Es la tarea que evita que la entrevista encuentre un nombre que no existe en el diseño. | no hay nombres renombrados y las diferencias son solo las declaradas en §16.1 | DIA-01, DIA-02, DIA-03 | pendiente | 0 % |
| F16-T3 | **Datos de demostración.** Entregable: script o instrucciones que dejan cinco productos (uno por tipo) y solicitudes en los tres estados. | El guion de datos de demostración crea cinco productos, uno por tipo (CUENTA_AHORROS, CUENTA_CORRIENTE, CDT, TARJETA_CREDITO y CREDITO_CONSUMO), con códigos legibles como AHO-01 o CDT-01, y deja solicitudes en PENDIENTE, APROBADA y RECHAZADA para que el catálogo y los listados se vean poblados al abrir la SPA. Se apoya en la colección de Postman o en curl y se documenta en RD-06. | tras el arranque el catálogo y los listados se ven poblados para la demostración | RD-06 | pendiente | 0 % |
| F16-T4 | **Limpieza del repositorio.** Entregable: revisión de `git status`, sin `target/`, `node_modules/`, `.env` ni capturas temporales versionadas. | La limpieza final revisa git status y git ls-files: no debe haber target/, node_modules/, dist/, .env, capturas temporales ni ficheros de IDE versionados; .gitignore los cubre y los commits tienen mensajes que cuentan el avance. Es ENT-03, ENT-05 y VER-06: el repositorio queda con lo justo para que quien evalúa vea el trabajo y no el ruido. | el repositorio queda con lo justo y los commits cuentan el avance | ENT-03, ENT-05, VER-06 | pendiente | 0 % |
| F16-T5 | **Entrega.** Entregable: tag `v1.0.0`, README con el enlace al repositorio y comprobación final de la fecha límite. | La entrega es el tag v1.0.0 sobre el commit final, el README con el enlace al repositorio y la comprobación de la fecha límite (PC-01: 48 horas). Se clona en un equipo limpio, se copia .env.example, se levanta con docker compose up --build y se sigue la prueba de humo. Si algo falla ahí, se corrige antes de entregar; el repositorio tiene que ser clonable y reproducible. | el repositorio es clonable y `docker compose up --build` funciona desde cero en un equipo limpio | VER-01, VER-02, PC-01 | pendiente | 0 % |

## Orden, dependencias y camino crítico

1. **El catálogo existe y responde.** F0 → F1 → F2 → F3. Sin esto no hay nada que consultar desde ms-solicitudes, y es lo que se puede enseñar antes: un producto creado y consultado por HTTP.
2. **El catálogo publica y las solicitudes leen.** F4 → F5 → F6 → F7. El tramo más largo: se cierra la seguridad y la caché del catálogo mientras se levanta el dominio de solicitudes y su cliente REST.
3. **Las solicitudes tienen API y escuchan el evento.** F8 → F9 → F10. Con las cuatro rutas y el consumidor idempotente, más la entrada única del gateway, el sistema ya cumple COM-01, COM-02 y COM-03.
4. **Todo se levanta con un comando.** F11 → F12. La SPA y el compose: es la primera vez que se puede seguir el README de principio a fin.
5. **Se demuestra y se entrega.** F13 → F14 → F15 → F16. Integración, cobertura, pipeline, README y lista de verificación con evidencia.

| Fase | Nombre | Depende de | Desbloquea |
|---|---|---|---|
| F0 | Preparación del repositorio y del entorno | — | F1, F5, F10 |
| F1 | ms-productos: dominio | F0 | F2, F3 |
| F2 | ms-productos: persistencia | F1 | F3, F13 |
| F3 | ms-productos: aplicación y web | F1, F2 | F4, F12 |
| F4 | ms-productos: seguridad, caché y eventos | F3 | F13 |
| F5 | ms-solicitudes: dominio | F0 | F6, F7 |
| F6 | ms-solicitudes: persistencia e idempotencia | F5 | F8, F9, F13 |
| F7 | ms-solicitudes: cliente REST y resiliencia | F5 | F8 |
| F8 | ms-solicitudes: aplicación, web y seguridad | F6, F7 | F9, F12 |
| F9 | ms-solicitudes: consumo del evento | F6, F8 | F12, F13 |
| F10 | api-gateway | F0 | F11, F12 |
| F11 | frontend Angular | F10 | F12, F14 |
| F12 | contenedores y docker compose | F3, F8, F9, F10, F11 | F15 |
| F13 | pruebas de integración y cobertura | F2, F4, F6, F9 | F14, F16 |
| F14 | pipeline de integración continua | F11, F13 | F16 |
| F15 | README, Postman y supuestos | F12 | F16 |
| F16 | cierre: verificación y entrega | F13, F14, F15 | — |

## Trazabilidad: cada requisito, en qué fase se cierra

Los códigos son los del PDF y las exigencias están resumidas de su texto. Los tres diagramas (DIA-01, DIA-02, DIA-03) ya están dibujados en esta publicación, y con ellos la vista física de [despliegue](despliegue.html): la fase F15 solo los enlaza o los copia al repositorio de la entrega, que es lo que pide VER-05.

| Requisito | Qué exige | Fase que lo cierra |
|---|---|---|
| RT-01 | Java 17 o superior y Spring Boot 3 en ambos microservicios | F0, F3, F8 |
| RT-02 | Una base por microservicio, con scripts versionados en Flyway | F2, F6 |
| RT-03 | REST entre microservicios y eventos con Kafka | F4, F7, F9 |
| RT-04 | JUnit 5 y Mockito, incluida una prueba que simule al otro servicio | F1, F3, F5, F7, F8 |
| RT-05 | Maven o Gradle | F0 |
| RT-06 | docker compose up levanta servicios, bases y broker | F12 |
| RT-07 | Errores con mensajes claros y códigos HTTP correctos | F3, F7, F8 |
| PA-01 | Arquitectura hexagonal o limpia | F1, F5, F6, F8 |
| PA-02 | Caché en ms-productos que se actualiza cuando el producto cambia | F4 |
| PA-03 | Resiliencia en la llamada entre servicios: espera, reintentos y circuit breaker | F7 |
| PA-04 | Consumidor que no falla si recibe el mismo evento dos veces | F6, F9 |
| PA-05 | API Gateway como entrada única | F10 |
| PA-06 | Spring Security y JWT: administrador gestiona productos, asesor aprueba | F4, F8, F10, F11 |
| PA-07 | Identificador de correlación entre los dos servicios y en los logs | F3, F7, F8, F9, F10, F11 |
| PA-08 | Documentación de la API con OpenAPI/Swagger | F3, F10 |
| PA-09 | Pruebas de integración con Testcontainers y reporte con JaCoCo | F2, F13 |
| PA-10 | Pipeline de integración continua | F14 |
| PA-11 | Frontend en Angular con el catálogo y el formulario | F11, F12 |
| PRD-01 | Registrar un producto con todos sus campos | F1, F2, F3 |
| PRD-02 | Consultar un producto por su código | F3 |
| PRD-03 | Listar con paginación y filtros por tipo, estado y rango de tasa | F2, F3, F11 |
| PRD-04 | Actualizar un producto | F1, F3 |
| PRD-05 | Desactivar sin borrar; deja de aparecer para la app de clientes | F1, F3 |
| SOL-01 | Crear una solicitud: pendiente si pasa, rechazada con motivo si no | F5, F8 |
| SOL-02 | Aprobar una solicitud pendiente | F5, F8 |
| SOL-03 | Consultar una solicitud por id y listar las de un cliente | F8 |
| COM-01 | Comunicación directa (REST) para validar el producto al crear | F7, F8 |
| COM-02 | Comunicación por eventos: al desactivar, rechazar las pendientes | F4, F9, F12 |
| COM-03 | Respuesta clara si el catálogo no responde; la solicitud no se aprueba ni se pierde | F7, F8 |
| RN-01 | Código único e inmutable | F1, F2, F5 |
| RN-02 | Tasa entre 0 % y 100 %; monto mínimo no negativo | F1, F5 |
| RN-03 | Los productos en USD solo pueden ser cuentas de ahorros o CDT | F1, F5 |
| RN-04 | Un producto inactivo no se actualiza hasta reactivarlo | F1, F3 |
| RN-05 | Un cliente no puede tener dos pendientes del mismo producto | F6, F8 |
| RN-06 | La consulta por código responde rápido | F4 |
| ENT-01 | Un repositorio con una carpeta por microservicio | F0 |
| ENT-02 | Acceso de lectura al repositorio si es privado | F16 |
| ENT-03 | Commits frecuentes con mensajes claros | F16 |
| ENT-04 | Sin contraseñas ni llaves reales; .env.example versionado | F0 |
| ENT-05 | Sin carpetas generadas versionadas; .gitignore | F0, F16 |
| ENT-06 | Se instala en un equipo limpio solo con el README | F15 |
| DIA-01 | Arquitectura (ya dibujada en esta publicación) | F15 |
| DIA-02 | Modelo de datos (ya dibujado en esta publicación) | F15 |
| DIA-03 | Secuencia de creación (ya dibujada en esta publicación) | F15 |
| VER-01 | Repositorio con acceso para el banco | F16 |
| VER-02 | Clonar y levantar con docker compose up siguiendo el README | F12, F16 |
| VER-03 | Las pruebas automáticas pasan | F13 |
| VER-04 | README con los ocho puntos | F15 |
| VER-05 | Los tres diagramas están en el repositorio | F15 |
| VER-06 | Sin contraseñas ni llaves reales | F0, F16 |
| PC-01 | Plazo de 48 horas | F16 |
| PC-04 | Supuesto razonable anotado en el README | F15 |

## Bitácora de avances

Una fila por avance. Es el registro que se lee en la entrevista para contar qué se hizo y en qué orden; los estados del tablero son el resumen.

| Fecha | Fase | Avance | Evidencia |
|---|---|---|---|
| 2026-12-29 | F9 | Fase F9 completa (F9-T1 a F9-T5): consumo idempotente de ProductoDesactivado en ms-solicitudes, 5 archivos en main y 3 de prueba. En infrastructure/messaging: EventoProductoDesactivado (record propio con id, codigoProducto, ocurridoEn y correlationId; el JsonDeserializer que ya estaba en application.yml apunta a él, sin cabeceras de tipo) y ProductoDesactivadoListener (@KafkaListener sobre ${productos.eventos.topic} con groupId ms-solicitudes y @Transactional; escribe el correlationId del evento en el MDC, lo limpia en el finally y ejecuta el rechazo dentro de procesarUnaVez). En application: IdempotenciaStore.procesarUnaVez(eventoId, productoId, accion), @Transactional con propagación REQUIRED, que llama a insertarSiNoExiste (INSERT ... ON CONFLICT DO NOTHING) y solo ejecuta la acción si el insert devuelve 1 fila. GestionSolicitudesUseCase y GestionSolicitudesServicio ganan rechazarPendientes(codigo, eventoId) transaccional, que delega en el UPDATE masivo del repositorio y devuelve las filas afectadas (un código nulo o en blanco no llama al repositorio y devuelve 0). Decisiones: (1) el mensaje de ms-productos trae un solo UUID, que es el id del producto (Evento(producto.id(), ...)), así que el listener pasa evento.id() como eventoId y como productoId; se anotó en §7.3 y en la fila nueva de §16.1, con el límite de que un producto reactivado y desactivado otra vez llevaría el mismo id y la idempotencia lo tomaría por repetido. (2) IdempotenciaStore vive en application y depende de EventoProcesadoRepository, como publica el diagrama 5 de clases. (3) Primer arranque real del contexto completo de ms-solicitudes: el IT usa @SpringBootTest con la clase main SolicitudesApplication, Flyway migra y Hibernate valida el mapeo (ddl-auto: validate); encontró que ProductoClienteRest tiene dos constructores y Spring no sabía cuál elegir («No default constructor found»), así que el constructor público lleva @Autowired. (4) El topic del test lo crea un bean NewTopic en una @TestConfiguration importada con @Import en la clase de prueba. Pruebas: GestionSolicitudesServicioTest 17 (2 nuevas de rechazarPendientes), IdempotenciaStoreTest 2, ProductoDesactivadoListenerIT 4 con PostgreSQL 16 y Kafka 3.9 en Testcontainers: un evento rechaza las PENDIENTE de AHO-01 y deja intactas la APROBADA, la RECHAZADA y otro producto; el reenvío del mismo evento (con un evento marcador de otro producto detrás) no cambia nada y deja una sola fila por evento; si la acción falla no se confirma ni el INSERT ni el UPDATE; el listener llamado directamente deja el MDC limpio. mvn package: 52 pruebas unitarias, 0 fallos; ITs: 18 (14 de SolicitudJpaAdapterIT y 4 del listener), 0 fallos. Tablero: 51/81 hechas (64 %), 1 en curso (F0-T4 al 70 %), 29 pendientes; F9 5/5 · 100 %. | commit 459cfd6 · infrastructure/messaging/ · application/IdempotenciaStore · infrastructure/client/ProductoClienteRest · ProductoDesactivadoListenerIT · especificacion-implementacion.md |
| 2026-12-29 | F8 | Fase F8 completa (F8-T1 a F8-T6): casos de uso, controlador, seguridad y pruebas de ms-solicitudes, 15 archivos en main y 2 de prueba. Se estrena la clase main SolicitudesApplication (@SpringBootApplication en com.banca.tecnica.solicitudes), que es la que esperaba F0-T4 y la que encuentran los @WebMvcTest. Puerto GestionSolicitudesUseCase (crear, aprobar, consultar, listarPorCliente) y excepción VersionDesactualizadaException (409, «La solicitud cambió mientras se procesaba: vuelva a consultarla.») para el choque de version entre dos aprobaciones. GestionSolicitudesServicio: crear sigue §7.1 (valida documento, monto y código; existePendiente antes del catálogo; obtiene el producto; valida; Solicitud.crear; rechaza si hay motivo; guarda; 409 sin llamar al catálogo y 503 sin guardar nada); aprobar sigue §7.2 (404, exigirEstadoPendiente, revalida el catálogo, actualizarInstantanea y rechazar o aprobar según validar, con el asesor en el log); consultar y listarPorCliente con readOnly = true y la regla «un cliente solo ve las suyas»: leen SecurityContextHolder y, si el token solo tiene ROLE_CLIENTE, exigen documento igual al sub; si no, lanzan AccessDeniedException que la cadena de seguridad convierte en 403 SIN_PERMISO. SolicitudController con las cuatro rutas y @PreAuthorize (crear CLIENTE; aprobar ASESOR con asesor = auth.getName(); consultar y listar ASESOR y CLIENTE), CrearSolicitudRequest con validaciones Jakarta, SolicitudResponse con producto anulable y el subrecord Producto, SolicitudWebMapper, PaginaRespuesta y ErrorRespuesta copiados de ms-productos. Seguridad: SeguridadConfig (mismas rutas públicas, JwtDecoder HS256, 401 NO_AUTENTICADO, 403 SIN_PERMISO), JwtAuthenticationFilter, RolUsuario y CorrelationIdFilter; el accessDeniedHandler usa el mensaje propio cuando la excepción no es AuthorizationDeniedException (el 403 de un @PreAuthorize lleva el texto genérico y el de una solicitud ajena «Un cliente solo puede consultar sus propias solicitudes.», anotado en §5.8). ManejadorErrores: ErrorDeNegocio, validación Jakarta, petición ilegible (incluye id que no es UUID y parámetro ausente), DataIntegrityViolationException con ux_solicitud_pendiente a 409 SOLICITUD_PENDIENTE_DUPLICADA y ObjectOptimisticLockingFailureException a 409 VERSION_DESACTUALIZADA. Pruebas: GestionSolicitudesServicioTest con Mockito, 15 pruebas (crearConProductoSimulado, crearSinProducto, crearMonedaDistinta, crearDuplicada con verify(catalogo, never()), crearCatalogoCaido, crearDocumentoInvalido, aprobarCerrada, aprobarInexistente, aprobarRevalidacionConMotivo, aprobarOk con instantánea refrescada, aprobarCatalogoCaido, consultarInexistente, consultarSoloLaPropia, asesorVeCualquiera, listarRespetaElDocumentoDelCliente); SolicitudControllerTest con @WebMvcTest, JWT HS256 reales y 17 pruebas (401 sin token, CLIENTE 403 en la aprobación, ASESOR 403 creando, 201 con Location y JSON, rechazo por reglas también 201 con producto null para PRODUCTO_NO_EXISTE, 400 de validación y de moneda desconocida, 409 duplicado con los tres campos y correlationId, 503 con correlationId, 200 de aprobación con asesor = sub, 200 RECHAZADA tras revalidar, 409 SOLICITUD_NO_PENDIENTE, 409 VERSION_DESACTUALIZADA, 404, 403 de solicitud ajena, 400 de UUID mal formado, listado con PaginaRespuesta, y 400 de documento ausente, mal formado, page y size). mvn -o package en ms-solicitudes: 48 pruebas unitarias (15 + 17 + 9 + 5 + 2), 0 fallos, jar ms-solicitudes-1.0.0.jar. Tablero: 46/81 hechas, 1 en curso (F0-T4 al 70 %), 34 pendientes, 58 % global; F8 6/6 · 100 %. | commit 86ac26f · application/ · infrastructure/web/ · infrastructure/config/ · solicitudes.web.SolicitudControllerTest |
| 2026-12-29 | F7 | Fase F7 completa (F7-T1 a F7-T5): cliente REST del catálogo y resiliencia de ms-solicitudes, 6 archivos en main y 1 de prueba. Puerto ProductoCatalogoPort (obtenerProducto(codigo): ProductoConsultado; 200 devuelve la instantánea, 404 devuelve null y sin respuesta lanza CatalogoNoDisponibleException). En infrastructure/client: ProductoResponse (copia propia con codigo, nombre, moneda, montoMinimo, tasaAnual y estado; @JsonIgnoreProperties(ignoreUnknown) porque el catálogo devuelve los 12 campos de §5.1), CorrelationIdInterceptor (ClientHttpRequestInterceptor que copia el correlationId del MDC a X-Correlation-Id y reenvía el Authorization de la petición de entrada, token relay; sin petición HTTP solo viaja la correlación) y ProductoClienteRest (RestClient con base productos.catalogo.url y SimpleClientHttpRequestFactory de 2 s de conexión y 2 s de lectura; obtenerProducto: 200 a ProductoConsultado con activo = estado ACTIVO; 404 a null; 4xx distinto de 404 a CatalogoNoDisponibleException sin contar como fallo; 5xx, timeout o conexión a tres intentos y fallback que lanza CatalogoNoDisponibleException; el fallback se aplica capturando la excepción de executeSupplier porque CircuitBreaker no tiene run(supplier, fallback)). En infrastructure/config: ResilienciaConfig con circuitBreakerRegistry(), retryRegistry() y circuitBreakerFactory(), y los valores de la instancia catalogo en circuitBreakerConfig() (COUNT_BASED, ventana 10, minimumNumberOfCalls 10, umbral 50 %, 30 s abierto, 3 sondas, transición automática, ignoreExceptions CatalogoNoDisponibleException) y retryConfig() (maxAttempts 3, espera 500 ms, retryExceptions IOException, ResourceAccessException y HttpServerErrorException); CircuitBreakerFactory es una fachada propia de un método (create(nombre)) sobre el registro, porque Resilience4j 2.4.0 ya no trae Resilience4JCircuitBreakerFactory. Decisiones: (1) los valores viven en ResilienciaConfig y se retiró el bloque resilience4j.* de application.yml (actualizados §10.2, §3.4 y §14.2 de la especificación); (2) minimumNumberOfCalls = 10 igual a la ventana, porque el valor por defecto de la librería es 100 y el circuito no abriría con 10 llamadas; (3) HttpServerErrorException en retryExceptions para que un 5xx se reintente como un timeout, según la nota de la máquina del circuito («una llamada que agota los reintentos es un solo fallo»). Pruebas: ProductoClienteRestTest con MockRestServiceServer, 9 pruebas, 0 fallos, 6 s: 200 con los 12 campos, INACTIVO da activo false, 404 da null sin fallo, 500 da 3 intentos y 503 con 1 sola llamada lógica en la ventana, timeout de lectura da 3 intentos y 503, 400 da 1 intento sin abrir el circuito, circuito abierto (ventana de 2) no envía petición y da 503, X-Correlation-Id y Authorization reenviados, y sin petición HTTP solo la correlación. mvn -o package en ms-solicitudes: 16 pruebas unitarias (7 + 9), 0 fallos, jar ms-solicitudes-1.0.0.jar; SolicitudJpaAdapterIT sigue en 14, 0 fallos. Tablero: 40/81 hechas, 1 en curso (F0-T4 al 70 %), 40 pendientes, 50 % global; F7 5/5 · 100 %. | commit c4fb4d8 · infrastructure/client/ · infrastructure/config/ · ProductoClienteRestTest · especificacion-implementacion.md |
| 2026-12-29 | F6 | Fase F6 completa (F6-T1 a F6-T5): persistencia e idempotencia de ms-solicitudes, 10 archivos en main y 1 de prueba. Migraciones: V1__crear_solicitud.sql con las tablas solicitud (15 columnas) y evento_procesado (3) y los 5 CHECK del modelo (ck_solicitud_motivo, ck_solicitud_instantanea con num_nonnulls, ck_solicitud_sin_producto, ck_solicitud_estado y ck_solicitud_moneda); V2__indice_pendiente.sql con ux_solicitud_pendiente (único parcial sobre documento y codigo_producto WHERE estado = PENDIENTE), ix_solicitud_documento (documento, creado_en DESC) e ix_solicitud_producto (codigo_producto WHERE estado = PENDIENTE); se retira el .gitkeep de db/migration. Puerto nuevo en domain/port/out: SolicitudRepository (guardar, buscarPorId, existePendiente, listarPorCliente y rechazarPendientes con el código como cadena, porque llega del evento de otro servicio y un código inexistente afecta 0 filas). En infrastructure/persistence: ProductoConsultadoEmbeddable (cinco columnas anulables), SolicitudEntity (@Version long version, enums STRING, documento, codigo_producto, monto_inicial, moneda y creado_en con updatable = false, @Embedded con @AttributeOverrides a producto_nombre, producto_moneda, producto_monto_minimo, producto_tasa_anual y producto_activo), SolicitudMapper (arma los objetos de valor; el codigo de la instantánea se reconstruye desde codigo_producto y un embeddable nulo da ProductoConsultado nulo), SolicitudJpaRepository (existsByDocumentoAndCodigoProductoAndEstado, findByDocumentoOrderByCreadoEnDesc y el UPDATE masivo rechazarPendientes con @Modifying(clearAutomatically, flushAutomatically) y version = version + 1), SolicitudJpaAdapter (saveAndFlush, traduce ux_solicitud_pendiente a SolicitudPendienteDuplicadaException 409, listarPorCliente ignora el Sort que traiga el Pageable porque la consulta derivada ya ordena por creadoEn descendente, rechazarPendientes fija RECHAZADA, PRODUCTO_DESACTIVADO e Instant.now()), EventoProcesado y EventoProcesadoRepository.insertarSiNoExiste (insert nativo con on conflict (evento_id) do nothing, devuelve 1 o 0). Decisión: SolicitudJpaAdapter.rechazarPendientes lleva @Transactional (REQUIRED) porque un @Modifying de Spring Data sin transacción falla con TransactionRequiredException; en F9 se une a la transacción del listener y así el INSERT en evento_procesado y el UPDATE se confirman juntos. Pruebas: SolicitudJpaAdapterIT con Testcontainers PostgreSQL 16 y Flyway real, 14 pruebas, 0 fallos, 25,7 s: ida y vuelta con instantánea y con instantánea nula (cinco columnas NULL), rechazo con motivo e instantánea, duplicado PENDIENTE 409, convivencia de APROBADA y RECHAZADA con una nueva PENDIENTE, existePendiente, listado ordenado y paginado, rechazarPendientes (2 filas, version + 1, motivo PRODUCTO_DESACTIVADO, sin tocar APROBADA, RECHAZADA ni otro producto; la segunda llamada devuelve 0), bloqueo optimista del asesor con versión vieja tras el masivo, los CHECK rechazando filas inconsistentes (incluida una PENDIENTE sin instantánea, que ck_solicitud_sin_producto prohíbe) e idempotencia con ON CONFLICT dentro de una transacción que sigue viva para el UPDATE. Hallazgo de las pruebas: las tres PENDIENTE del listado por cliente tienen que ser de códigos distintos, porque dos PENDIENTE iguales choca con ux_solicitud_pendiente (que es lo que se busca). mvn -o package en ms-solicitudes: 7 pruebas unitarias (SolicitudTest 5, ValidadorSolicitudTest 2), 0 fallos, jar ms-solicitudes-1.0.0.jar. Tablero: 35/81 hechas, 1 en curso (F0-T4 al 70 %), 45 pendientes, 44 % global; F6 5/5 · 100 %. | commit 5062f92 · V1__crear_solicitud.sql · V2__indice_pendiente.sql · infrastructure/persistence/ · SolicitudJpaAdapterIT |
| 2026-12-29 | F5 | Fase F5 completa (F5-T1 a F5-T5): dominio de ms-solicitudes, 19 archivos (17 en main y 2 de prueba). En solicitudes.domain.model: DocumentoCliente (6 a 20 caracteres [A-Za-z0-9], sin normalizar), Monto (no negativo, dos decimales HALF_UP, sumar), Moneda (COP, USD), CodigoProducto y TasaInteres como copias locales con las reglas de ms-productos (PA-01, sin librería compartida); ProductoConsultado como record inmutable (codigo, nombre, moneda, montoMinimo, tasaAnual, activo) con cubreMonto(importe) y monedaCoincide(Moneda), que compara name() con el texto del catálogo; EstadoSolicitud con esFinal() y MotivoRechazo con sus cinco valores; CrearSolicitudCmd; Solicitud con crear (valida documento, código, monto y moneda; nace PENDIENTE sin motivo, con instantánea anulable, version 0 y creadoEn igual a actualizadoEn), aprobar(asesor), rechazar(motivo) (exige motivo no nulo), estaPendiente, esDelProducto, actualizarInstantanea (admite null), rehidratar para el mapper de JPA y exigirEstadoPendiente; ValidadorSolicitud como @Component sin estado con validar(producto, monto, moneda) que devuelve Optional con el primer motivo en el orden estable PRODUCTO_NO_EXISTE, PRODUCTO_INACTIVO, MONEDA_NO_COINCIDE, MONTO_INSUFICIENTE. En domain.exception, ErrorDeNegocio con DatosInvalidosException (400), SolicitudNoEncontradaException (404), SolicitudPendienteDuplicadaException y SolicitudNoPendienteException (409) y CatalogoNoDisponibleException (503), la lista completa de §3.2 como en F1. Decisión: exigirEstadoPendiente es público porque lo llama el servicio antes de consultar el catálogo (secuencia 3, paso 5, y §7.2); se cambió el diagrama 2 de clases (cd2.py lo marca con + y se regeneró diagrama-de-clases.html) y la fila de §4.2. ValidadorSolicitud lleva @Component dentro de domain.model, como pide §4.2. Pruebas: ValidadorSolicitudTest (ordenDeMotivos, montoExactoAlMinimo) y SolicitudTest (crearPendiente, rechazarYMotivo, aprobarCerrada, documentoInvalido, actualizarInstantanea); mvn -o package en ms-solicitudes: 7 pruebas, 0 fallos. Tablero: 30/81 hechas, 1 en curso (F0-T4 al 70 %), 50 pendientes, 38 % global; F5 5/5 · 100 %. | commit 37e473b · ms-solicitudes/src/main/java/com/banca/tecnica/solicitudes/domain/ · SolicitudTest · ValidadorSolicitudTest · diagrama-de-clases.html |
| 2026-12-29 | F4 | Fase F4 completa (F4-T1 a F4-T5): seguridad, caché y eventos de ms-productos. En infrastructure/config: SeguridadConfig (securityFilterChain sin sesión ni CSRF, rutas públicas de Swagger, health e info, @EnableMethodSecurity, JwtDecoder HS256 con jwt.secret y jwt.issuer, 401 NO_AUTENTICADO y 403 SIN_PERMISO con ErrorRespuesta y el correlationId del MDC), JwtAuthenticationFilter (claim roles a ROLE_*, sin registro doble como filtro de servlet), RolUsuario y CacheConfig (@EnableCaching, CaffeineCacheManager, caché productos, 1000 entradas, ttl de 10 min). En infrastructure/messaging: KafkaEventoPublisher (KafkaTemplate de clave String y valor Evento, envío en afterCommit si hay transacción), KafkaTopicoConfig (NewTopic de una partición y una réplica) y EventoJsonSerializer. Dos decisiones: (1) org.testcontainers.kafka.KafkaContainer con apache/kafka:3.9.0 no arranca (su guion anuncia PLAINTEXT y BROKER pero omite CONTROLLER en advertised.listeners y Kafka sale con código 1, «advertised.listeners cannot use the nonroutable meta-address 0.0.0.0»); KafkaEventoPublisherIT usa un GenericContainer con las variables de §14.1, CONTROLLER anunciado en localhost y un puerto libre del host. (2) El JsonSerializer por defecto escribía ocurridoEn como número epoch; EventoJsonSerializer lo escribe como texto ISO-8601 según el contrato de §9 y es el value-serializer de application.yml. Además se corrige ProductoJpaAdapterIT, intermitente porque PostgreSQL redondea a microsegundos y el test truncaba: ahora compara con isCloseTo y tolerancia de 1 µs. Pruebas: GestionProductosServicioTest 8, ProductoControllerTest 12 (con la cadena de seguridad real), CacheProductosIT 3, KafkaEventoPublisherIT 4, ProductoJpaAdapterIT 4; mvn test 29, 0 fallos; ITs 11, 0 fallos. Tablero: 25/81 hechas, 1 en curso (F0-T4 al 70 %, a la espera de las clases main de ms-solicitudes y api-gateway), 55 pendientes, 32 % global; F4 5/5 · 100 %. | commit 61f97a9 · infrastructure/config/ · infrastructure/messaging/ · GestionProductosServicioTest · CacheProductosIT · KafkaEventoPublisherIT |
| 2026-12-29 | F3 | Fase F3 completa (F3-T1 a F3-T6): aplicación y web de ms-productos, 12 archivos y 928 líneas. GestionProductosServicio con @Transactional/readOnly, @Cacheable y @CacheEvict en la caché productos, 409 CODIGO_DUPLICADO antes de guardar, 409 VERSION_DESACTUALIZADA comparando version, evento solo si el producto estaba activo (con correlationId del MDC) y reactivar() sin ruta. DTOs en infrastructure/web/dto: ProductoRequest, ProductoActualizarRequest, ProductoResponse, PaginaRespuesta y ErrorRespuesta; ProductoWebMapper; ProductoController con las cinco rutas, @PreAuthorize por método y estado forzado a ACTIVO para quien no es ADMINISTRADOR; ManejadorErrores con el mismo ErrorRespuesta de tres campos para ErrorDeNegocio, validación, JSON ilegible, uq_producto_codigo y bloqueo optimista; CorrelationIdFilter con HEADER y MDC. Se añade ProductosApplication (@SpringBootApplication). ProductoControllerTest: 11 pruebas con @WebMvcTest y seguridad simulada, 0 fallos; suite mvn test: 20 pruebas (9 + 11), 0 fallos; el IT de persistencia sigue en 4, 0 fallos. Tablero: 20/81 hechas, 1 en curso, 26 % global; F3 6/6 · 100 %. | commit 49a4e12 · application/GestionProductosServicio.java · infrastructure/web/ · ProductoControllerTest |
| 2026-12-29 | F2 | Fase F2 completa (F2-T1 a F2-T5): persistencia de ms-productos. V1__crear_producto.sql con las 12 columnas y las 7 restricciones de §8.1; ProductoEntity con codigo y tipo updatable=false, enums STRING, @Version y longitudes explícitas; ProductoMapper estático en los dos sentidos (aDominio usa Producto.rehidratar); ProductoEspecificaciones con una Specification por criterio no nulo combinadas con and; ProductoJpaRepository con findByCodigo y existsByCodigo; ProductoJpaAdapter con saveAndFlush y traducción de uq_producto_codigo a CodigoDuplicadoException, y orden por codigo por defecto si el Pageable no trae sort. ProductoJpaAdapterIT: 4 pruebas contra PostgreSQL 16 con Testcontainers y Flyway real (guardar y buscar, código duplicado 409, bloqueo optimista con dos versiones iguales y filtros, paginación y orden), 0 fallos en 15,7 s. Tablero: 14/81 hechas, 1 en curso, 18 % global; F2 5/5 · 100 %. | commit e1fd4cb · V1__crear_producto.sql · infrastructure/persistence/ · ProductoJpaAdapterIT |
| 2026-12-29 | F1 | Fase F1 completa (F1-T1 a F1-T5): se escribe el dominio de ms-productos con 23 archivos y 837 líneas. En domain.model, los objetos de valor CodigoProducto, TasaInteres, Monto y los enums Moneda, TipoProducto (admite) y EstadoProducto, los records RegistrarProductoCmd, ActualizarProductoCmd y FiltroProducto, y el agregado Producto (registrar, rehidratar, actualizar, desactivar, reactivar, estaActivo). En domain.exception, ErrorDeNegocio con codigo, mensaje y HttpStatus y sus cinco hijas (400, 404 y tres 409). En domain.port, GestionProductosUseCase, ProductoRepository, ProductoEventoPublisher y el record Evento. ProductoTest con las 9 pruebas de §12.1 en verde (mvn -q test -Dtest=ProductoTest: 9, 0 fallos). domain.model tiene 0 imports de Spring ni de JPA; domain.port usa Page y Pageable y domain.exception usa HttpStatus porque así lo publican §4.1 y §3.2 (deuda 11 de §16.2; la puerta de F1 se precisó en consecuencia). Tablero: 9/81 hechas, 1 en curso, 70 % global; F1 5/5 · 100 %. | commit 66f3242 · ms-productos/src/main/java/com/banca/tecnica/productos/domain/ · ms-productos/src/test/java/com/banca/tecnica/productos/domain/model/ProductoTest.java |
| 2026-12-29 | F0 | Se crea .env.example en la raíz con POSTGRES_USER, POSTGRES_PASSWORD, JWT_SECRET (43 caracteres, por encima del mínimo de 32 de HS256) y JWT_ISSUER, con el uso comentado (cp .env.example .env). Comprobado: git check-ignore confirma que .env está ignorado y .env.example no, git ls-files no lista ningún .env, y ninguno de los valores de ejemplo aparece en los tres application.yml ni en los tres pom.xml. F0-T5 pasa a hecho; el tablero queda en 4/81 con F0-T4 todavía en curso al 70 %. | commit 401eaeb · .env.example · .gitignore |
| 2026-12-29 | F0 | Se escriben los tres application.yml con los valores de §14.2: puertos 8081, 8082 y 8080; datasource hacia db-productos y db-solicitudes con usuario y contraseña por entorno; Flyway activo; Kafka en kafka:9092 con productor idempotente en ms-productos y consumidor con grupo ms-solicitudes en ms-solicitudes; caché Caffeine productos (600 s); resilience4j instancia catalogo; jwt.secret y jwt.issuer por entorno; actuator health,info; springdoc en /swagger-ui.html; patrón de log con %X{correlationId}. Los tres YAML se validaron por script (56 comprobaciones, 0 fallos) y viajan dentro del jar. F0-T4 queda en curso al 70 %: el arranque con mvn spring-boot:run no se puede comprobar hasta que exista la clase main (F3, F8, F10). | commit cb17f81 · ms-productos/src/main/resources/application.yml · ms-solicitudes/src/main/resources/application.yml · api-gateway/src/main/resources/application.yml |
| 2026-12-28 | F0 | Se crean los tres pom.xml: ms-productos y ms-solicitudes con spring-boot-starter-parent 3.5.16, java.version 17 y las dependencias de §3.1 (web, data-jpa, validation, security, oauth2-resource-server, actuator, cache, caffeine, spring-kafka, postgresql, flyway-core, flyway-database-postgresql, springdoc 2.8.13); ms-solicitudes añade resilience4j-spring-boot3 2.4.0; el gateway importa el BOM Spring Cloud 2025.0.3 y usa spring-cloud-starter-gateway 4.3.5, oauth2-resource-server, actuator y springdoc-openapi-starter-webflux-ui. mvn -q -DskipTests package produce un jar en los tres módulos y dependency:tree sale sin conflictos. F0-T3 pasa a hecho; el tablero queda en 3/81. La especificación §3.1 se actualizó a Spring Boot 3.5.16 y Spring Cloud 2025.0.3. | commit d0ada68 · ms-productos/pom.xml · ms-solicitudes/pom.xml · api-gateway/pom.xml |
| 2026-12-28 | F0 | Se crea el esqueleto del monorepo: carpetas api-gateway, ms-productos, ms-solicitudes, frontend, postman y docs/diagramas; en los tres módulos Java, el paquete base (com.banca.tecnica.gateway, productos y solicitudes), src/main/resources y src/test/java; en los dos servicios, resources/db/migration. El .gitignore cubre target/, build/, node_modules/, dist/, .angular/, .env, .idea/, *.iml, __pycache__ y *.pyc. F0-T2 pasa a hecho; el tablero queda en 2/81. | commit a707357 · .gitignore · docs/diagramas/ |
| 2026-12-28 | F0 | Se publica el plan: 17 fases, 81 tareas, tablero de avance, orden de dependencias, trazabilidad y bitácora. F0-T1 pasa a hecho; el resto queda pendiente. | docs/plan-implementacion.html · docs/plan-implementacion.md |

## Si el reloj aprieta: qué se recorta y en qué orden

El PDF pide unos mínimos obligatorios y once puntos adicionales opcionales (PC-02: no hace falta hacerlos todos). El orden de recorte va de menos a más: primero cae el pipeline, después el frontend y al final las pruebas de integración. Lo que no se recorta nunca es el canal REST, el canal de eventos ni el compose.

| Nivel | Qué entra | Qué se cae | Cómo se declara |
|---|---|---|---|
| **Nivel 1 · mínimo obligatorio** | F0 a F10, F12, F15 y F16: el catálogo, las solicitudes, los dos canales, el compose, el README y la verificación. Cubre RT-01 a RT-07, COM-01 a COM-03, RN-01 a RN-06, ENT-01 a ENT-06, RD-01 a RD-08 y los tres diagramas. | F11 (frontend), F13 (Testcontainers y JaCoCo), F14 (pipeline) y los PA que no son obligatorios. | Se anota en la bitácora, en RD-08 y en §16.2 de la especificación. El compose se queda con seis contenedores, sin `frontend`. |
| **Nivel 2 · recomendado** | Nivel 1 más F11 y F13: la SPA de PA-11 y las pruebas de integración de PA-09 con su reporte de cobertura. | F14 (pipeline) y los PA-02, PA-03, PA-04 y PA-08 si no diera el tiempo. | PA-10 queda declarado como no implementado en RD-07. |
| **Nivel 3 · completo** | Las 17 fases: los once puntos adicionales, con caché, resiliencia, idempotencia, gateway, seguridad, correlación, OpenAPI, Testcontainers, cobertura, pipeline y frontend. | Nada. | Es el estado que se entrega si el plan se cumple entero. |

**Regla:** un recorte se anuncia, no se esconde. Queda en la bitácora, en RD-08 y en §16.2 de la especificación, que es la lista de deuda declarada.
