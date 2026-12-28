# Plan de implementación por fases

**Prueba técnica · Líder Técnico Java — catálogo de productos financieros y solicitudes de apertura**

Versión 1.0 · 2026-12-28 · español · sin emojis

---

Este archivo y [plan-implementacion.html](plan-implementacion.html) se generan del mismo dato, `AI CONTEXT/uml-build/plan_data.py`, con `python build_plan.py`. El avance se registra allí; aquí no se edita nada a mano.

El plan ordena en 17 fases y 81 tareas lo que describe [especificacion-implementacion.md](especificacion-implementacion.md). Los nombres de clases, tablas, rutas, estados y códigos de error son los de esa especificación y los de las páginas de análisis.

---

## Avance

| Fase | Nombre | Tareas | Avance | Estado |
|---|---|---|---|---|
| F0 | Preparación del repositorio y del entorno | 5 | 1/5 · 20 % | en curso |
| F1 | ms-productos: dominio | 5 | 0/5 · 0 % | pendiente |
| F2 | ms-productos: persistencia | 5 | 0/5 · 0 % | pendiente |
| F3 | ms-productos: aplicación y web | 6 | 0/6 · 0 % | pendiente |
| F4 | ms-productos: seguridad, caché y eventos | 5 | 0/5 · 0 % | pendiente |
| F5 | ms-solicitudes: dominio | 5 | 0/5 · 0 % | pendiente |
| F6 | ms-solicitudes: persistencia e idempotencia | 5 | 0/5 · 0 % | pendiente |
| F7 | ms-solicitudes: cliente REST y resiliencia | 5 | 0/5 · 0 % | pendiente |
| F8 | ms-solicitudes: aplicación, web y seguridad | 6 | 0/6 · 0 % | pendiente |
| F9 | ms-solicitudes: consumo del evento | 5 | 0/5 · 0 % | pendiente |
| F10 | api-gateway | 4 | 0/4 · 0 % | pendiente |
| F11 | frontend Angular | 5 | 0/5 · 0 % | pendiente |
| F12 | contenedores y docker compose | 5 | 0/5 · 0 % | pendiente |
| F13 | pruebas de integración y cobertura | 4 | 0/4 · 0 % | pendiente |
| F14 | pipeline de integración continua | 2 | 0/2 · 0 % | pendiente |
| F15 | README, Postman y supuestos | 4 | 0/4 · 0 % | pendiente |
| F16 | cierre: verificación y entrega | 5 | 0/5 · 0 % | pendiente |

**Total:** 81 tareas · 1 hecha · 0 en curso · 80 pendientes · 1 %.

## Cómo se registra el avance

El plan, el tablero y la bitácora salen del mismo archivo de datos. No se edita el HTML ni este .md a mano:
se cambia el estado de la tarea y se regenera.

1. Se edita `AI CONTEXT/uml-build/plan_data.py`. El estado de cada tarea es su último campo (`HECHO`, `CURSO` o `PEND`); cada avance se añade como una fila nueva al final de `BITACORA`.
2. Se ejecuta `python build_plan.py`: escribe a la vez `docs/plan-implementacion.html` y `docs/plan-implementacion.md`.
3. Se ejecuta `python check.py`, y luego `git commit` y `git push`.
4. Al cerrar una fase se anota en la bitácora la fecha, la fase, qué cambió y el commit.

| Estado | Qué significa |
|---|---|
| pendiente | No se ha empezado. El criterio de la columna «Hecho cuando» no se cumple. |
| en curso | Hay trabajo hecho, pero el criterio no se cumple entero. No cuenta como avance en el porcentaje. |
| hecho | El criterio se puede enseñar: una prueba que pasa, un comando que responde, un archivo que existe. |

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

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F0-T1 | **Publicar el plan y su registro de avance.** Entregable: esta página, `docs/plan-implementacion.html`, y su versión `docs/plan-implementacion.md`, generadas por `build_plan.py` desde `plan_data.py`. | la página está enlazada desde `index.html` y `check.py` sale limpio | — | hecho |
| F0-T2 | **Crear el esqueleto del monorepo.** Entregable: carpetas `api-gateway/`, `ms-productos/`, `ms-solicitudes/`, `frontend/`, `postman/` y `docs/diagramas/`, más `.gitignore`. | el árbol coincide con el de la especificación (§2.1) y `git status` no ofrece `target/`, `node_modules/`, `.env` ni `dist/` | ENT-01, ENT-05 | pendiente |
| F0-T3 | **POM de cada módulo.** Entregable: `pom.xml` de `ms-productos`, `ms-solicitudes` y `api-gateway` con las dependencias de §3.1 (Resilience4j en ms-solicitudes; Spring Cloud Gateway en el gateway). | `mvn -q -DskipTests package` produce un jar en los tres módulos y `mvn -q dependency:tree` resuelve sin conflictos | RT-01, RT-05 | pendiente |
| F0-T4 | **application.yml base de los tres módulos.** Entregable: los tres `application.yml` con `server.port` (8080, 8081, 8082), datasource, flyway, kafka, jwt, actuator y springdoc, con los valores de §14.2. | cada módulo arranca con `mvn spring-boot:run` sin fallos de enlace de propiedades y escucha en su puerto | RT-01 | pendiente |
| F0-T5 | **Variables de entorno de ejemplo.** Entregable: `.env.example` con `POSTGRES_USER`, `POSTGRES_PASSWORD`, `JWT_SECRET` y `JWT_ISSUER`; `.env` dentro de `.gitignore`. | `.env.example` se versiona, `.env` no, y ninguna contraseña aparece en el YAML ni en el código | ENT-04, VER-06 | pendiente |

### Bloque B2 · ms-productos (F1–F4)

El catálogo completo: dominio con sus reglas, persistencia con Flyway, API REST con errores y correlación, seguridad, caché y publicación del evento de desactivación.

#### F1 · ms-productos: dominio — pendiente

**Objetivo.** El agregado y sus objetos de valor con todas las reglas del PDF, probados sin levantar Spring. Si esta fase sale mal, las reglas quedan repartidas por el controlador y ya no se pueden probar.

**Depende de.** F0

**Puerta de salida.** `mvn -q test -Dtest=ProductoTest` verde y el paquete `domain` sin imports de Spring ni de JPA

**Requisitos.** PRD-01, RN-01, RN-02, RN-03, RN-04, RT-04

**Especificación.** §4.1, §6.1

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F1-T1 | **Objetos de valor del catálogo.** Entregable: `CodigoProducto`, `TasaInteres`, `Monto`, `Moneda`, `TipoProducto` con `admite(moneda)` y `EstadoProducto`. | cada constructor rechaza con `DatosInvalidosException` lo que fija §4.1 (código de 2 a 20 con su patrón, tasa entre 0 y 100, monto no negativo) y `equals`/`hashCode` son por valor | RN-01, RN-02, RN-03 | pendiente |
| F1-T2 | **Agregado Producto.** Entregable: `Producto` con `registrar`, `actualizar`, `desactivar`, `reactivar`, `estaActivo` y los privados `validarActualizable` y `validarMonedaPermitida`. | `registrar` asigna id y fechas; `actualizar` no toca código, tipo ni estado y falla en INACTIVO; `desactivar` sobre un inactivo no cambia `actualizadoEn` | PRD-01, PRD-04, PRD-05, RN-04 | pendiente |
| F1-T3 | **Excepciones de dominio.** Entregable: `ErrorDeNegocio` como base y sus hijas `DatosInvalidosException`, `ProductoInactivoException`, `CodigoDuplicadoException`, `VersionDesactualizadaException` y `ProductoNoEncontradoException`. | cada excepción lleva `codigo`, `mensaje` y `HttpStatus` de la tabla de §3.2, y el dominio no importa nada de Spring | RT-07, PA-01 | pendiente |
| F1-T4 | **Pruebas del agregado.** Entregable: `ProductoTest` con las 9 pruebas de §12.1: alta activa e inactiva, tasa, monto, USD por tipo, código, actualizar en inactivo, código inmutable, desactivar y reactivar. | `mvn -q test -Dtest=ProductoTest` sale verde y las 9 pruebas existen con esos nombres | RT-04 | pendiente |
| F1-T5 | **Puertos de dominio.** Entregable: `GestionProductosUseCase`, `ProductoRepository`, `ProductoEventoPublisher` con `publicar(evento)` y el record `Evento`. | las firmas coinciden con el diagrama de clases y el paquete `domain` no depende de `infrastructure` | PA-01 | pendiente |

#### F2 · ms-productos: persistencia — pendiente

**Objetivo.** La tabla `producto` tal como la dibuja el modelo de datos, con sus restricciones como última línea de defensa, y el adaptador JPA que implementa el puerto del dominio.

**Depende de.** F1

**Puerta de salida.** `ProductoJpaAdapterIT` verde contra PostgreSQL 16 en Testcontainers

**Requisitos.** PRD-03, RN-01, RT-02, DIA-02

**Especificación.** §8.1, §8.2, §8.3

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F2-T1 | **Migración V1 de productos.** Entregable: `db/migration/V1__crear_producto.sql` con la tabla `producto`, `uq_producto_codigo` y los 6 CHECK de §8.1. | Flyway aplica sobre una base vacía y la tabla queda con 12 columnas y las 7 restricciones con los nombres del modelo de datos | DIA-02, RT-02 | pendiente |
| F2-T2 | **Entidad y mapper.** Entregable: `ProductoEntity` con `@Version`, `@Enumerated(STRING)` y `codigo` no actualizable; `ProductoMapper` de ida y vuelta. | el viaje entidad a agregado y de vuelta conserva `version`, fechas y objetos de valor | PA-01 | pendiente |
| F2-T3 | **Repositorio Spring Data.** Entregable: `ProductoJpaRepository` con `findByCodigo`, `existsByCodigo` y `JpaSpecificationExecutor`; una `Specification` por criterio no nulo y orden por `codigo`. | el listado filtra por tipo, estado y rango de tasa, y pagina con `Pageable` | PRD-03 | pendiente |
| F2-T4 | **Adaptador JPA.** Entregable: `ProductoJpaAdapter` que implementa `ProductoRepository`, guarda con `saveAndFlush` y traduce la violación de `uq_producto_codigo` a `CodigoDuplicadoException`. | un alta con código repetido responde 409 y no 500 | RN-01, RT-07 | pendiente |
| F2-T5 | **Prueba de integración de persistencia.** Entregable: `ProductoJpaAdapterIT` con Testcontainers PostgreSQL 16. | cubre guardar y buscar por código, el duplicado, `@Version` y los filtros del listado | PA-09, RT-04 | pendiente |

#### F3 · ms-productos: aplicación y web — pendiente

**Objetivo.** El caso de uso, las cinco rutas de §5.1 a §5.5, el JSON único de error y el filtro que pone el `X-Correlation-Id` en el MDC. Al terminar, el catálogo se puede usar por HTTP.

**Depende de.** F1, F2

**Puerta de salida.** `ProductoControllerTest` verde y las cinco rutas visibles en `/swagger-ui.html`

**Requisitos.** PRD-01, PRD-02, PRD-03, PRD-04, PRD-05, RT-07, PA-07, PA-08

**Especificación.** §5.1–5.5, §6.1

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F3-T1 | **Servicio de aplicación.** Entregable: `GestionProductosServicio` con `registrar`, `consultarPorCodigo`, `listar(filtro, pagina)`, `actualizar`, `desactivar` y `reactivar`. | registrar comprueba `existePorCodigo` antes de guardar y actualizar compara el `version` recibido, lanzando `VersionDesactualizadaException` si no coincide | PRD-01, PRD-04, PRD-05 | pendiente |
| F3-T2 | **DTO de entrada y salida.** Entregable: `ProductoRequest`, `ProductoActualizarRequest` (con `version`), `ProductoResponse`, `FiltroProducto`, `PaginaRespuesta` y `ProductoWebMapper`. | los JSON de §5.1 a §5.4 se leen y escriben con esos campos, en camelCase y con dos decimales en importes y tasa | §3.5, §5 | pendiente |
| F3-T3 | **Controlador de productos.** Entregable: `ProductoController` con las cinco rutas, `@PreAuthorize` por método y `Location` en el 201. | POST devuelve 201 con `Location: /api/productos/{codigo}`; el listado fuerza `estado = ACTIVO` si el rol no es ADMINISTRADOR; DELETE responde 204 | PRD-01, PRD-02, PRD-03, PRD-05 | pendiente |
| F3-T4 | **Errores con el JSON único.** Entregable: `ErrorRespuesta` y `ManejadorErrores` con `@RestControllerAdvice`, cubriendo los 11 códigos de §3.2. | 400, 404 y 409 devuelven `{codigo, mensaje, correlationId}` con el mismo formato que usará ms-solicitudes | RT-07 | pendiente |
| F3-T5 | **Filtro de correlación.** Entregable: `CorrelationIdFilter` con `HEADER = "X-Correlation-Id"`, MDC y limpieza en `finally`; patrón de log con `%X{correlationId}`. | sin cabecera se genera un UUID, se devuelve en la respuesta y aparece en cada línea de log de la petición | PA-07 | pendiente |
| F3-T6 | **Prueba del controlador.** Entregable: `ProductoControllerTest` con `@WebMvcTest`. | 401 sin token, 403 con rol CLIENTE en POST, 201 con ADMINISTRADOR y listado con estado forzado para CLIENTE | RT-04 | pendiente |

#### F4 · ms-productos: seguridad, caché y eventos — pendiente

**Objetivo.** Cerrar el servicio: el token se valida aquí aunque ya lo haya validado el gateway, la consulta por código sale de la caché y la desactivación publica el evento que mueve a ms-solicitudes.

**Depende de.** F3

**Puerta de salida.** `KafkaEventoPublisherIT` verde y las pruebas de F1 y F3 siguen pasando

**Requisitos.** COM-02, PA-02, PA-06, RN-06, RT-03

**Especificación.** §3.3, §9, §10.1

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F4-T1 | **Seguridad del servicio.** Entregable: `SeguridadConfig` con `securityFilterChain`, rutas públicas de Swagger y actuator, `@EnableMethodSecurity`; `JwtAuthenticationFilter` y el mapeo de la claim `roles` a `ROLE_*`. | con token ADMINISTRADOR la escritura pasa; con CLIENTE responde 403; sin token, 401 | PA-06 | pendiente |
| F4-T2 | **Configuración de caché.** Entregable: `CacheConfig` con `@EnableCaching`, `CaffeineCacheManager`, la caché `productos` y `ttl` de 10 minutos. | dos consultas seguidas del mismo código llegan una sola vez al repositorio | PA-02, RN-06 | pendiente |
| F4-T3 | **Anotaciones de caché en el servicio.** Entregable: `@Cacheable("productos")` en `consultarPorCodigo` y `listar`; `@CacheEvict(allEntries = true)` en registrar, actualizar, desactivar y reactivar. | tras un PUT la siguiente consulta devuelve el valor nuevo y no el de la caché | PA-02 | pendiente |
| F4-T4 | **Publicador de eventos.** Entregable: `KafkaEventoPublisher` con `KafkaTemplate`, topic `productos.eventos` por configuración, bean `NewTopic` y publicación después del commit. | al desactivar un producto activo sale un mensaje con `id`, `codigoProducto`, `ocurridoEn` y el `correlationId` del MDC, con clave `codigoProducto` | COM-02, RT-03 | pendiente |
| F4-T5 | **Prueba del publicador.** Entregable: `KafkaEventoPublisherIT` con Testcontainers Kafka. | el mensaje llega al topic con los cuatro campos y la clave; desactivar un producto ya inactivo no publica nada | COM-02, PA-09 | pendiente |

### Bloque B3 · ms-solicitudes (F5–F9)

Las solicitudes: dominio y validador, persistencia con el índice único parcial, cliente REST con timeout, reintentos y circuit breaker, API y consumo idempotente del evento.

#### F5 · ms-solicitudes: dominio — pendiente

**Objetivo.** El agregado `Solicitud`, la instantánea del producto consultado y el validador con su orden estable de motivos. Se prueba sin Spring, igual que el dominio del catálogo.

**Depende de.** F0

**Puerta de salida.** `ValidadorSolicitudTest` y `SolicitudTest` verdes

**Requisitos.** SOL-01, SOL-02, RN-01, RN-02, RN-03, RT-04

**Especificación.** §4.2, §6.2

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F5-T1 | **Objetos de valor locales.** Entregable: `DocumentoCliente`, `Monto`, `Moneda`, `CodigoProducto` y `TasaInteres` como copias propias, sin librería compartida. | `DocumentoCliente` admite de 6 a 20 caracteres alfanuméricos y el resto replica las reglas de ms-productos | RN-01, RN-02, PA-01 | pendiente |
| F5-T2 | **Instantánea del producto.** Entregable: `ProductoConsultado` con `cubreMonto(importe)` y `monedaCoincide(moneda)`. | un importe igual al mínimo cubre, y la moneda se compara con el texto que devolvió el catálogo | COM-01 | pendiente |
| F5-T3 | **Agregado Solicitud.** Entregable: `Solicitud` con `crear`, `aprobar`, `rechazar`, `estaPendiente`, `esDelProducto`, `actualizarInstantanea` y `exigirEstadoPendiente`. | `crear` deja PENDIENTE sin motivo; aprobar o rechazar sobre un estado final lanza `SolicitudNoPendienteException`; `actualizarInstantanea` admite null | SOL-01, SOL-02 | pendiente |
| F5-T4 | **Validador de solicitudes.** Entregable: `ValidadorSolicitud` como componente sin estado, con `validar(producto, monto, moneda)` devolviendo `Optional`. | el orden es el de §4.2 (producto nulo, inactivo, moneda y monto) y devuelve vacío cuando todo cumple | COM-01, RN-03 | pendiente |
| F5-T5 | **Enums y pruebas de dominio.** Entregable: `EstadoSolicitud` con `esFinal()`, `MotivoRechazo` con sus cinco valores, `ValidadorSolicitudTest` y `SolicitudTest`. | las 7 pruebas de §12.2 pasan, incluido el orden de motivos y el importe exacto al mínimo | RT-04 | pendiente |

#### F6 · ms-solicitudes: persistencia e idempotencia — pendiente

**Objetivo.** Las tablas `solicitud` y `evento_procesado`, el índice único parcial de RN-05 y las dos piezas que no se pueden hacer con JPA de libro: el UPDATE masivo que sube `version` y el INSERT que no falla con un evento repetido.

**Depende de.** F5

**Puerta de salida.** `SolicitudJpaAdapterIT` verde con las restricciones y el índice parcial

**Requisitos.** RN-05, RT-02, PA-04, DIA-02

**Especificación.** §8.1, §8.2, §8.3

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F6-T1 | **Migración V1 de solicitudes.** Entregable: `V1__crear_solicitud.sql` con las tablas `solicitud` y `evento_procesado` y los 5 CHECK de §8.1. | Flyway aplica sobre una base vacía y el esquema coincide con la figura 2 del modelo de datos | DIA-02, RT-02 | pendiente |
| F6-T2 | **Índices de solicitud.** Entregable: `V2__indice_pendiente.sql` con `ux_solicitud_pendiente` (único parcial), `ix_solicitud_documento` e `ix_solicitud_producto`. | dos PENDIENTE del mismo documento y código fallan por el índice, y una APROBADA convive con una PENDIENTE | RN-05 | pendiente |
| F6-T3 | **Entidad con instantánea incrustada.** Entregable: `SolicitudEntity` con `@Version` y `@Embedded ProductoConsultadoEmbeddable` con las cinco columnas `producto_*` anulables. | con instantánea nula el viaje de ida y vuelta devuelve null, y con datos devuelve el objeto de valor completo | PA-01 | pendiente |
| F6-T4 | **Repositorio y adaptador.** Entregable: `SolicitudJpaRepository` con `existsByDocumentoAndCodigoProductoAndEstado`, `findByDocumentoOrderByCreadoEnDesc` y el UPDATE masivo con `s.version = s.version + 1`; `SolicitudJpaAdapter` traduce `ux_solicitud_pendiente` a 409. | `rechazarPendientes` devuelve las filas afectadas y sube `version` en cada una | RN-05 | pendiente |
| F6-T5 | **Idempotencia en la base.** Entregable: `EventoProcesado` y `EventoProcesadoRepository.insertarSiNoExiste` con `insert … on conflict (evento_id) do nothing`. | dos inserciones del mismo evento dejan una sola fila y la segunda devuelve 0 | PA-04 | pendiente |

#### F7 · ms-solicitudes: cliente REST y resiliencia — pendiente

**Objetivo.** La llamada al catálogo con su contrato: 2 s de espera, dos reintentos, circuit breaker por fuera y un fallback que se convierte en 503. Es la parte que exige COM-01, COM-03 y PA-03.

**Depende de.** F5

**Puerta de salida.** `ProductoClienteRestTest` verde con `MockRestServiceServer`

**Requisitos.** COM-01, COM-03, PA-03, PA-07, RT-04

**Especificación.** §10.2, §3.3, §3.4

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F7-T1 | **Cliente del catálogo.** Entregable: `ProductoClienteRest` con `RestClient`, URL base `productos.catalogo.url`, espera de 2 s y `obtenerProducto(codigo)`. | 200 devuelve `ProductoConsultado`, 404 devuelve null y 5xx o timeout lanzan `CatalogoNoDisponibleException` | COM-01, COM-03 | pendiente |
| F7-T2 | **Configuración de resiliencia.** Entregable: `ResilienciaConfig` con `circuitBreakerFactory` y `retryRegistry`; instancia `catalogo` con los valores de §10.2 (ventana de 10 llamadas, 50 %, 30 s abierto, 3 sondas, 3 intentos). | el circuit breaker envuelve al reintento: la ventana cuenta llamadas lógicas y no intentos | PA-03 | pendiente |
| F7-T3 | **Fallback y traducción a 503.** Entregable: `fallback(codigo, ex)`, que lanza `CatalogoNoDisponibleException`, y su traducción a 503 en el manejador de errores. | con el circuito abierto no sale ninguna petición y la respuesta es 503 con mensaje y `correlationId` | COM-03, RT-07 | pendiente |
| F7-T4 | **Correlación y token en la llamada saliente.** Entregable: `CorrelationIdInterceptor`, que añade `X-Correlation-Id` desde el MDC, y el reenvío de la cabecera `Authorization`. | el catálogo recibe las dos cabeceras y el `X-Correlation-Id` de la respuesta coincide con el de la petición original | PA-07, PA-06 | pendiente |
| F7-T5 | **Prueba del cliente.** Entregable: `ProductoClienteRestTest` con `MockRestServiceServer`. | cubre 200, 404, 500, timeout y circuito abierto; es la prueba que simula la respuesta del otro microservicio | RT-04, PA-03 | pendiente |

#### F8 · ms-solicitudes: aplicación, web y seguridad — pendiente

**Objetivo.** Los casos de uso de crear, aprobar, consultar y listar, con la revalidación del catálogo al aprobar, más las cuatro rutas de §5.6 a §5.9 y la misma seguridad y el mismo JSON de error que el otro servicio.

**Depende de.** F6, F7

**Puerta de salida.** `GestionSolicitudesServicioTest` y `SolicitudControllerTest` verdes

**Requisitos.** SOL-01, SOL-02, SOL-03, PA-06, RT-07

**Especificación.** §5.6–5.9, §7.1, §7.2

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F8-T1 | **Caso de uso crear.** Entregable: `GestionSolicitudesServicio.crear`: valida el documento, comprueba `existePendiente` antes de llamar al catálogo, consulta, valida y guarda PENDIENTE o RECHAZADA con motivo. | los seis casos de creación de §12.2 pasan, incluido el 409 sin llamada al catálogo y el 503 sin guardar | SOL-01, RN-05, COM-01, COM-03 | pendiente |
| F8-T2 | **Caso de uso aprobar.** Entregable: `aprobar(id, asesor)`: exige PENDIENTE, revalida el catálogo, actualiza la instantánea y aprueba o rechaza según `validar`. | si al revalidar aparece un motivo, la solicitud queda RECHAZADA con ese motivo y la respuesta es 200 | SOL-02 | pendiente |
| F8-T3 | **Consultas.** Entregable: `consultar(id)` y `listarPorCliente(documento, pagina)` en transacciones de solo lectura. | una solicitud inexistente da 404 y el listado sale ordenado por fecha de creación descendente | SOL-03 | pendiente |
| F8-T4 | **Controlador de solicitudes.** Entregable: `SolicitudController` con las cuatro rutas, `@PreAuthorize` y los DTO `CrearSolicitudRequest` y `SolicitudResponse`. | los códigos y cuerpos de §5.6 a §5.9 se cumplen, incluido el 201 con el estado resultante | SOL-01, SOL-02, SOL-03 | pendiente |
| F8-T5 | **Seguridad, errores y correlación del servicio.** Entregable: `SeguridadConfig`, `JwtAuthenticationFilter`, `CorrelationIdFilter` y `ManejadorErrores` con el mismo JSON que ms-productos. | CLIENTE en la aprobación recibe 403, ASESOR 200, y un 409 devuelve los tres campos | PA-06, PA-07, RT-07 | pendiente |
| F8-T6 | **Pruebas de servicio y controlador.** Entregable: `GestionSolicitudesServicioTest` (9 casos) y `SolicitudControllerTest`. | pasan, y en el caso duplicado se verifica que el catálogo no se llamó | RT-04 | pendiente |

#### F9 · ms-solicitudes: consumo del evento — pendiente

**Objetivo.** El extremo consumidor de COM-02: llega `ProductoDesactivado`, se registra una sola vez y las solicitudes pendientes de ese producto pasan a RECHAZADA con motivo `PRODUCTO_DESACTIVADO`.

**Depende de.** F6, F8

**Puerta de salida.** `ProductoDesactivadoListenerIT` verde, incluido el reenvío

**Requisitos.** COM-02, PA-04

**Especificación.** §7.3, §9

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F9-T1 | **Mensaje propio del consumidor.** Entregable: `EventoProductoDesactivado` y la configuración del consumidor: `JsonDeserializer` sin cabeceras de tipo, grupo `ms-solicitudes` y paquetes de confianza. | un JSON con los cuatro campos publicado en el topic se deserializa a ese record | COM-02 | pendiente |
| F9-T2 | **Tienda de idempotencia.** Entregable: `IdempotenciaStore.procesarUnaVez(eventoId, productoId, accion)` sobre `insertarSiNoExiste`. | si el insert devuelve 0 filas la acción no se ejecuta y el reenvío no cambia nada | PA-04 | pendiente |
| F9-T3 | **Escucha del evento.** Entregable: `ProductoDesactivadoListener.onProductoDesactivado(evento)`: escribe el `correlationId` en el MDC y ejecuta el rechazo dentro de `procesarUnaVez`. | el insert en `evento_procesado` y el update de las pendientes se confirman juntos o no se confirma ninguno | COM-02, PA-04, PA-07 | pendiente |
| F9-T4 | **Rechazo masivo en el caso de uso.** Entregable: `rechazarPendientes(codigo, eventoId)` transaccional, que llama al repositorio y devuelve las filas afectadas. | solo cambia solicitudes PENDIENTE de ese código; las APROBADA y RECHAZADA quedan intactas | COM-02 | pendiente |
| F9-T5 | **Prueba de integración del consumo.** Entregable: `ProductoDesactivadoListenerIT` con Testcontainers PostgreSQL y Kafka. | un evento rechaza las pendientes con `PRODUCTO_DESACTIVADO` y el reenvío del mismo evento deja una sola fila en `evento_procesado` | PA-04, PA-09 | pendiente |

### Bloque B4 · Entrada y frontend (F10–F12)

El API Gateway como entrada única, la SPA Angular y el docker compose que levanta los siete contenedores con un comando.

#### F10 · api-gateway — pendiente

**Objetivo.** La entrada única: dos rutas por prefijo y un filtro que valida el token y decide el rol antes de que la petición llegue al servicio. Se puede construir en paralelo con B2 y B3; se prueba cuando F3 y F8 están en pie.

**Depende de.** F0

**Puerta de salida.** Las nueve rutas responden por el 8080 con los códigos de rol de §5

**Requisitos.** PA-05, PA-06, PA-07, PA-08

**Especificación.** §1, §3.3, §14.2

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F10-T1 | **Rutas del gateway.** Entregable: `RutasGateway` en `application.yml`: `/api/productos/**` a `http://ms-productos:8081` y `/api/solicitudes/**` a `http://ms-solicitudes:8082`. | una petición a `/api/productos` por el 8080 llega al servicio y devuelve su respuesta | PA-05 | pendiente |
| F10-T2 | **Filtro global de JWT.** Entregable: `JwtGlobalFilter`: valida firma HS256, vigencia y emisor; 401 si falta o no vale; regla de rol por prefijo y método; 403 si el rol no alcanza. | la matriz de roles de §5 se cumple en el gateway, antes de llegar al servicio | PA-06 | pendiente |
| F10-T3 | **Propagación de cabeceras.** Entregable: el gateway reenvía `Authorization` y `X-Correlation-Id`, y genera el identificador si el cliente no lo manda. | la respuesta trae el mismo `X-Correlation-Id` que entró y el servicio lo ve en su MDC | PA-07 | pendiente |
| F10-T4 | **Documentación y salud.** Entregable: springdoc con la especificación agregada de los dos servicios en `/swagger-ui.html` y `/actuator/health`. | el Swagger del gateway lista las nueve rutas y el health responde UP | PA-08 | pendiente |

#### F11 · frontend Angular — pendiente

**Objetivo.** La SPA de PA-11: catálogo con filtros, formulario de solicitud y el interceptor que pone el token y el identificador de correlación en cada llamada. Sin pantalla de login: el token se carga en `sessionStorage`.

**Depende de.** F10

**Puerta de salida.** El catálogo y el formulario funcionan en el navegador contra el compose

**Requisitos.** PA-11, PA-06, PA-07

**Especificación.** §13

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F11-T1 | **Proyecto Angular y rutas.** Entregable: proyecto en `frontend/` con `proxy.conf.json`, rutas `/catalogo` y `/solicitudes/nueva/:codigo` y redirección al catálogo. | `ng serve` levanta en 4200 y las llamadas a `/api` salen hacia el gateway | PA-11 | pendiente |
| F11-T2 | **Modelos y servicios HTTP.** Entregable: `Producto`, `Solicitud` y `FiltroCatalogo`; `ProductoService` con `listar` y `obtener`; `SolicitudService` con `crear` y `listar`. | los campos coinciden con los JSON de §5 y el proyecto compila | PA-11 | pendiente |
| F11-T3 | **Interceptor y sesión.** Entregable: `AuthInterceptor`, que añade `Authorization: Bearer` y `X-Correlation-Id`; token en `sessionStorage` con clave `token`. | cada llamada sale con las dos cabeceras y siempre hacia `/api` | PA-06, PA-07 | pendiente |
| F11-T4 | **Pantalla de catálogo.** Entregable: `CatalogoComponent` con `productos`, `filtro`, `ngOnInit`, `buscar` y `abrirSolicitud`. | lista los productos activos, filtra y navega al formulario con el código elegido | PRD-03 | pendiente |
| F11-T5 | **Formulario de solicitud.** Entregable: `SolicitudFormComponent` con `form`, `enviando`, `enviar` y `manejarError`. | muestra PENDIENTE, RECHAZADA con su motivo y los errores 400, 409 y 503 con mensaje legible y `correlationId` | SOL-01, RT-07 | pendiente |

#### F12 · contenedores y docker compose — pendiente

**Objetivo.** Los siete contenedores y el arranque ordenado de RT-06. Al terminar esta fase, `docker compose up --build` es la única instrucción que necesita quien evalúa (ENT-06).

**Depende de.** F3, F8, F9, F10, F11

**Puerta de salida.** `docker compose up --build` deja los siete contenedores sanos y la prueba de humo pasa

**Requisitos.** RT-06, VER-02, COM-02

**Especificación.** §14.1

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F12-T1 | **Imágenes de los servicios.** Entregable: `Dockerfile` multi-etapa en los tres módulos Java (maven 3.9 con JDK 17 para compilar, JRE 17 alpine para ejecutar) y en `frontend` (node 20 alpine y nginx 1.27 alpine). | cada imagen construye con `docker build` y el contenedor arranca | RT-06 | pendiente |
| F12-T2 | **docker-compose completo.** Entregable: siete servicios con healthchecks, `depends_on` con condición de sano, volúmenes `pg-productos`, `pg-solicitudes` y `kafka-data`, y solo 4200 y 8080 publicados. | `docker compose config` valida y los siete contenedores quedan sanos | RT-06 | pendiente |
| F12-T3 | **Kafka en KRaft y creación del topic.** Entregable: broker `apache/kafka` de un nodo con auto-creación desactivada y el bean `NewTopic` en ms-productos. | el topic `productos.eventos` existe al arrancar y el consumidor recibe lo que publica ms-productos | COM-02 | pendiente |
| F12-T4 | **nginx del frontend.** Entregable: `nginx.conf` con `try_files $uri $uri/ /index.html` y `location /api/` hacia `http://api-gateway:8080`. | recargar `/catalogo` en el navegador no da 404 y las llamadas a `/api` llegan al gateway | PA-11, PA-05 | pendiente |
| F12-T5 | **Prueba de humo del compose.** Entregable: guion de comprobaciones con `curl`: crear producto, consultarlo, crear una solicitud PENDIENTE y otra RECHAZADA, aprobar, desactivar y ver el rechazo por evento. | las llamadas devuelven los códigos esperados y `docker compose down -v && docker compose up --build` repite el resultado desde cero | VER-02, VER-03, RT-06 | pendiente |

### Bloque B5 · Cierre (F13–F16)

Pruebas de integración con Testcontainers, cobertura, pipeline, README con los ocho puntos y la entrega.

#### F13 · pruebas de integración y cobertura — pendiente

**Objetivo.** Lo que no se puede probar con dobles: PostgreSQL de verdad para las restricciones y Kafka de verdad para el mensaje. Testcontainers y JaCoCo son PA-09.

**Depende de.** F2, F4, F6, F9

**Puerta de salida.** `mvn verify` verde en los dos servicios y reporte de JaCoCo generado

**Requisitos.** PA-09, RT-04

**Especificación.** §12

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F13-T1 | **Testcontainers y failsafe.** Entregable: dependencias de Testcontainers y `maven-failsafe-plugin`, para que `*IT` corra en `verify` y `*Test` en `test`. | `mvn verify` ejecuta unitarias y de integración en los dos servicios | PA-09, RT-04 | pendiente |
| F13-T2 | **Integración de persistencia.** Entregable: `ProductoJpaAdapterIT` y `SolicitudJpaAdapterIT`. | cubren los CHECK, el índice único parcial y el incremento de `version` en el update masivo | PA-09, RN-05 | pendiente |
| F13-T3 | **Integración de mensajería.** Entregable: `KafkaEventoPublisherIT` y `ProductoDesactivadoListenerIT`. | cubren los cuatro campos, la clave del mensaje y el reenvío idempotente | PA-04, PA-09 | pendiente |
| F13-T4 | **Cobertura.** Entregable: `jacoco-maven-plugin` con `prepare-agent` y `report` en `verify`. | el reporte queda en `target/site/jacoco/index.html` y el README lo enlaza | PA-09 | pendiente |

#### F14 · pipeline de integración continua — pendiente

**Objetivo.** Que las pruebas corran solas en cada push. Es PA-10, el punto adicional que el PDF marca como opcional; va después de F13 porque el pipeline ejecuta lo que F13 dejó verde.

**Depende de.** F11, F13

**Puerta de salida.** El workflow termina en verde en GitHub Actions

**Requisitos.** PA-10

**Especificación.** §12, §14.3

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F14-T1 | **Workflow de integración continua.** Entregable: `.github/workflows/ci.yml` con `mvn -B verify` en los dos servicios y `npm test` en el frontend. | corre en cada push y falla si una prueba falla | PA-10 | pendiente |
| F14-T2 | **Pruebas del frontend.** Entregable: al menos una prueba de servicio o de componente para `ProductoService` o `CatalogoComponent`. | `npm test` corre en local y en el pipeline | PA-10, RD-05 | pendiente |

#### F15 · README, Postman y supuestos — pendiente

**Objetivo.** Los ocho puntos de RD-01 a RD-08. Es la única puerta de entrada que tiene quien evalúa: si el README no basta, el resto no se mira (ENT-06).

**Depende de.** F12

**Puerta de salida.** Una persona con Git y Docker sigue el README y llega a la SPA sin preguntar

**Requisitos.** RD-01, RD-02, RD-03, RD-04, RD-05, RD-06, RD-07, RD-08, ENT-06, VER-04, VER-05

**Especificación.** §14.3

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F15-T1 | **README: solución y decisiones.** Entregable: RD-01 con Kafka frente a RabbitMQ, dos bases, el índice parcial de RN-05, gateway y doble capa, e instantánea del producto. | cada decisión dice también qué alternativa se descartó y por qué | RD-01 | pendiente |
| F15-T2 | **README: requisitos, arranque y puertos.** Entregable: RD-02, RD-03 y RD-04: Docker con Compose v2, `cp .env.example .env`, `docker compose up --build`, URLs, usuarios de prueba con token y cómo regenerarlo. | alguien con Git y Docker sigue el README en una máquina limpia y llega a la SPA | RD-02, RD-03, RD-04, ENT-06 | pendiente |
| F15-T3 | **README: pruebas, ejemplos y adicionales.** Entregable: RD-05, RD-06 y RD-07: comandos de prueba, colección `postman/banco-tecnica.postman_collection.json` con variable `token` y PA-01 a PA-11 con una línea y dónde verlo. | la colección importa en Postman y corre de arriba abajo contra el compose | RD-05, RD-06, RD-07 | pendiente |
| F15-T4 | **README: supuestos, mejoras y diagramas.** Entregable: RD-08 con los supuestos de §16 y los de cada página, qué se mejoraría con más tiempo, y los tres diagramas (más la vista de despliegue) enlazados o copiados a `docs/diagramas/`. | DIA-01, DIA-02 y DIA-03 son alcanzables desde el README y los supuestos coinciden con la especificación | RD-08, VER-05 | pendiente |

#### F16 · cierre: verificación y entrega — pendiente

**Objetivo.** Repasar la lista de verificación con evidencia, cruzar el código contra el diseño y entregar. Es la fase que evita que un requisito cumplido se pierda por no poder demostrarlo.

**Depende de.** F13, F14, F15

**Puerta de salida.** La lista VER-01 a VER-06 está marcada con evidencia y el tag v1.0.0 existe

**Requisitos.** VER-01, VER-02, VER-03, VER-04, VER-05, VER-06

**Especificación.** §15, §16

| ID | Tarea y entregable | Hecho cuando | Refs | Estado |
|---|---|---|---|---|
| F16-T1 | **Repaso de la lista de verificación.** Entregable: checklist de VER-01 a VER-06 con la evidencia de cada punto: compilación, compose desde cero, pruebas, diagramas, README y secretos. | cada punto tiene un comando o un enlace que lo demuestra | VER-01, VER-02, VER-03, VER-04, VER-05, VER-06 | pendiente |
| F16-T2 | **Revisión de coherencia con el diseño.** Entregable: cruce de nombres, rutas, estados, códigos de error y tablas contra las páginas y la especificación. | no hay nombres renombrados y las diferencias son solo las declaradas en §16.1 | DIA-01, DIA-02, DIA-03 | pendiente |
| F16-T3 | **Datos de demostración.** Entregable: script o instrucciones que dejan cinco productos (uno por tipo) y solicitudes en los tres estados. | tras el arranque el catálogo y los listados se ven poblados para la demostración | RD-06 | pendiente |
| F16-T4 | **Limpieza del repositorio.** Entregable: revisión de `git status`, sin `target/`, `node_modules/`, `.env` ni capturas temporales versionadas. | el repositorio queda con lo justo y los commits cuentan el avance | ENT-03, ENT-05, VER-06 | pendiente |
| F16-T5 | **Entrega.** Entregable: tag `v1.0.0`, README con el enlace al repositorio y comprobación final de la fecha límite. | el repositorio es clonable y `docker compose up --build` funciona desde cero en un equipo limpio | VER-01, VER-02, PC-01 | pendiente |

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
| 2026-12-28 | F0 | Se publica el plan: 17 fases, 81 tareas, tablero de avance, orden de dependencias, trazabilidad y bitácora. F0-T1 pasa a hecho; el resto queda pendiente. | docs/plan-implementacion.html · docs/plan-implementacion.md |

## Si el reloj aprieta: qué se recorta y en qué orden

El PDF pide unos mínimos obligatorios y once puntos adicionales opcionales (PC-02: no hace falta hacerlos todos). El orden de recorte va de menos a más: primero cae el pipeline, después el frontend y al final las pruebas de integración. Lo que no se recorta nunca es el canal REST, el canal de eventos ni el compose.

| Nivel | Qué entra | Qué se cae | Cómo se declara |
|---|---|---|---|
| **Nivel 1 · mínimo obligatorio** | F0 a F10, F12, F15 y F16: el catálogo, las solicitudes, los dos canales, el compose, el README y la verificación. Cubre RT-01 a RT-07, COM-01 a COM-03, RN-01 a RN-06, ENT-01 a ENT-06, RD-01 a RD-08 y los tres diagramas. | F11 (frontend), F13 (Testcontainers y JaCoCo), F14 (pipeline) y los PA que no son obligatorios. | Se anota en la bitácora, en RD-08 y en §16.2 de la especificación. El compose se queda con seis contenedores, sin `frontend`. |
| **Nivel 2 · recomendado** | Nivel 1 más F11 y F13: la SPA de PA-11 y las pruebas de integración de PA-09 con su reporte de cobertura. | F14 (pipeline) y los PA-02, PA-03, PA-04 y PA-08 si no diera el tiempo. | PA-10 queda declarado como no implementado en RD-07. |
| **Nivel 3 · completo** | Las 17 fases: los once puntos adicionales, con caché, resiliencia, idempotencia, gateway, seguridad, correlación, OpenAPI, Testcontainers, cobertura, pipeline y frontend. | Nada. | Es el estado que se entrega si el plan se cumple entero. |

**Regla:** un recorte se anuncia, no se esconde. Queda en la bitácora, en RD-08 y en §16.2 de la especificación, que es la lista de deuda declarada.
