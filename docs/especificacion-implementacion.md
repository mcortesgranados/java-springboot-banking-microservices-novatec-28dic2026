# Especificación para la implementación

**Prueba técnica · Líder Técnico Java — catálogo de productos financieros y solicitudes de apertura**

Versión 1.0 · 2026-12-28 · español · sin emojis

---

## 0. Para qué sirve este documento

Las seis páginas HTML de esta publicación son el análisis: casos de uso, clases, secuencia, estados, modelo de datos y arquitectura. Este documento las traduce a instrucciones de implementación para que el código que se escriba sea el que describen los diagramas: nombres, contratos, reglas, estados, tablas y configuración.

Tres reglas de uso:

1. **Los nombres no se renombran.** Clases, métodos, puertos, tablas, columnas, endpoints, cabeceras y propiedades son los publicados en las páginas. Este documento los repite tal cual.
2. **Lo que las páginas no fijan y hace falta para implementar va marcado como (decisión).** Son huecos que el análisis dejó abiertos a propósito; aquí se cierran con un valor concreto y una razón.
3. **Si algo de este documento choca con una página, manda la página** y se corrige este documento. Las diferencias declaradas están listadas en la sección 16.

### 0.1 Mapa de documentos

| Documento | Qué fija | Secciones de esta especificación |
|---|---|---|
| [index.html](index.html) | Los 62 requisitos del PDF, tal cual | 0.2, 15 |
| [casos-de-uso.html](casos-de-uso.html) | Actores, 27 casos de uso (UC-01 … UC-27), flujos, matriz de requisitos | 5, 6, 7, 11 |
| [diagrama-de-clases.html](diagrama-de-clases.html) | Tipos del dominio, atributos, métodos, puertos, adaptadores, transversales, frontend | 4, 10, 13 |
| [diagrama-de-secuencia.html](diagrama-de-secuencia.html) | Orden de llamadas al crear, aprobar y consumir el evento; códigos HTTP | 5, 7, 9, 11 |
| [diagrama-de-estados.html](diagrama-de-estados.html) | Las 2 máquinas de negocio y la del circuit breaker (PA-03) | 6, 10, 11 |
| [modelo-de-datos.html](modelo-de-datos.html) | Tablas, columnas, tipos, índices y restricciones; RN-05 | 8 |
| [arquitectura.html](arquitectura.html) | Componentes, canales, paquetes, contenedores, puertos, propiedades | 1, 2, 9, 10, 14 |
| [despliegue.html](despliegue.html) | Nodos y artefactos, puertos publicados, volúmenes y orden de arranque del compose (vista física; extra, no lo pide el PDF) | 14 |

El orden de trabajo está en el [plan de implementación por fases](plan-implementacion.html) —y su versión [plan-implementacion.md](plan-implementacion.md)—: 17 fases y 81 tareas derivadas de estas secciones, con su entregable, su criterio de hecho y el registro de avance.

### 0.2 Léxico de identificadores

| Prefijo | Significado | Dónde vive |
|---|---|---|
| `PRD`, `SOL`, `COM`, `RN`, `RT`, `PA`, `ENT`, `RD`, `DIA`, `VER`, `PC` | Requisitos del PDF: productos, solicitudes, comunicación, reglas, técnicos, adicionales, entrega, README, diagramas, verificación, plazo | `index.html` |
| `UC-01 … UC-27` | Casos de uso derivados | `casos-de-uso.html` |
| `DIA-01`, `DIA-02`, `DIA-03` | Los tres diagramas obligatorios: arquitectura, modelo de datos, secuencia | `arquitectura.html`, `modelo-de-datos.html`, diagrama 1 de secuencia |

---

## 1. Resumen de la solución

Dos microservicios Spring Boot 3 (Java 17) con una base PostgreSQL cada uno, un API Gateway como entrada única, un frontend Angular y Kafka como broker. Los servicios se hablan de dos formas: REST (consulta síncrona al catálogo) y eventos (aviso de desactivación).

| Componente | Responsabilidad | Puerto | Base |
|---|---|---|---|
| `frontend` | SPA Angular: catálogo, formulario de solicitud; nginx hace de proxy de `/api/**` | 4200 | — |
| `api-gateway` | Spring Cloud Gateway: `RutasGateway`, `JwtGlobalFilter` | 8080 | — |
| `ms-productos` | Catálogo: alta, consulta, listado, actualización, desactivación; caché; publica eventos | 8081 (interno) | `db-productos` → `ms_productos` |
| `ms-solicitudes` | Solicitudes: crear, aprobar, consultar, listar; consume eventos; idempotencia | 8082 (interno) | `db-solicitudes` → `ms_solicitudes` |
| `kafka` | Broker; topic `productos.eventos` | 9092 (interno) | — |

Rutas del gateway (publicadas en el diagrama de clases 5 como `RutasGateway`):

- `/api/productos/**` → `http://ms-productos:8081`
- `/api/solicitudes/**` → `http://ms-solicitudes:8082`

---

## 2. Repositorio y paquetes

### 2.1 Árbol (decisión)

Un solo repositorio con una carpeta por componente (ENT-01 lo permite).

```text
.
├── docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
├── postman/
│   └── banco-tecnica.postman_collection.json
├── api-gateway/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── pom.xml
│   └── src/main/
│       ├── java/com/banca/tecnica/gateway/...
│       └── resources/application.yml
├── ms-productos/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── pom.xml
│   └── src/
│       ├── main/java/com/banca/tecnica/productos/...
│       ├── main/resources/
│       │   ├── application.yml
│       │   └── db/migration/V1__crear_producto.sql
│       └── test/java/com/banca/tecnica/productos/...
├── ms-solicitudes/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── pom.xml
│   └── src/
│       ├── main/java/com/banca/tecnica/solicitudes/...
│       ├── main/resources/
│       │   ├── application.yml
│       │   └── db/migration/
│       │       ├── V1__crear_solicitud.sql
│       │       └── V2__indice_pendiente.sql
│       └── test/java/com/banca/tecnica/solicitudes/...
├── frontend/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── package.json
│   ├── nginx.conf
│   └── src/app/...
└── docs/
    └── diagramas/   (esta publicación: DIA-01, DIA-02, DIA-03 y el análisis; VER-05)
```

El paquete raíz `com.banca.tecnica` y la estructura de carpetas son (decisión): el PDF no los fija.

### 2.2 Paquetes Java por servicio (decisión)

Los nombres de clases y paquetes de dominio son los del diagrama de clases: `productos.domain.model` y `solicitudes.domain.model` aparecen en los títulos de los diagramas 1 y 2.

```text
ms-productos: com.banca.tecnica.productos
├── domain
│   ├── model        Producto, CodigoProducto, TasaInteres, Monto, Moneda, TipoProducto, EstadoProducto
│   └── port
│       ├── in       GestionProductosUseCase
│       └── out      ProductoRepository, ProductoEventoPublisher, Evento
├── application      GestionProductosServicio
└── infrastructure
    ├── web          ProductoController, dto/, ProductoWebMapper, CorrelationIdFilter, ManejadorErrores
    ├── persistence  ProductoJpaAdapter, ProductoJpaRepository, ProductoEntity, ProductoMapper
    ├── messaging    KafkaEventoPublisher, KafkaTopicoConfig
    └── config       CacheConfig, SeguridadConfig, OpenApiConfig

ms-solicitudes: com.banca.tecnica.solicitudes
├── domain
│   ├── model        Solicitud, DocumentoCliente, Monto, ProductoConsultado, ValidadorSolicitud,
│   │                CodigoProducto, TasaInteres, Moneda, EstadoSolicitud, MotivoRechazo
│   └── port
│       ├── in       GestionSolicitudesUseCase
│       └── out      SolicitudRepository, ProductoCatalogoPort
├── application      GestionSolicitudesServicio, IdempotenciaStore
└── infrastructure
    ├── web          SolicitudController, dto/, SolicitudWebMapper, CorrelationIdFilter, ManejadorErrores
    ├── persistence  SolicitudJpaAdapter, SolicitudJpaRepository, SolicitudEntity, SolicitudMapper,
    │                EventoProcesado, EventoProcesadoRepository
    ├── client       ProductoClienteRest, CorrelationIdInterceptor
    ├── messaging    ProductoDesactivadoListener, EventoProductoDesactivado
    └── config       ResilienciaConfig, SeguridadConfig, OpenApiConfig

api-gateway: com.banca.tecnica.gateway
├── config           RutasGateway (application.yml)
├── security         JwtGlobalFilter, SeguridadConfig, RolUsuario
└── web              CorrelationIdGlobalFilter, ErrorRespuesta
```

Nota de ubicación: `ResilienciaConfig` y `CorrelationIdInterceptor` viven en ms-solicitudes, que es el único servicio que hace llamadas REST salientes; en el diagrama de clases 5 aparecen como transversales porque los dos servicios comparten el filtro de entrada, no la configuración de resiliencia. `CacheConfig` solo existe en ms-productos (PA-02).

---

## 3. Convenciones transversales

### 3.1 Lenguaje, build y tipos

- Java 17 y Spring Boot 3.x en los dos microservicios y en el gateway (RT-01).
- Maven en los tres módulos Java (RT-05; elegir Maven antes que Gradle es decisión).
- Dependencias por servicio: `spring-boot-starter-web`, `spring-boot-starter-data-jpa`, `spring-boot-starter-validation`, `spring-boot-starter-security`, `spring-boot-starter-oauth2-resource-server`, `spring-boot-starter-actuator`, `spring-boot-starter-cache`, `com.github.ben-manes.caffeine:caffeine`, `spring-kafka`, `org.postgresql:postgresql`, `org.flywaydb:flyway-core` y `flyway-database-postgresql`, `springdoc-openapi-starter-webmvc-ui`; en ms-solicitudes además `io.github.resilience4j:resilience4j-spring-boot3`. El gateway usa `spring-cloud-starter-gateway`, `spring-boot-starter-oauth2-resource-server`, `spring-boot-starter-actuator` y `springdoc-openapi-starter-webflux-ui` (la especificación agregada de PA-08). Versiones (decisión, fijadas en F0-T3): BOM de Spring Boot 3.5.16 en los tres módulos, Spring Cloud 2025.0.3 (Northfields) para el gateway —la release train que corresponde a Spring Boot 3.5; la primera versión de esta especificación decía 2023.x, que solo admite Spring Boot 3.2/3.3—, `springdoc-openapi-starter-webmvc-ui` 2.8.13 en los servicios y `resilience4j-spring-boot3` 2.4.0 en ms-solicitudes. Pruebas: `spring-boot-starter-test`, `spring-security-test`, `spring-kafka-test`, `org.testcontainers:postgresql`, `org.testcontainers:kafka`, `com.github.tomakehurst:wiremock-jre8-standalone` o `MockRestServiceServer` (decisión: `MockRestServiceServer` para el adaptador y WireMock solo si hace falta).
- Comandos y DTO: `record` inmutables. Nombres con el sufijo `Cmd` para lo que entra al caso de uso (`crear(cmd)`, `registrar(cmd)`) y `Request`/`Response` para lo que entra y sale por HTTP (decisión).
- Dinero y tasa: `BigDecimal` siempre, escala 2, `RoundingMode.HALF_UP`; nunca `double`. Fechas: `Instant` en el dominio y `timestamptz` en la base (UTC).
- Enums persistidos como texto: `@Enumerated(EnumType.STRING)` en JPA y `varchar` con CHECK en la base.
- Sin Lombok en el código entregado (decisión): lo que se lee en la entrevista es el código tal cual.

### 3.2 Formato único de error (RT-07)

Todas las respuestas de error, en los dos servicios, son el mismo JSON:

```json
{
  "codigo": "SOLICITUD_PENDIENTE_DUPLICADA",
  "mensaje": "El cliente ya tiene una solicitud pendiente para este producto.",
  "correlationId": "b7e2c9a1-4f0e-4d1e-9a55-1f0c2d3e4f5a"
}
```

- `codigo`: identificador estable para el cliente y las pruebas; en mayúsculas con guion bajo.
- `mensaje`: texto en español, claro, para mostrar al usuario final.
- `correlationId`: el mismo valor del `X-Correlation-Id` de la petición; también va en la cabecera de la respuesta.
- En los diagramas de secuencia el 409 se abrevia como `{codigo, mensaje}` y el 503 como `{mensaje, correlationId}`; el objeto real lleva siempre los tres campos (decisión).
- Implementación: `ErrorRespuesta` (record) y `ManejadorErrores` con `@RestControllerAdvice` en cada servicio; las excepciones de dominio y de aplicación extienden de una base común `ErrorDeNegocio` con `codigo`, `mensaje` y `HttpStatus` (decisión de nombres). Las subclases son una por código, con el nombre del caso: `DatosInvalidosException` (400), `ProductoNoEncontradoException` y `SolicitudNoEncontradaException` (404), `CodigoDuplicadoException`, `ProductoInactivoException`, `VersionDesactualizadaException`, `SolicitudPendienteDuplicadaException` y `SolicitudNoPendienteException` (409) y `CatalogoNoDisponibleException` (503). El 401 y el 403 no son excepciones de negocio: los produce la cadena de seguridad.

| HTTP | `codigo` | Cuándo | Mensaje de ejemplo |
|---|---|---|---|
| 400 | `DATOS_INVALIDOS` | Cuerpo inválido o valor que el objeto de valor rechaza (tasa fuera de rango, monto negativo, moneda desconocida, documento o código mal formados) | `La tasa anual debe estar entre 0 y 100.` |
| 401 | `NO_AUTENTICADO` | Falta el token, la firma no valida, está vencido o el emisor no es el esperado | `El token es obligatorio o no es válido.` |
| 403 | `SIN_PERMISO` | El rol del token no alcanza para el endpoint | `El rol CLIENTE no puede gestionar productos.` |
| 404 | `PRODUCTO_NO_ENCONTRADO` | No existe producto con ese código | `No existe el producto con código AHO-99.` |
| 404 | `SOLICITUD_NO_ENCONTRADA` | No existe solicitud con ese id | `No existe la solicitud 3f2b…` |
| 409 | `CODIGO_DUPLICADO` | Alta con un código ya registrado (RN-01) | `Ya existe un producto con el código AHO-01.` |
| 409 | `PRODUCTO_INACTIVO` | Actualizar un producto inactivo (RN-04) | `El producto está inactivo: reactívelo antes de editarlo.` |
| 409 | `VERSION_DESACTUALIZADA` | El `version` enviado no es el actual (bloqueo optimista) | `El producto cambió desde que lo leyó: vuelva a consultarlo.` |
| 409 | `SOLICITUD_PENDIENTE_DUPLICADA` | Ya hay una PENDIENTE del mismo documento y producto (RN-05) | `El cliente ya tiene una solicitud pendiente para este producto.` |
| 409 | `SOLICITUD_NO_PENDIENTE` | Aprobar una solicitud que ya está APROBADA o RECHAZADA | `Solo se puede aprobar una solicitud pendiente.` |
| 503 | `CATALOGO_NO_DISPONIBLE` | El catálogo no respondió: timeout agotado, reintentos gastados o circuito abierto (COM-03) | `El catálogo de productos no está disponible. Intente de nuevo en unos minutos.` |

El 409 de una violación de unicidad en la base (índice `uq_producto_codigo` o `ux_solicitud_pendiente`) se traduce al mismo `codigo` que su comprobación previa: el handler captura `DataIntegrityViolationException` y responde el 409 en lugar de un 500 (decisión de implementación; los diagramas de secuencia 2 y 4 ya exigen que la base sea la última línea de defensa).

### 3.3 Seguridad: JWT en dos capas (PA-06)

- **Emisor**: en la entrega no hay proveedor de identidad. Para que `docker compose up` baste, los tokens son JWT HS256 firmados con `JWT_SECRET` e issuer `JWT_ISSUER`; el README lista tres usuarios de prueba con el comando que emite su token (600 s de vigencia; decisión, alineada con RD-04).
- **Claims**: `sub` (identificador del usuario, por ejemplo el documento del cliente), `roles` (arreglo: `ADMINISTRADOR`, `ASESOR`, `CLIENTE`), `iss`, `iat`, `exp`. El enum `RolUsuario` del diagrama de clases 5 tiene `autoridad(): String`, que devuelve `ROLE_` + el nombre; `jwtAuthenticationConverter()` mapea la claim `roles` a autoridades `ROLE_*`.
- **Gateway**: `JwtGlobalFilter` valida firma, vigencia y emisor con el `JwtDecoder` HS256 y deja pasar o responde 401; la regla de rol por ruta se aplica con el mismo filtro (por prefijo: `ADMINISTRADOR` para POST/PUT/DELETE de `/api/productos/**`; `CLIENTE` para POST `/api/solicitudes`; `ASESOR` para aprobar; lectura para los roles que la tabla de la sección 5 indica). Un rol insuficiente es 403, no 401.
- **Servicio**: `SeguridadConfig` (`securityFilterChain(http)`) deja públicas solo las rutas de `rutasPublicas` (Swagger, `/actuator/health`, `/actuator/info`), exige autenticación en el resto y habilita `@EnableMethodSecurity`. `JwtAuthenticationFilter` valida el mismo token en cada servicio. El controlador declara el rol: `@PreAuthorize("hasRole('ADMINISTRADOR')")` en las escrituras de productos y `@PreAuthorize("hasRole('ASESOR')")` en la aprobación (publicado en el diagrama 5 y en la secuencia 3).
- **Token relay (decisión)**: `ProductoClienteRest` reenvía la cabecera `Authorization` de la petición que está atendiendo. Por eso `GET /api/productos/{codigo}` admite también al ASESOR: al aprobar, revalida con el token del asesor. Es el único añadido a la matriz de actores de UC-02.

### 3.4 Correlación (PA-07)

- Cabecera `X-Correlation-Id` (constante publicada en `CorrelationIdFilter`).
- `CorrelationIdFilter` (servlet, en los dos servicios): lee la cabecera; si no viene, genera un UUID; lo guarda en el MDC con la clave `correlationId`; lo devuelve en la cabecera de la respuesta; lo limpia en el `finally`. La constante `HEADER = "X-Correlation-Id"` es la del diagrama.
- `CorrelationIdInterceptor` (ms-solicitudes, `ClientHttpRequestInterceptor` del `RestClient`): añade `X-Correlation-Id` con el valor del MDC a cada llamada saliente al catálogo y reenvía el `Authorization` de la petición de entrada (token relay, sección 3.3). Si la llamada no viene de una petición HTTP (consumidor del evento) solo viaja la correlación.
- En el gateway (reactivo, sin servlets), `CorrelationIdGlobalFilter` (`GlobalFilter`, orden `-200`, antes de `JwtGlobalFilter`) hace lo mismo que `CorrelationIdFilter`: lee la cabecera, genera un UUID si falta o viene en blanco, lo deja en el MDC (`correlationId`), lo reenvía al servicio reescribiendo la cabecera de la petición y lo devuelve en la cabecera de la respuesta. Así un 401 o un 403 del gateway también llevan identificador. La cabecera de respuesta se fija en `beforeCommit`, un instante antes de confirmarla: el servicio de destino ya devuelve la suya con el mismo valor y un `set` al entrar dejaba dos cabeceras `X-Correlation-Id` iguales en la respuesta (visto en F12-T4 al probar el proxy del frontend); con `beforeCommit` sale una sola, también en los 401 y 403 que escribe el propio filtro (prueba `elServicioQueDevuelveSuPropiaCabeceraNoDuplicaLaDelGateway` en `CorrelacionGatewayTest`).
- El frontend (`AuthInterceptor`) manda `Authorization: Bearer` y `X-Correlation-Id` en cada llamada; el gateway lo propaga. Si algún cliente externo no lo manda, el primer servicio lo genera y desde ahí viaja.
- Logs: el patrón incluye el MDC, por ejemplo `logging.pattern.console: "%d{HH:mm:ss.SSS} %-5level [%X{correlationId:-}] %logger{36} - %msg%n"` (decisión).
- En el evento, el `correlationId` viaja como campo del JSON; `ProductoDesactivadoListener` lo escribe en el MDC al empezar a procesarlo.

### 3.5 Paginación (decisión)

`GET /api/productos` y `GET /api/solicitudes` reciben `page` (desde 0) y `size` (por defecto 20, máximo 100) y responden un sobre estable:

```json
{
  "contenido": [],
  "pagina": 0,
  "tamano": 20,
  "totalElementos": 57,
  "totalPaginas": 3
}
```

El caso de uso devuelve `Page<Producto>` (publicado en `GestionProductosUseCase.listar(filtro, pagina)`); el controlador lo copia a `PaginaRespuesta<T>`.

---

## 4. Modelo de dominio y puertos

Los atributos y métodos de cada clase son los del [diagrama de clases](diagrama-de-clases.html). Aquí se fija qué hace cada método, qué excepción lanza y con qué se construye.

### 4.1 ms-productos

**Agregado `Producto`** (`productos.domain.model`)

| Método | Comportamiento |
|---|---|
| `registrar(datos): Producto` | Fábrica estática. Construye los objetos de valor (`CodigoProducto`, `TasaInteres`, `Monto`), comprueba `tipo.admite(moneda)` y `estado` no nulo. Asigna `id = UUID.randomUUID()`, `creadoEn = actualizadoEn = Instant.now()`. Nace `ACTIVO` o `INACTIVO` según `datos.estado` (PRD-01). |
| `actualizar(datos): void` | Primero `validarActualizable()`: si el estado no es `ACTIVO` lanza `ProductoInactivoException` (409, RN-04). Después valida los valores nuevos y reemplaza `nombre`, `descripcion`, `tasaAnual`, `montoMinimo`, `moneda`; renueva `actualizadoEn`. No toca `codigo`, `tipo` ni `estado` (RN-01). |
| `desactivar(): void` | Si `estaActivo()`, pasa a `INACTIVO` y renueva `actualizadoEn`. Si ya está `INACTIVO` no hace nada (decisión: DELETE idempotente). |
| `reactivar(): void` | `INACTIVO` → `ACTIVO`, renueva `actualizadoEn` (UC-06). En dominio existe; la ruta HTTP no está en el `ProductoController` publicado y queda como deuda (ver sección 16). |
| `estaActivo(): boolean` | `estado == ACTIVO`. |
| `validarActualizable()` (privado) | RN-04. |
| `validarMonedaPermitida()` (privado) | RN-03 sobre el tipo actual: `tipo.admite(moneda)`, si no lanza `DatosInvalidosException` (400). |

| Objeto de valor / enum | Regla de construcción |
|---|---|
| `CodigoProducto(valor: String)` | No nulo; 2 a 20 caracteres; patrón `[A-Z0-9][A-Z0-9-]*`. Se guarda tal cual, sin normalizar. `equals`/`hashCode` por valor. Inmutable: no hay método para cambiarlo (RN-01). |
| `TasaInteres(porcentaje: BigDecimal)` | 0 ≤ valor ≤ 100, escala 2 (RN-02); `valor()` lo devuelve. |
| `Monto(importe: BigDecimal)` | ≥ 0, escala 2 (RN-02); `esMayorQue`, `sumar`. |
| `TipoProducto` | `CUENTA_AHORROS`, `CUENTA_CORRIENTE`, `CDT`, `TARJETA_CREDITO`, `CREDITO_CONSUMO`. `admite(Moneda)`: `true` para `COP`; para `USD` solo `CUENTA_AHORROS` y `CDT` (RN-03). |
| `Moneda` | `COP`, `USD`. |
| `EstadoProducto` | `ACTIVO`, `INACTIVO`. |

Todas las violaciones de un objeto de valor o de `admite()` se traducen a `DatosInvalidosException` → 400 `DATOS_INVALIDOS` (decisión de excepción; UC-18 pide «400 con el detalle»).

**Comandos y filtro (decisión de nombres)**

```java
public record RegistrarProductoCmd(String codigo, String nombre, TipoProducto tipo, String descripcion,
        BigDecimal tasaAnual, BigDecimal montoMinimo, Moneda moneda, EstadoProducto estado) {}

public record ActualizarProductoCmd(String nombre, String descripcion, BigDecimal tasaAnual,
        BigDecimal montoMinimo, Moneda moneda, long version) {}

public record FiltroProducto(TipoProducto tipo, EstadoProducto estado, BigDecimal tasaMin, BigDecimal tasaMax) {}
```

**Puertos**

| Puerto | Métodos | Notas |
|---|---|---|
| `GestionProductosUseCase` (entrada) | `registrar(cmd): Producto`, `consultarPorCodigo(codigo): Producto`, `listar(filtro, pagina): Page<Producto>`, `actualizar(codigo, cmd): Producto`, `desactivar(codigo): void` | Publicados en el diagrama 3 de clases. |
| `ProductoRepository` (salida) | `guardar(Producto): Producto`, `buscar(codigo): Optional<Producto>`, `existePorCodigo(Codigo): boolean`, `listar(criterios, page): Page<Producto>` | `guardar` hace `save` y `flush` cuando el caso de uso necesita la versión nueva. |
| `ProductoEventoPublisher` (salida) | `publicar(evento): void` | Implementado por `KafkaEventoPublisher`; en pruebas, un doble. |
| `Evento` (record de salida) | `UUID id, String codigoProducto, Instant ocurridoEn, String correlationId` | Es el JSON de la sección 9; no lleva el agregado. |

**Servicio `GestionProductosServicio`**

- `@Transactional` en `registrar`, `actualizar`, `desactivar` y `reactivar`; `@Transactional(readOnly = true)` en `consultarPorCodigo` y `listar`.
- `@Cacheable("productos")` en `consultarPorCodigo` y `listar`; `@CacheEvict(value = "productos", allEntries = true)` en las cuatro escrituras (PA-02, publicado en el diagrama 3 de clases).
- `registrar`: si `repositorio.existePorCodigo(codigo)` → 409 `CODIGO_DUPLICADO`; si no, `Producto.registrar(cmd)`, `guardar`. No publica evento.
- `actualizar`: `buscar(codigo)` o 404; si `producto.version() != cmd.version()` → 409 `VERSION_DESACTUALIZADA` (decisión: comparación explícita para que el conflicto se detecte antes de tocar la fila; el `@Version` de JPA queda como respaldo ante dos transacciones simultáneas); después `producto.actualizar(cmd)` y `guardar`.
- `desactivar`: `buscar(codigo)` o 404; si `producto.estaActivo()`, `producto.desactivar()`, `guardar` y, ya confirmada la transacción, `eventos.publicar(new Evento(producto.id(), producto.codigo(), Instant.now(), correlationId))`. Si no estaba activo, termina sin evento.
- `reactivar`: `buscar`, `reactivar()`, `guardar` (sin ruta HTTP publicada).

### 4.2 ms-solicitudes

**Agregado `Solicitud`** (`solicitudes.domain.model`)

| Método | Comportamiento |
|---|---|
| `crear(datos, producto): Solicitud` | Fábrica estática. Valida el documento (`validarDocumento()` → `DocumentoCliente`); asigna `id`, `creadoEn = actualizadoEn = Instant.now()`; `estado = PENDIENTE`; `motivoRechazo = null`; guarda la instantánea `producto` (puede ser `null` si el catálogo respondió 404). |
| `aprobar(asesor): void` | `exigirEstadoPendiente()`; estado `APROBADA`; renueva `actualizadoEn`. El `asesor` (claim `sub` del token) se usa para la línea de log; no se persiste. |
| `rechazar(motivo): void` | `exigirEstadoPendiente()`; estado `RECHAZADA`; `motivoRechazo = motivo` (no nulo); renueva `actualizadoEn`. |
| `estaPendiente(): boolean` | `estado == PENDIENTE`. |
| `esDelProducto(codigo): boolean` | `codigoProducto.equals(codigo)`. |
| `exigirEstadoPendiente()` (público) | Si no está `PENDIENTE` lanza `SolicitudNoPendienteException` → 409 `SOLICITUD_NO_PENDIENTE`. Lo llama el servicio como primera comprobación de `aprobar()` (secuencia 3, paso 5; §7.2) y también lo usan `aprobar()` y `rechazar()`. |
| `validarDocumento()` (privado) | Construye `DocumentoCliente`; si falla, 400. |
| `actualizarInstantanea(ProductoConsultado p)` | (decisión, sección 16) Reemplaza la instantánea con lo que respondió el catálogo al revalidar; admite `null` cuando el producto ya no existe. La llama el servicio antes de `aprobar()` o `rechazar()`. |

| Objeto de valor / enum | Regla de construcción |
|---|---|
| `DocumentoCliente(numero: String)` | No nulo; 6 a 20 caracteres `[A-Za-z0-9]`; se guarda tal cual (el modelo de datos declara que no se normaliza). Si no cumple: 400 `DATOS_INVALIDOS`. |
| `Monto(importe: BigDecimal)` | Igual que en ms-productos: ≥ 0; cada servicio tiene su copia (decisión ya publicada: sin librería compartida). |
| `ProductoConsultado(codigo, nombre, moneda, montoMinimo, tasaAnual, activo)` | Instantánea inmutable. `cubreMonto(importe)`: `importe ≥ montoMinimo`. `monedaCoincide(moneda)`: `moneda.name().equals(moneda)` (comparación con el texto del catálogo). |
| `EstadoSolicitud` | `PENDIENTE`, `APROBADA`, `RECHAZADA`; `esFinal()`: `APROBADA` o `RECHAZADA`. |
| `MotivoRechazo` | `PRODUCTO_NO_EXISTE`, `PRODUCTO_INACTIVO`, `MONEDA_NO_COINCIDE`, `MONTO_INSUFICIENTE`, `PRODUCTO_DESACTIVADO`. |
| `Moneda`, `CodigoProducto`, `TasaInteres` | Copias locales con las mismas reglas que en ms-productos. |

**Servicio de dominio `ValidadorSolicitud`**

```java
Optional<MotivoRechazo> validar(ProductoConsultado producto, Monto monto, Moneda moneda)
```

Devuelve el primer motivo en orden estable (publicado en el diagrama 2 de clases y en la secuencia 2); vacío significa que la solicitud nace `PENDIENTE`:

| Orden | Motivo | Condición |
|---|---|---|
| 1 | `PRODUCTO_NO_EXISTE` | `producto == null` (el catálogo respondió 404) |
| 2 | `PRODUCTO_INACTIVO` | `!producto.activo()` |
| 3 | `MONEDA_NO_COINCIDE` | `!producto.monedaCoincide(moneda)` |
| 4 | `MONTO_INSUFICIENTE` | `!producto.cubreMonto(monto.importe())` |

El diagrama 2 de clases abrevia el tipo de retorno como `Motivo`; el detalle del diagrama (nota «orden de validación») y la secuencia 2 fijan `Optional<Motivo>`. Se implementa como `@Component` sin estado.

**Comando (decisión de nombre)**

```java
public record CrearSolicitudCmd(String documento, String codigoProducto, BigDecimal montoInicial, Moneda moneda) {}
```

**Puertos**

| Puerto | Métodos | Notas |
|---|---|---|
| `GestionSolicitudesUseCase` (entrada) | `crear(cmd): Solicitud`, `aprobar(id, asesor): Solicitud`, `consultar(id): Solicitud`, `listarPorCliente(doc, page): Page<Solicitud>`, `rechazarPendientes(codigo, eventoId): int` | Publicados en el diagrama 4 de clases. |
| `SolicitudRepository` (salida) | `guardar(Solicitud): Solicitud`, `buscarPorId(id): Optional<Solicitud>`, `existePendiente(doc, codigo): boolean`, `listarPorCliente(doc, page): Page<Solicitud>`, `rechazarPendientes(codigo): int` | `rechazarPendientes` es el `UPDATE` masivo de la sección 8; devuelve filas afectadas. |
| `ProductoCatalogoPort` (salida) | `obtenerProducto(codigo): ProductoConsultado` | Devuelve `null` si el catálogo responde 404; lanza `CatalogoNoDisponibleException` si no hay respuesta válida (timeout, 5xx, circuito abierto). El diagrama 4 de clases rotula el retorno como `Producto`: en ms-solicitudes ese es el objeto de valor `ProductoConsultado` (sección 16). |

**Servicio `GestionSolicitudesServicio`**

- Dependencias publicadas: `repositorio: SolicitudRepository`, `catalogo: ProductoCatalogoPort`, `validador: ValidadorSolicitud`.
- `@Transactional` en `crear`, `aprobar` y `rechazarPendientes`; `@Transactional(readOnly = true)` en `consultar` y `listarPorCliente`.
- Los algoritmos exactos están en la sección 7.

---

## 5. Contratos de la API REST

Todas las rutas se consumen por el gateway (`http://localhost:8080`). La tabla de roles es la que aplica el gateway y repite cada servicio con `@PreAuthorize`. Los cuerpos son JSON (`Content-Type: application/json`); las fechas van en ISO-8601 UTC (`2026-12-16T15:04:05Z`); los importes y tasas, como número con dos decimales.

### 5.1 `POST /api/productos` — rol `ADMINISTRADOR`

```json
{
  "codigo": "AHO-01",
  "nombre": "Cuenta de ahorros digital",
  "tipo": "CUENTA_AHORROS",
  "descripcion": "Cuenta sin cuota de manejo, apertura en linea.",
  "tasaAnual": 4.25,
  "montoMinimo": 50000.00,
  "moneda": "COP",
  "estado": "ACTIVO"
}
```

`201 Created`, `Location: /api/productos/AHO-01`, cuerpo `ProductoResponse`:

```json
{
  "id": "9f1c2a7e-3b4d-4c5e-8f6a-7b8c9d0e1f2a",
  "codigo": "AHO-01",
  "nombre": "Cuenta de ahorros digital",
  "tipo": "CUENTA_AHORROS",
  "descripcion": "Cuenta sin cuota de manejo, apertura en linea.",
  "tasaAnual": 4.25,
  "montoMinimo": 50000.00,
  "moneda": "COP",
  "estado": "ACTIVO",
  "creadoEn": "2026-12-16T15:04:05Z",
  "actualizadoEn": "2026-12-16T15:04:05Z",
  "version": 0
}
```

Errores: 400 `DATOS_INVALIDOS`, 401, 403, 409 `CODIGO_DUPLICADO`.

### 5.2 `GET /api/productos/{codigo}` — roles `ADMINISTRADOR`, `ASESOR`, `CLIENTE`

`200 OK` con `ProductoResponse`; 404 `PRODUCTO_NO_ENCONTRADO`. Es la consulta que usa `ProductoClienteRest` (UC-02, COM-01).

### 5.3 `GET /api/productos` — roles `ADMINISTRADOR`, `CLIENTE`

Parámetros: `tipo` (enum), `estado` (enum), `tasaMin`, `tasaMax` (decimales), `page` (≥ 0, por defecto 0), `size` (1 a 100, por defecto 20). Todos opcionales. Respuesta `200` con `PaginaRespuesta<ProductoResponse>` ordenada por `codigo` ascendente (decisión).

- Para un usuario sin rol `ADMINISTRADOR` el criterio `estado` se fuerza a `ACTIVO`: la app de clientes solo ve productos activos (PRD-05). Es decisión de implementación; UC-03 lo enuncia como regla.
- `tasaMin > tasaMax`, `page < 0` o `size` fuera de rango → 400 `DATOS_INVALIDOS`.

### 5.4 `PUT /api/productos/{codigo}` — rol `ADMINISTRADOR`

```json
{
  "nombre": "Cuenta de ahorros digital plus",
  "descripcion": "Cuenta sin cuota de manejo, apertura en linea.",
  "tasaAnual": 4.50,
  "montoMinimo": 50000.00,
  "moneda": "COP",
  "version": 0
}
```

`200 OK` con `ProductoResponse` y `version` incrementada.

- `codigo`, `tipo` y `estado` no se envían ni se cambian por esta ruta (UC-04: «Cambia nombre, descripción, tasa, monto y moneda. El código no se toca»); el estado solo cambia con `DELETE` (desactivar) o `reactivar()`.
- `version` es la que devolvió la última lectura; si no coincide → 409 `VERSION_DESACTUALIZADA`.
- Producto inactivo → 409 `PRODUCTO_INACTIVO` (RN-04, UC-21). Inexistente → 404.

### 5.5 `DELETE /api/productos/{codigo}` — rol `ADMINISTRADOR`

`204 No Content` sin cuerpo. Pasa el producto a `INACTIVO` sin borrar la fila (PRD-05) y publica `ProductoDesactivado` (COM-02). Si ya estaba inactivo responde igual `204` y no publica nada (decisión: la operación es idempotente). Inexistente → 404.

### 5.6 `POST /api/solicitudes` — rol `CLIENTE`

```json
{
  "documento": "1032456789",
  "codigoProducto": "AHO-01",
  "montoInicial": 200000.00,
  "moneda": "COP"
}
```

`201 Created` en los dos desenlaces de SOL-01 (secuencia 2):

```json
{
  "id": "5d6e7f80-1a2b-4c3d-9e4f-5a6b7c8d9e0f",
  "documento": "1032456789",
  "codigoProducto": "AHO-01",
  "montoInicial": 200000.00,
  "moneda": "COP",
  "estado": "PENDIENTE",
  "motivoRechazo": null,
  "producto": {
    "codigo": "AHO-01",
    "nombre": "Cuenta de ahorros digital",
    "moneda": "COP",
    "montoMinimo": 50000.00,
    "tasaAnual": 4.25,
    "activo": true
  },
  "creadoEn": "2026-12-16T15:05:10Z",
  "actualizadoEn": "2026-12-16T15:05:10Z"
}
```

Rechazada por el catálogo o por la validación:

```json
{
  "id": "5d6e7f80-1a2b-4c3d-9e4f-5a6b7c8d9e0f",
  "documento": "1032456789",
  "codigoProducto": "AHO-01",
  "montoInicial": 200000.00,
  "moneda": "USD",
  "estado": "RECHAZADA",
  "motivoRechazo": "MONEDA_NO_COINCIDE",
  "producto": { "codigo": "AHO-01", "nombre": "Cuenta de ahorros digital", "moneda": "COP", "montoMinimo": 50000.00, "tasaAnual": 4.25, "activo": true },
  "creadoEn": "2026-12-16T15:05:10Z",
  "actualizadoEn": "2026-12-16T15:05:10Z"
}
```

Si el motivo es `PRODUCTO_NO_EXISTE`, `"producto"` es `null` (no hubo nada que copiar; lo exigen `ck_solicitud_sin_producto` y `ck_solicitud_instantanea`).

Errores: 400 `DATOS_INVALIDOS` (documento, monto o moneda mal formados), 409 `SOLICITUD_PENDIENTE_DUPLICADA` (RN-05), 503 `CATALOGO_NO_DISPONIBLE` (COM-03), 401, 403.

### 5.7 `POST /api/solicitudes/{id}/aprobacion` — rol `ASESOR`

Sin cuerpo. `200 OK`:

```json
{ "id": "5d6e7f80-1a2b-4c3d-9e4f-5a6b7c8d9e0f", "estado": "APROBADA", "motivoRechazo": null }
```

El cuerpo real es el `SolicitudResponse` completo con el estado nuevo (los diagramas lo abrevian a `{id, estado}`).

- La solicitud ya estaba `APROBADA` o `RECHAZADA` → 409 `SOLICITUD_NO_PENDIENTE` (UC-27, `exigirEstadoPendiente`).
- El catálogo no responde → 503 `CATALOGO_NO_DISPONIBLE`; no se toca nada.
- Si al revalidar `validar()` devuelve un motivo, la aprobación no se ejecuta y la solicitud pasa a `RECHAZADA` con ese motivo (nota del diagrama 3 de secuencia); se responde `200 OK` con el `SolicitudResponse` en estado `RECHAZADA` (decisión: el estado sí cambió, y el 409 queda reservado para «no se tocó nada»).
- Inexistente → 404 `SOLICITUD_NO_ENCONTRADA`.

### 5.8 `GET /api/solicitudes/{id}` — roles `ASESOR`, `CLIENTE`

`200 OK` con `SolicitudResponse`; 404 `SOLICITUD_NO_ENCONTRADA`. Si quien consulta es `CLIENTE` y la solicitud no es de su documento (`sub` del token) → 403 `SIN_PERMISO` (decisión; UC-10: «Un cliente solo ve las suyas»). Ese 403 lleva el `ErrorRespuesta` de §3.2 con el mensaje «Un cliente solo puede consultar sus propias solicitudes.»; el 403 de un `@PreAuthorize` que no pasa lleva el mensaje genérico «El rol del token no alcanza para esta operación.».

### 5.9 `GET /api/solicitudes?documento=…` — roles `ASESOR`, `CLIENTE`

Parámetros: `documento` (obligatorio), `page`, `size`. `200 OK` con `PaginaRespuesta<SolicitudResponse>` ordenada por `creadoEn` descendente (decisión). El `ASESOR` consulta cualquier documento; el `CLIENTE` solo el suyo: si manda otro, 403 `SIN_PERMISO`. Documento mal formado o ausente → 400 `DATOS_INVALIDOS`.

---

## 6. Reglas de negocio

Texto de las reglas tal como están en el PDF (sección «Reglas de negocio» de [index.html](index.html)) y dónde se hace cumplir cada una.

| Regla | Texto del PDF | Dónde se valida | Si no se cumple |
|---|---|---|---|
| RN-01 | «El código del producto es único y no se puede modificar.» | `CodigoProducto` (formato); en el alta, `existePorCodigo`; en la base, `uq_producto_codigo`; `ActualizarProductoCmd` no tiene campo `codigo` | 400 `DATOS_INVALIDOS` (formato) o 409 `CODIGO_DUPLICADO` (duplicado) |
| RN-02 | «La tasa debe estar entre 0 % y 100 %, y el monto mínimo no puede ser negativo.» | `TasaInteres` y `Monto` en el alta y en la actualización; en la base, `ck_producto_tasa` y `ck_producto_monto` | 400 `DATOS_INVALIDOS` |
| RN-03 | «Los productos en USD solo pueden ser cuentas de ahorros o CDT.» | `TipoProducto.admite(moneda)` / `validarMonedaPermitida()`; en la base, `ck_producto_usd` | 400 `DATOS_INVALIDOS` |
| RN-04 | «Un producto inactivo no se puede actualizar hasta que se reactive.» | `Producto.validarActualizable()` dentro de `actualizar()` | 409 `PRODUCTO_INACTIVO` |
| RN-05 | «Un cliente no puede tener dos solicitudes pendientes del mismo producto.» | `existePendiente(doc, codigo)` en el servicio, antes de llamar al catálogo; en la base, el índice único parcial `ux_solicitud_pendiente` | 409 `SOLICITUD_PENDIENTE_DUPLICADA` |
| RN-06 | «La consulta de un producto por código se usa mucho y debe responder rápido.» | Caché Caffeine `productos` (TTL 10 min) delante de la consulta, más `uq_producto_codigo` en la base | — |

### 6.1 Validación de entrada de un producto

| Campo | Regla | Error |
|---|---|---|
| `codigo` | obligatorio; 2 a 20; `[A-Z0-9][A-Z0-9-]*` | 400 `DATOS_INVALIDOS` |
| `nombre` | obligatorio; 1 a 120 | 400 |
| `tipo` | obligatorio; valor de `TipoProducto` | 400 |
| `descripcion` | obligatoria; hasta 500 (PRD-01 la incluye en los datos del alta) | 400 |
| `tasaAnual` | obligatoria; 0 a 100; dos decimales | 400 |
| `montoMinimo` | obligatorio; ≥ 0; dos decimales | 400 |
| `moneda` | obligatoria; `COP` o `USD`; con `USD`, `tipo` debe admitirla | 400 |
| `estado` | obligatorio; `ACTIVO` o `INACTIVO` | 400 |

### 6.2 Validación de entrada de una solicitud

| Campo | Regla | Error |
|---|---|---|
| `documento` | obligatorio; 6 a 20; `[A-Za-z0-9]` | 400 `DATOS_INVALIDOS` |
| `codigoProducto` | obligatorio; 2 a 20; `[A-Z0-9][A-Z0-9-]*` | 400 |
| `montoInicial` | obligatorio; ≥ 0; dos decimales | 400 |
| `moneda` | obligatoria; `COP` o `USD`. No se valida contra el producto aquí: si no coincide, la solicitud nace `RECHAZADA` con `MONEDA_NO_COINCIDE` (SOL-01) | 400 solo si el texto no es una moneda |

Los rechazos por reglas del catálogo (producto inexistente, inactivo, moneda distinta, monto por debajo del mínimo) **no son errores HTTP**: son una solicitud `RECHAZADA` con su motivo y respuesta `201` (SOL-01, secuencia 2, caso B).

---

## 7. Flujos clave

El orden de las llamadas es el de los [diagramas de secuencia](diagrama-de-secuencia.html). Aquí va en forma de algoritmo ejecutable.

### 7.1 Crear una solicitud (DIA-03; diagramas 1 y 2 de secuencia)

```text
SolicitudController.crear(@Valid SolicitudRequest req)          @PreAuthorize hasRole('CLIENTE')
  cmd = new CrearSolicitudCmd(req.documento(), req.codigoProducto(), req.montoInicial(), req.moneda())
  s   = casoUso.crear(cmd)                                       devuelve 201 + Location + SolicitudResponse

GestionSolicitudesServicio.crear(cmd)                            @Transactional
  1  doc   = new DocumentoCliente(cmd.documento())              400 si no cumple
     monto = new Monto(cmd.montoInicial())                      400 si es negativo
     codigo = new CodigoProducto(cmd.codigoProducto())          400 si no cumple
  2  si repositorio.existePendiente(doc, codigo) -> 409 SOLICITUD_PENDIENTE_DUPLICADA   (RN-05, sin llamar al catálogo)
  3  producto = catalogo.obtenerProducto(codigo)                null si el catálogo responde 404
                                                                  CatalogoNoDisponibleException -> 503 (no se guarda nada)
  4  motivo = validador.validar(producto, monto, cmd.moneda())  Optional.empty() si pasa
  5  s = Solicitud.crear(cmd, producto)                         nace PENDIENTE con la instantánea (o null)
  6  si motivo está presente: s.rechazar(motivo.get())          RECHAZADA con motivo
  7  s = repositorio.guardar(s)                                 INSERT; si choca ux_solicitud_pendiente -> 409
  8  devuelve s                                                 PENDIENTE o RECHAZADA, en ambos casos 201
```

Puntos que no se pueden cambiar sin romper un diagrama: la comprobación de RN-05 va **antes** de llamar al catálogo (diagrama 1 de secuencia, paso 4); un fallo del catálogo **no** crea ni rechaza nada (diagrama 2, caso C); un rechazo por reglas **sí** guarda la solicitud y responde 201 (diagrama 2, caso B).

### 7.2 Aprobar una solicitud (diagrama 3 de secuencia)

```text
SolicitudController.aprobar(id, Authentication auth)             @PreAuthorize hasRole('ASESOR')
  asesor = auth.getName()                                        claim sub del token
  s = casoUso.aprobar(id, asesor)                                devuelve 200 + SolicitudResponse

GestionSolicitudesServicio.aprobar(id, asesor)                   @Transactional
  1  s = repositorio.buscarPorId(id) o 404 SOLICITUD_NO_ENCONTRADA
  2  s.exigirEstadoPendiente()                                  409 SOLICITUD_NO_PENDIENTE si ya está cerrada
  3  producto = catalogo.obtenerProducto(s.codigoProducto())    503 si el catálogo no responde; no se toca nada
  4  motivo = validador.validar(producto, s.montoInicial(), s.moneda())
  5  s.actualizarInstantanea(producto)                          refresca la instantánea con la respuesta actual
  6  si motivo está presente: s.rechazar(motivo.get())         APROBADA o RECHAZADA
     si no:                    s.aprobar(asesor)
  7  s = repositorio.guardar(s)                                 200 con el estado resultante
```

Si dos asesores aprueban a la vez, la segunda escritura choca con `version` y recibe 409 `VERSION_DESACTUALIZADA`. El evento de desactivación también compite por esas filas (sección 7.3).

### 7.3 Consumir `ProductoDesactivado` (diagrama 4 de secuencia)

```text
ProductoDesactivadoListener.onProductoDesactivado(EventoProductoDesactivado evento)
  @KafkaListener(topics = "${productos.eventos.topic}", groupId = "ms-solicitudes")
  @Transactional
  MDC.put("correlationId", evento.correlationId())              se limpia en el finally
  -- el mensaje trae un solo UUID: el id del producto desactivado (ms-productos publica
  -- Evento(producto.id(), ...)); ese mismo valor viaja como eventoId y como productoId
  idempotencia.procesarUnaVez(evento.id(), evento.id(),
        () -> casoUso.rechazarPendientes(evento.codigoProducto(), evento.id()))
  el ack del offset ocurre cuando el método vuelve sin excepción (después del commit)

IdempotenciaStore.procesarUnaVez(eventoId, productoId, accion): boolean
  insertadas = repositorio.insertarSiNoExiste(eventoId, productoId, Instant.now())    -- INSERT ... ON CONFLICT DO NOTHING
  si insertadas == 0: devuelve false                            el evento ya se procesó: no se ejecuta la acción
  accion.run()                                                  rechaza las pendientes en la misma transacción
  devuelve true

GestionSolicitudesServicio.rechazarPendientes(codigo, eventoId): int
  return repositorio.rechazarPendientes(codigo)                 UPDATE masivo de las PENDIENTE de ese código -> RECHAZADA
```

Por qué `ON CONFLICT DO NOTHING` y no «capturar la excepción»: en PostgreSQL un `INSERT` que viola la clave primaria **aborta la transacción en curso**; capturar la excepción y seguir no funciona. La inserción nativa `INSERT INTO evento_procesado (...) VALUES (...) ON CONFLICT (evento_id) DO NOTHING` devuelve 0 filas cuando el evento ya estaba y deja la transacción viva para el `UPDATE`. Sigue siendo la base la que decide y sin ventana de carrera (PA-04).

---

## 8. Persistencia

### 8.1 Migraciones Flyway (RT-02)

`ms-productos/src/main/resources/db/migration/V1__crear_producto.sql`:

```sql
CREATE TABLE producto (
    id              uuid            PRIMARY KEY,
    codigo          varchar(20)     NOT NULL,
    nombre          varchar(120)    NOT NULL,
    tipo            varchar(20)     NOT NULL,
    descripcion     varchar(500)    NOT NULL,
    tasa_anual      numeric(5,2)    NOT NULL,
    monto_minimo    numeric(19,2)   NOT NULL,
    moneda          varchar(3)      NOT NULL,
    estado          varchar(10)     NOT NULL,
    creado_en       timestamptz     NOT NULL,
    actualizado_en  timestamptz     NOT NULL,
    version         bigint          NOT NULL,
    CONSTRAINT uq_producto_codigo UNIQUE (codigo),
    CONSTRAINT ck_producto_tasa   CHECK (tasa_anual BETWEEN 0 AND 100),
    CONSTRAINT ck_producto_monto  CHECK (monto_minimo >= 0),
    CONSTRAINT ck_producto_usd    CHECK (moneda <> 'USD' OR tipo IN ('CUENTA_AHORROS','CDT')),
    CONSTRAINT ck_producto_tipo   CHECK (tipo IN ('CUENTA_AHORROS','CUENTA_CORRIENTE','CDT','TARJETA_CREDITO','CREDITO_CONSUMO')),
    CONSTRAINT ck_producto_moneda CHECK (moneda IN ('COP','USD')),
    CONSTRAINT ck_producto_estado CHECK (estado IN ('ACTIVO','INACTIVO'))
);
```

`ms-solicitudes/src/main/resources/db/migration/V1__crear_solicitud.sql`:

```sql
CREATE TABLE solicitud (
    id                      uuid            PRIMARY KEY,
    documento               varchar(20)     NOT NULL,
    codigo_producto         varchar(20)     NOT NULL,
    monto_inicial           numeric(19,2)   NOT NULL,
    moneda                  varchar(3)      NOT NULL,
    estado                  varchar(10)     NOT NULL,
    motivo_rechazo          varchar(32),
    producto_nombre         varchar(120),
    producto_moneda         varchar(3),
    producto_monto_minimo   numeric(19,2),
    producto_tasa_anual     numeric(5,2),
    producto_activo         boolean,
    creado_en               timestamptz     NOT NULL,
    actualizado_en          timestamptz     NOT NULL,
    version                 bigint          NOT NULL,
    CONSTRAINT ck_solicitud_motivo CHECK ((estado = 'RECHAZADA') = (motivo_rechazo IS NOT NULL)),
    CONSTRAINT ck_solicitud_instantanea CHECK (
        num_nonnulls(producto_nombre, producto_moneda, producto_monto_minimo, producto_tasa_anual, producto_activo) IN (0, 5)),
    CONSTRAINT ck_solicitud_sin_producto CHECK (
        (producto_nombre IS NULL) = (motivo_rechazo IS NOT DISTINCT FROM 'PRODUCTO_NO_EXISTE')),
    CONSTRAINT ck_solicitud_estado CHECK (estado IN ('PENDIENTE','APROBADA','RECHAZADA')),
    CONSTRAINT ck_solicitud_moneda CHECK (moneda IN ('COP','USD'))
);

CREATE TABLE evento_procesado (
    evento_id      uuid         PRIMARY KEY,
    producto_id    uuid         NOT NULL,
    procesado_en   timestamptz  NOT NULL
);
```

`ms-solicitudes/src/main/resources/db/migration/V2__indice_pendiente.sql`:

```sql
CREATE UNIQUE INDEX ux_solicitud_pendiente
    ON solicitud (documento, codigo_producto)
    WHERE estado = 'PENDIENTE';

CREATE INDEX ix_solicitud_documento ON solicitud (documento, creado_en DESC);
CREATE INDEX ix_solicitud_producto  ON solicitud (codigo_producto) WHERE estado = 'PENDIENTE';
```

Notas de fidelidad con el modelo publicado: los nombres de las restricciones son los de la figura 2 (`solicitud_pkey` y `evento_procesado_pkey` los genera PostgreSQL para la clave primaria; los demás van con nombre explícito). El conjunto de valores de `motivo_rechazo` lo garantiza la aplicación (el enum `MotivoRechazo`); la base no lleva CHECK de valores para esa columna, igual que en el modelo publicado.

### 8.2 Mapeo JPA

| Clase | Tabla | Notas |
|---|---|---|
| `ProductoEntity` | `producto` | `@Id UUID id`; `codigo` con `updatable = false`; `@Enumerated(EnumType.STRING)` en `tipo`, `moneda`, `estado`; `@Version long version`; `Instant` en las fechas. La construye `ProductoMapper` desde el agregado y viceversa (los objetos de valor se arman en el mapper). |
| `SolicitudEntity` | `solicitud` | `@Id UUID id`; `@Version long version`; la instantánea es un `@Embedded ProductoConsultadoEmbeddable` con `@AttributeOverrides` a `producto_nombre`, `producto_moneda`, `producto_monto_minimo`, `producto_tasa_anual`, `producto_activo` (las cinco columnas nullables). Hibernate trata un componente incrustado con todas las columnas nulas como `null`, que es exactamente el caso `PRODUCTO_NO_EXISTE`; encaja con `ck_solicitud_instantanea`. El `codigo` de la instantánea no tiene columna propia: se reconstruye desde `codigo_producto`. |
| `EventoProcesado` | `evento_procesado` | `@Entity` con `@Id UUID eventoId` (columna `evento_id`), `UUID productoId`, `Instant procesadoEn`. La inserción idempotente no se hace con `save()` sino con la consulta nativa de la sección 8.3. |

Estrategia de nombres: `CamelCaseToUnderscoresNamingStrategy` (la de Spring Boot por defecto), con `@Column(name = …)` explícito en las columnas compuestas para que el mapeo se lea en el código.

### 8.3 Repositorios

- `ProductoJpaRepository extends JpaRepository<ProductoEntity, UUID>`: `findByCodigo(String)`, `existsByCodigo(String)`; el listado con filtros usa `JpaSpecificationExecutor<ProductoEntity>` (una `Specification` por criterio no nulo y orden por `codigo` ascendente). `ProductoJpaAdapter.guardar` hace `saveAndFlush`; si salta una violación de `uq_producto_codigo` lanza 409 `CODIGO_DUPLICADO`.
- `SolicitudJpaRepository extends JpaRepository<SolicitudEntity, UUID>`: `existsByDocumentoAndCodigoProductoAndEstado(doc, cod, PENDIENTE)`, `findByDocumentoOrderByCreadoEnDesc(doc, pageable)`, y el `UPDATE` masivo:

```java
@Modifying(clearAutomatically = true, flushAutomatically = true)
@Query("update SolicitudEntity s set s.estado = :rechazada, s.motivoRechazo = :motivo, " +
       "s.actualizadoEn = :ahora, s.version = s.version + 1 " +
       "where s.codigoProducto = :codigo and s.estado = :pendiente")
int rechazarPendientes(@Param("codigo") String codigo, @Param("rechazada") EstadoSolicitud rechazada,
                       @Param("motivo") MotivoRechazo motivo, @Param("ahora") Instant ahora,
                       @Param("pendiente") EstadoSolicitud pendiente);
```

El `version = version + 1` es obligatorio en un UPDATE masivo: sin él, un asesor que tenga la fila cargada con la versión anterior podría aprobar una solicitud que el evento ya rechazó. `SolicitudJpaAdapter.guardar` hace `saveAndFlush`; si salta `ux_solicitud_pendiente` lanza 409 `SOLICITUD_PENDIENTE_DUPLICADA`.

- `EventoProcesadoRepository extends JpaRepository<EventoProcesado, UUID>`:

```java
@Modifying
@Query(value = "insert into evento_procesado (evento_id, producto_id, procesado_en) " +
               "values (:eventoId, :productoId, :procesadoEn) on conflict (evento_id) do nothing",
       nativeQuery = true)
int insertarSiNoExiste(@Param("eventoId") UUID eventoId, @Param("productoId") UUID productoId,
                       @Param("procesadoEn") Instant procesadoEn);
```

---

## 9. Eventos (COM-02, PA-04)

| Elemento | Valor |
|---|---|
| Topic | `productos.eventos`; 1 partición, factor de réplica 1 en el compose; se crea con un bean `NewTopic` en ms-productos (KafkaAdmin) y el broker arranca con `auto.create.topics.enable=false` (decisión) |
| Productor | `KafkaEventoPublisher` (ms-productos), `KafkaTemplate<String, Evento>`; clave de la partición: `codigoProducto`; se publica después del commit (decisión) |
| Consumidor | `ProductoDesactivadoListener` (ms-solicitudes), `@KafkaListener(topics = "${productos.eventos.topic}", groupId = "ms-solicitudes")` (decisión el nombre del grupo) |
| Clase del productor | `Evento(UUID id, String codigoProducto, Instant ocurridoEn, String correlationId)` |
| Clase del consumidor | `EventoProductoDesactivado(UUID id, String codigoProducto, Instant ocurridoEn, String correlationId)` (copia propia; sin librería compartida) |
| Momento | Al desactivar un producto activo, tras el commit de la transacción que guarda `estado = INACTIVO` |
| Efecto | Toda solicitud `PENDIENTE` de ese `codigo_producto` pasa a `RECHAZADA` con motivo `PRODUCTO_DESACTIVADO` (UC-11) |

Cuerpo publicado en el diagrama 4 de secuencia y en la figura 2 de arquitectura:

```json
{
  "id": "9f1c2a7e-3b4d-4c5e-8f6a-7b8c9d0e1f2a",
  "codigoProducto": "AHO-01",
  "ocurridoEn": "2026-12-16T15:04:05Z",
  "correlationId": "b7e2c9a1-4f0e-4d1e-9a55-1f0c2d3e4f5a"
}
```

Configuración (decisión, valores en `application.yml`):

```yaml
spring:
  kafka:
    bootstrap-servers: kafka:9092
    producer:
      acks: all
      properties:
        enable.idempotence: true
        allow.auto.create.topics: false
    properties:
      spring.json.add.type.headers: false
```

```yaml
# ms-productos: serializa el record Evento (decisión de implementación: subclase de JsonSerializer
# con ObjectMapper propio, JavaTimeModule y WRITE_DATES_AS_TIMESTAMPS desactivado, para que
# ocurridoEn salga como texto ISO-8601 y no como número epoch, como fija el cuerpo de arriba)
spring.kafka.producer.value-serializer: com.banca.tecnica.productos.infrastructure.messaging.EventoJsonSerializer

# ms-solicitudes: deserializa a su propia clase
spring.kafka.consumer:
  value-deserializer: org.springframework.kafka.support.serializer.JsonDeserializer
  properties:
    spring.json.trusted.packages: "com.banca.tecnica.solicitudes.infrastructure.messaging"
    spring.json.value.default.type: com.banca.tecnica.solicitudes.infrastructure.messaging.EventoProductoDesactivado
```

Detalles que fijan los diagramas: el evento no lleva el agregado (solo id, código, instante y correlación); no hay consulta previa de idempotencia (la clave primaria decide); el `INSERT` en `evento_procesado` y el `UPDATE` de las pendientes se confirman juntos; el evento solo toca `estado = PENDIENTE` (lo ya cerrado no cambia); si el envío falla, el cliente de Kafka reintenta y el consumidor tolera duplicados. No hay outbox ni topic de descartes en esta entrega: quedan como deuda declarada (sección 16).

El topic no lo crea nadie más que ms-productos: `KafkaTopicoConfig` declara un bean `NewTopic` (`productos.eventos`, 1 partición, 1 réplica) que `KafkaAdmin` aplica al arrancar el contexto, y el broker del compose lleva `KAFKA_AUTO_CREATE_TOPICS_ENABLE=false`. Por eso el compose pone `healthcheck` al broker y los dos servicios lo esperan con `condition: service_healthy` (sección 14.1): cuando arrancan, el topic ya se puede crear. Comprobado con el compose (F12-T3, 2026-12-30): con el volumen `kafka-data` recién creado y solo el broker en marcha, `kafka-topics.sh --list` no devuelve ningún topic y `--describe --topic productos.eventos` falla con «does not exist as expected»; al arrancar `db-productos` y `ms-productos`, el topic aparece con `PartitionCount: 1`, `ReplicationFactor: 1`, `Replicas: 1` e `Isr: 1`, y el log de ms-productos muestra el cliente `kafka.admin.client for ms-productos-admin-0`. Con el stack completo y sin publicar nada, el grupo `ms-solicitudes` ya tiene un consumidor asignado a `productos.eventos-0` (`CURRENT-OFFSET -`, `LOG-END-OFFSET 0`) y sin avisos `UNKNOWN_TOPIC_OR_PARTITION`; tras desactivar un producto por la API, el grupo queda en `CURRENT-OFFSET 1` y `LAG 0`.

---

## 10. Caché y resiliencia

### 10.1 Caché del catálogo (PA-02)

`CacheConfig` (ms-productos) con `@EnableCaching`, `cacheManager(): CaffeineCacheManager` y el atributo publicado `ttl: Duration = 10 min`:

```yaml
spring:
  cache:
    type: caffeine
    cache-names: productos
    caffeine:
      spec: maximumSize=1000,expireAfterWrite=600s
```

- `@Cacheable("productos")` en `GestionProductosServicio.consultarPorCodigo` y `listar`; `@CacheEvict(value = "productos", allEntries = true)` en `registrar`, `actualizar`, `desactivar` y `reactivar`.
- La clave de caché la genera Spring a partir de los argumentos (`codigo`, o `filtro` + página); el TTL de 10 minutos es la red de seguridad si alguna escritura no pasa por el servicio.
- El catálogo de clientes sale de la caché; el listado filtrado con `estado` forzado (sección 5.3) entra con esa misma clave.

### 10.2 Resiliencia de la llamada al catálogo (PA-03)

`ResilienciaConfig` (ms-solicitudes) declara `circuitBreakerRegistry()`, `retryRegistry()` y `circuitBreakerFactory()`; nombres de instancia: `catalogo` (decisión). Los valores de diseño viven en `ResilienciaConfig.circuitBreakerConfig()` y `retryConfig()` (no en claves `resilience4j.*` de `application.yml`), y son los publicados en [diagrama-de-estados.html](diagrama-de-estados.html):

```text
// circuitBreakerConfig() · instancia catalogo
slidingWindowType COUNT_BASED · slidingWindowSize 10 · minimumNumberOfCalls 10
failureRateThreshold 50 · waitDurationInOpenState 30 s
permittedNumberOfCallsInHalfOpenState 3 · automaticTransitionFromOpenToHalfOpenEnabled true
ignoreExceptions CatalogoNoDisponibleException

// retryConfig() · instancia catalogo
maxAttempts 3 (la llamada y dos reintentos) · waitDuration 500 ms
retryExceptions IOException · ResourceAccessException · HttpServerErrorException
```

- Tiempo máximo de espera: 2 s de conexión y 2 s de lectura en el `RestClient` (decisión de reparto; el diagrama dice «timeout de 2 s»).
- `minimumNumberOfCalls` igual a la ventana (10): el valor por defecto de Resilience4j es 100 y con una ventana de 10 el circuito no llegaría a abrirse.
- `HttpServerErrorException` en `retryExceptions`: un 5xx se reintenta igual que un timeout o un fallo de conexión; «una llamada que agota los reintentos es un solo fallo» (nota de la máquina del circuito).
- Composición: el circuit breaker envuelve al reintento (`CircuitBreaker` por fuera, `Retry` por dentro), de modo que la ventana cuenta **llamadas lógicas** y no intentos (publicado en la máquina del circuito).
- Cuentan como fallo: 5xx, error de conexión y timeout agotado. Un 4xx es una respuesta y no abre el circuito. El 404 no es fallo: es `PRODUCTO_NO_EXISTE`.
- `CircuitBreakerFactory` es una fachada propia de dos métodos (`create(nombre)`) sobre `CircuitBreakerRegistry`: el starter 2.4.0 de Spring Boot 3 ya no trae `Resilience4JCircuitBreakerFactory` ni un `run(supplier, fallback)`, y el `CircuitBreaker` de la librería solo ofrece `executeSupplier`.
- `ProductoClienteRest.obtenerProducto(codigo)`:

```text
cb    = cbFactory.create("catalogo")
retry = retryRegistry.retry("catalogo")
call  = () -> restClient.get().uri("/api/productos/{codigo}", codigo).retrieve().body(ProductoResponse.class)
try   { return cb.executeSupplier(Retry.decorateSupplier(retry, call)) }
catch (Exception ex) { return fallback(codigo, ex) }        circuito abierto o fallo agotado tras los reintentos

fallback(codigo, ex): lanza CatalogoNoDisponibleException                    el manejador lo traduce a 503 {mensaje, correlationId}
```

- `RestClient` configurado con la URL base `productos.catalogo.url` (`http://ms-productos:8081`), un `ClientHttpRequestFactory` con los timeouts y el `CorrelationIdInterceptor` que añade `X-Correlation-Id` desde el MDC y reenvía el `Authorization` de la petición de entrada (token relay, sección 3.3).
- Respuestas del catálogo en `ProductoClienteRest`: 200 → `ProductoConsultado` (la instantánea; `activo` es `estado = ACTIVO`); 404 → `null`; 4xx distinto de 404 → `CatalogoNoDisponibleException` sin contar como fallo (`ignoreExceptions`); 5xx, timeout o conexión → tres intentos y, agotados, `CatalogoNoDisponibleException`.

---

## 11. Estados y transiciones

Las máquinas completas están en [diagrama-de-estados.html](diagrama-de-estados.html). Esta es la tabla de transiciones que el código debe permitir, ni una más.

### 11.1 `Solicitud` (`EstadoSolicitud`)

| Origen | Disparador | Guarda | Efecto | Destino |
|---|---|---|---|---|
| — | `crear(datos, producto)` | `validar()` vacío | nace con la instantánea | `PENDIENTE` |
| — | `crear(datos, producto)` | `validar()` devuelve un motivo | `/ rechazar(motivo)` | `RECHAZADA` |
| `PENDIENTE` | `aprobar(asesor)` | la revalidación no da motivo | actualiza `actualizadoEn` | `APROBADA` |
| `PENDIENTE` | `aprobar(asesor)` | la revalidación da motivo | `/ rechazar(motivo)` | `RECHAZADA` |
| `PENDIENTE` | `ProductoDesactivado` | `esDelProducto(codigo)` | `motivo = PRODUCTO_DESACTIVADO` | `RECHAZADA` |

`APROBADA` y `RECHAZADA` son finales (`esFinal() == true`); cualquier comando sobre ellas → 409 `SOLICITUD_NO_PENDIENTE`. `RECHAZADA` siempre lleva `motivoRechazo` no nulo.

### 11.2 `Producto` (`EstadoProducto`)

| Origen | Disparador | Guarda | Efecto | Destino |
|---|---|---|---|---|
| — | `registrar(datos)` | `estado = ACTIVO` | `@CacheEvict` | `ACTIVO` |
| — | `registrar(datos)` | `estado = INACTIVO` | `@CacheEvict` | `INACTIVO` |
| `ACTIVO` | `actualizar(datos)` | `validarActualizable()` | `@CacheEvict` | `ACTIVO` |
| `ACTIVO` | `desactivar()` | — | publica `ProductoDesactivado`; `@CacheEvict(allEntries = true)` | `INACTIVO` |
| `INACTIVO` | `reactivar()` | — | `@CacheEvict`; vuelve a admitir `actualizar()` | `ACTIVO` |
| `INACTIVO` | `actualizar(datos)` | `validarActualizable()` falla | 409 `PRODUCTO_INACTIVO` | `INACTIVO` |

### 11.3 Circuit breaker del catálogo (PA-03)

| Estado | Disparador | Destino |
|---|---|---|
| `CERRADO` | tasa de fallos ≥ 50 % en la ventana de 10 llamadas | `ABIERTO` |
| `ABIERTO` | pasan 30 s | `SEMI_ABIERTO` |
| `SEMI_ABIERTO` | 3 sondas correctas | `CERRADO` |
| `SEMI_ABIERTO` | 1 sonda falla | `ABIERTO` |

En `ABIERTO` no se llama al catálogo: se va directo al fallback (503, COM-03).

---

## 12. Pruebas automáticas (RT-04, PA-09)

- JUnit 5 y Mockito en los dos microservicios (RT-04); las aserciones con AssertJ, que ya viene en `spring-boot-starter-test` (decisión).
- Las pruebas `*Test` no levantan contexto de Spring: prueban el agregado, el validador y el servicio con dobles de los puertos (Mockito). Las `*IT` usan Testcontainers con PostgreSQL 16 y Kafka reales (PA-09) y se ejecutan en la fase `verify` (`maven-failsafe-plugin`), separadas de las unitarias (`surefire`).
- Implementación de F13-T1 (decisión): los dos `pom.xml` declaran `maven-surefire-plugin` con `exclude` `**/*IT.java` y `maven-failsafe-plugin` (3.5.6, la versión que gestiona el parent de Spring Boot) con `executions` `integration-test` + `verify` e `include` `**/*IT.java`. `mvn test` corre solo las unitarias (30 en `ms-productos`, 53 en `ms-solicitudes`); `mvn verify` añade los `*IT` (11 en `ms-productos`: `ProductoJpaAdapterIT` 4, `CacheProductosIT` 3, `KafkaEventoPublisherIT` 4; 18 en `ms-solicitudes`: `SolicitudJpaAdapterIT` 14, `ProductoDesactivadoListenerIT` 4). Los `*IT` necesitan el daemon de Docker: sin él, `mvn verify` falla en `integration-test` en vez de saltarlos.
- Implementación de F13-T2 (decisión): los CHECK de la tabla `producto` se prueban con un INSERT crudo por `JdbcTemplate` que se salta el dominio (el agregado no deja construir valores inválidos: RN-02 y RN-03 se cumplen antes de llegar a la base) y se espera `DataIntegrityViolationException` con el nombre de la restricción en el mensaje. `SolicitudJpaAdapterIT` ya los cubría desde F6 (`checkMotivo`, `checkInstantaneaYSinProducto`, `checkEstadoYMoneda`, `duplicadoPendienteLanza409`, `rechazarPendientesSoloAfectaPendientesDelProductoYSubeVersion`); `ProductoJpaAdapterIT` pasa de 4 a 8 pruebas y los `*IT` de `ms-productos` de 11 a 15.
- JaCoCo (PA-09): `jacoco-maven-plugin` con `prepare-agent` y `report` en `verify`; el reporte queda en `target/site/jacoco/index.html` y se enlaza desde el README. Sin umbral que rompa el build (decisión); el reporte se adjunta igual.
- Implementación de F13-T4: `jacoco-maven-plugin` 0.8.16 en los dos `pom.xml`, `prepare-agent` en `initialize` (el agente viaja en la propiedad `argLine`, que heredan `surefire` y `failsafe`, y escribe `target/jacoco.exec`) y `report` atado a `verify` (HTML + XML + CSV en `target/site/jacoco`). Cobertura medida con `mvn verify`: `ms-productos` líneas 89,1 % (442/496), ramas 64,6 % (102/158), métodos 90,6 % (154/170); `ms-solicitudes` líneas 87,9 % (536/610), ramas 62,8 % (118/188), métodos 89,5 % (171/191).
- Pipeline (PA-10, opcional): un workflow de GitHub Actions con `mvn -B verify` en `ms-productos` y `ms-solicitudes` y `npm test` en `frontend`.

### 12.1 ms-productos

| Prueba | Qué comprueba |
|---|---|
| `ProductoTest.registrarNaceActivoConFechas` | `registrar` con estado ACTIVO deja `estaActivo()`, `id` no nulo y `creadoEn == actualizadoEn` |
| `ProductoTest.registrarRespetaEstadoInactivo` | PRD-01: el alta puede nacer INACTIVO |
| `ProductoTest.tasaFueraDeRango` | RN-02: -0.01 y 100.01 lanzan; 0 y 100 se aceptan |
| `ProductoTest.montoMinimoNegativo` | RN-02: -0.01 lanza; 0 se acepta |
| `ProductoTest.usdSoloAhorrosYCdt` | RN-03: USD con `CUENTA_AHORROS` y `CDT` pasa; con `CUENTA_CORRIENTE`, `TARJETA_CREDITO` y `CREDITO_CONSUMO` lanza |
| `ProductoTest.codigoConFormatoInvalido` | RN-01: vacío, 1 carácter, con espacio o 21 caracteres lanzan |
| `ProductoTest.actualizarEnInactivo` | RN-04: `ProductoInactivoException` |
| `ProductoTest.actualizarNoCambiaCodigo` | RN-01: tras `actualizar`, `codigo` es el mismo |
| `ProductoTest.desactivarYReactivar` | ACTIVO → INACTIVO → ACTIVO; desactivar un inactivo no cambia `actualizadoEn` |
| `GestionProductosServicioTest.registrarDuplicado` | `existePorCodigo` true → 409 `CODIGO_DUPLICADO`, `guardar` no se llama |
| `GestionProductosServicioTest.registrarGuarda` | guarda y no publica evento |
| `GestionProductosServicioTest.actualizarVersionVieja` | `version` distinta → 409 `VERSION_DESACTUALIZADA`, no guarda |
| `GestionProductosServicioTest.desactivarPublicaEvento` | publica un `Evento` con id, `codigoProducto`, `ocurridoEn` y el `correlationId` del MDC |
| `GestionProductosServicioTest.desactivarInactivoNoPublica` | producto INACTIVO: no publica |
| `ProductoControllerTest` | `@WebMvcTest`: sin token 401; CLIENTE en `POST /api/productos` 403; ADMINISTRADOR 201; `GET /api/productos` con estado forzado para CLIENTE |
| `ProductoJpaAdapterIT` | Testcontainers PostgreSQL: guardar y buscar por código; violación de `uq_producto_codigo` → 409; `@Version`; filtros del listado; los seis CHECK de la tabla (`ck_producto_tasa`, `ck_producto_monto`, `ck_producto_usd`, `ck_producto_tipo`, `ck_producto_moneda`, `ck_producto_estado`) con un INSERT crudo por `JdbcTemplate` (F13-T2) |
| `KafkaEventoPublisherIT` | Testcontainers Kafka: el mensaje llega al topic con los cuatro campos y la clave `codigoProducto`; `ocurridoEn` es texto ISO-8601 que se parsea al mismo instante del `Evento` (F13-T3); publicación tras el commit con el `correlationId` del MDC; un INACTIVO no publica; el topic existe con una partición por el bean `NewTopic` |

### 12.2 ms-solicitudes

| Prueba | Qué comprueba |
|---|---|
| `ValidadorSolicitudTest.ordenDeMotivos` | producto null gana a todo; inactivo gana a moneda; moneda gana a monto; vacío cuando todo cumple |
| `ValidadorSolicitudTest.montoExactoAlMinimo` | `cubreMonto` con importe igual al mínimo no da motivo |
| `SolicitudTest.crearPendiente` | `crear` deja PENDIENTE, sin motivo, con instantánea |
| `SolicitudTest.rechazarYMotivo` | `rechazar` deja RECHAZADA con motivo y `esFinal()` true |
| `SolicitudTest.aprobarCerrada` | `aprobar` o `rechazar` sobre APROBADA o RECHAZADA lanza `SolicitudNoPendienteException` |
| `SolicitudTest.documentoInvalido` | documento vacío o de 5 caracteres → 400 |
| `SolicitudTest.actualizarInstantanea` | reemplaza la instantánea y admite null |
| `GestionSolicitudesServicioTest.crearConProductoSimulado` | **RT-04**: el puerto del catálogo devuelve el producto simulado (Mockito) y la solicitud queda PENDIENTE |
| `GestionSolicitudesServicioTest.crearSinProducto` | el puerto devuelve null → RECHAZADA `PRODUCTO_NO_EXISTE`, instantánea null |
| `GestionSolicitudesServicioTest.crearMonedaDistinta` | puerto devuelve producto en COP y se pide USD → RECHAZADA `MONEDA_NO_COINCIDE` |
| `GestionSolicitudesServicioTest.crearDuplicada` | `existePendiente` true → 409 `SOLICITUD_PENDIENTE_DUPLICADA`; `verify(catalogo, never())` |
| `GestionSolicitudesServicioTest.crearCatalogoCaido` | el puerto lanza `CatalogoNoDisponibleException` → 503 y `guardar` no se llama (COM-03) |
| `GestionSolicitudesServicioTest.aprobarCerrada` | 409 y no llama al catálogo |
| `GestionSolicitudesServicioTest.aprobarRevalidacionConMotivo` | el catálogo devuelve el producto ahora inactivo → RECHAZADA `PRODUCTO_INACTIVO`, no APROBADA |
| `GestionSolicitudesServicioTest.aprobarOk` | pasa a APROBADA y guarda |
| `GestionSolicitudesServicioTest.rechazarPendientes` | devuelve el número de filas que informa el repositorio |
| `ProductoClienteRestTest.mapeoYErrores` | `MockRestServiceServer`: 200 → `ProductoConsultado`; 404 → null; 500 o timeout → `CatalogoNoDisponibleException`; con el circuito abierto no sale petición y se va al fallback |
| `SolicitudControllerTest` | `@WebMvcTest`: CLIENTE en la aprobación 403; ASESOR 200; 409 con `{codigo, mensaje, correlationId}`; 503 con `correlationId`; CLIENTE consultando una solicitud ajena 403 |
| `SolicitudJpaAdapterIT` | Testcontainers PostgreSQL: `ux_solicitud_pendiente` deja una sola PENDIENTE por documento y código; una APROBADA convive con una PENDIENTE; `ck_solicitud_motivo`, `ck_solicitud_instantanea` y `ck_solicitud_sin_producto` rechazan lo que deben; `rechazarPendientes` incrementa `version` |
| `ProductoDesactivadoListenerIT` | Testcontainers PostgreSQL y Kafka: un evento rechaza las PENDIENTE del código con `PRODUCTO_DESACTIVADO`; el reenvío del mismo evento no cambia nada y deja una sola fila en `evento_procesado` |

---

## 13. Frontend Angular (PA-11)

Clases publicadas en el diagrama 6 de clases.

| Pieza | Contrato |
|---|---|
| `CatalogoComponent` | `productos: Producto[]`, `filtro: FiltroCatalogo`; `ngOnInit()` carga con `ProductoService.listar`; `buscar(filtro)` recarga; `abrirSolicitud(codigo)` navega a `/solicitudes/nueva/:codigo` |
| `SolicitudFormComponent` | `form: FormGroup` (documento, montoInicial, moneda; el código llega por la ruta), `enviando: boolean`; `enviar()` llama a `SolicitudService.crear` y muestra el estado resultante o el motivo de rechazo; `manejarError(respuesta)` traduce 400, 409 y 503 a un mensaje legible (con `correlationId` si viene) |
| `ProductoService` | `listar(filtros): Observable<Producto[]>`, `obtener(codigo): Observable<Producto>` contra `/api/productos` |
| `SolicitudService` | `crear(solicitud): Observable<Solicitud>`, `listar(doc): Observable<Solicitud[]>` contra `/api/solicitudes` |
| `AuthInterceptor` | añade `Authorization: Bearer <token>` y `X-Correlation-Id` (`crypto.randomUUID()`) a cada llamada; todas van a `/api`, nunca a un microservicio |

- Rutas (decisión): `/catalogo` → `CatalogoComponent`; `/solicitudes/nueva/:codigo` → `SolicitudFormComponent`; el resto redirige a `/catalogo`. No hay componente publicado para listar solicitudes: `SolicitudService.listar` queda disponible y la pantalla de «mis solicitudes» es deuda (sección 16).
- El token se guarda en `sessionStorage` (clave `token`) y lo carga un servicio mínimo de sesión; no hay pantalla de login en la entrega (decisión): el README explica cómo obtener un token del emisor de desarrollo.
- `nginx.conf` del contenedor: sirve la SPA con `try_files $uri $uri/ /index.html` y reenvía `location /api/` a `http://api-gateway:8080` (sin barra final en `proxy_pass`, para que la ruta viaje tal cual), con `proxy_http_version 1.1`, las cabeceras `Host`, `X-Real-IP`, `X-Forwarded-For` y `X-Forwarded-Proto`, y `proxy_connect_timeout`/`proxy_read_timeout` de 5 s y 30 s; `Authorization` y `X-Correlation-Id` pasan solas porque nginx reenvía las cabeceras de la petición. `location = /index.html` añade `Cache-Control: no-store` para que un despliegue nuevo se vea al recargar. Así el navegador solo habla con el 4200 y nunca con un microservicio. En desarrollo, `ng serve` con `proxy.conf.json` a `http://localhost:8080`.
- Los modelos `Producto`, `Solicitud`, `FiltroCatalogo` reproducen los JSON de la sección 5 (campos en camelCase, `producto` anulable en `Solicitud`).

---

## 14. Despliegue, configuración y README

### 14.1 `docker-compose.yml` (RT-06)

Siete servicios en la red por defecto del compose; sólo `frontend` y `api-gateway` publican puerto. La vista física de todo esto —nodos, artefactos, puertos, volúmenes y orden de arranque— está en [despliegue.html](despliegue.html). Extracto con lo que no es obvio:

```yaml
services:
  db-productos:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: ms_productos
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes: [pg-productos:/var/lib/postgresql/data]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d ms_productos"]
      interval: 5s
      timeout: 3s
      retries: 20

  ms-productos:
    build: ./ms-productos
    environment:
      SPRING_DATASOURCE_URL: jdbc:postgresql://db-productos:5432/ms_productos
      SPRING_DATASOURCE_USERNAME: ${POSTGRES_USER}
      SPRING_DATASOURCE_PASSWORD: ${POSTGRES_PASSWORD}
      SPRING_KAFKA_BOOTSTRAP_SERVERS: kafka:9092
      JWT_SECRET: ${JWT_SECRET}
      JWT_ISSUER: ${JWT_ISSUER}
    depends_on:
      db-productos: { condition: service_healthy }
      kafka: { condition: service_healthy }
    healthcheck:
      test: ["CMD-SHELL", "wget -qO- http://localhost:8081/actuator/health | grep -q '\"status\":\"UP\"'"]
      interval: 10s
      timeout: 3s
      retries: 12

  api-gateway:
    build: ./api-gateway
    ports: ["8080:8080"]
    depends_on:
      ms-productos: { condition: service_healthy }
      ms-solicitudes: { condition: service_healthy }

  frontend:
    build: ./frontend
    ports: ["4200:80"]
    depends_on: [api-gateway]

  # db-solicitudes: igual que db-productos con ms_solicitudes y pg-solicitudes
  # ms-solicitudes: igual que ms-productos, puerto 8082, con
  #   PRODUCTOS_CATALOGO_URL: http://ms-productos:8081
  # kafka: apache/kafka:3.9.0 en KRaft de un nodo (KAFKA_NODE_ID=1, KAFKA_PROCESS_ROLES=broker,controller,
  #   listener anunciado PLAINTEXT://kafka:9092, KAFKA_AUTO_CREATE_TOPICS_ENABLE=false,
  #   KAFKA_LOG_DIRS=/var/lib/kafka/data, volumen kafka-data:/var/lib/kafka/data y healthcheck con
  #   kafka-broker-api-versions.sh); ms-productos y ms-solicitudes esperan kafka: condition: service_healthy

volumes:
  pg-productos:
  pg-solicitudes:
  kafka-data:
```

- `api-gateway` y `frontend` esperan a que los servicios estén `healthy`; `ms-solicitudes` espera a su base y a Kafka; `ms-productos` igual. El orden que exige RT-06 queda en los `depends_on`.
- Las imágenes de los servicios son multi-etapa: `maven:3.9-eclipse-temurin-17` para compilar y `eclipse-temurin:17-jre-alpine` para ejecutar (decisión); el `Dockerfile` de `frontend` usa `node:20-alpine` y `nginx:1.27-alpine` (decisión). Cada módulo lleva su `Dockerfile` y su `.dockerignore` y el contexto de build es la carpeta del módulo (`build: ./ms-productos`, etc.): la etapa de compilación copia `pom.xml` y `src`, ejecuta `mvn -B -ntp -DskipTests package` y la de ejecución copia solo el jar como `/app/app.jar`, crea el usuario `app` (no root) y arranca con `java $JAVA_OPTS -jar /app/app.jar`; el `frontend` hace `npm ci` y `npm run build` y copia `dist/frontend/browser` a `/usr/share/nginx/html`. Los tres `pom.xml` declaran `spring-boot-maven-plugin` para que el jar sea ejecutable (decisión).
- `kafka` con `apache/kafka` en modo KRaft de un nodo; el topic lo crea `ms-productos` al arrancar (bean `NewTopic`) y el broker no auto-crea topics.
- Decisiones del compose (F12-T2): el broker tarda unos 15 s en aceptar clientes y `KafkaAdmin` no crea el topic si al arrancar el broker no responde, así que `kafka` lleva healthcheck (`kafka-broker-api-versions.sh --bootstrap-server localhost:9092`) y los dos microservicios lo esperan con `condition: service_healthy`. `KAFKA_LOG_DIRS=/var/lib/kafka/data` hace que el volumen `kafka-data` guarde los logs (el valor por defecto de la imagen es `/tmp/kraft-combined-logs`). Los dos servicios reciben `POSTGRES_USER` y `POSTGRES_PASSWORD` (los placeholders del `application.yml`) además de `SPRING_DATASOURCE_*`; `ms-solicitudes` recibe `PRODUCTOS_CATALOGO_URL=http://ms-productos:8081`. El proyecto se llama como la carpeta (`java-springboot-banking-microservices-novatec-28dic2026`), sin `name:` propio.
- `.env.example` (ENT-04):

```text
POSTGRES_USER=banco_app
POSTGRES_PASSWORD=cambia_esta_clave
JWT_SECRET=cambia_esta_clave_de_al_menos_32_caracteres
JWT_ISSUER=banco-tecnica
```

- `.gitignore`: `target/`, `build/`, `node_modules/`, `dist/`, `.env`, `.idea/`, `*.iml` (ENT-05).
- Usuarios de prueba (RD-04): un token por rol firmado con `JWT_SECRET` por el script `dev/tokens.sh <sub> <rol>[,<rol>...]` (HS256, claims `sub`, `roles`, `iss`, `iat` y `exp`, vigencia de 600 s o `TOKEN_VIGENCIA_S`, `JWT_SECRET` y `JWT_ISSUER` del entorno o de `.env`/`.env.example`; solo necesita `openssl`) y pegado en el README, con `sub` de ejemplo (un asesor y un cliente con documento `1032456789`). La colección de Postman de `postman/` trae la variable `token`.
- Prueba de humo del compose (F12-T5, VER-02): `dev/humo-compose.sh [URL_BASE]` encadena con `curl` el recorrido completo contra el gateway en nueve pasos y 30 comprobaciones: espera a que `/actuator/health` dé `UP` (hasta `ESPERA_SALUD_S`, 90 s por defecto), crea el producto `HUMO-01` como ADMINISTRADOR y lo consulta, crea una solicitud PENDIENTE (cliente `1032456789`) y otra RECHAZADA por moneda (cliente `1032456791`, USD sobre producto COP → `MONEDA_NO_COINCIDE`), crea una segunda PENDIENTE (cliente `1032456790`) que queda a la espera del evento, aprueba la primera como ASESOR, desactiva el producto con `DELETE` (`204`) y comprueba que queda `INACTIVO`, y espera hasta `ESPERA_EVENTO_S` (60 s) a que la PENDIENTE pase a `RECHAZADA` con `PRODUCTO_DESACTIVADO` y la APROBADA siga `APROBADA`. Acepta la URL base por argumento o por la variable `URL_BASE` (por defecto `http://localhost:8080`), el código por `CODIGO` y fabrica los tokens con `dev/tokens.sh`. Sale con 0 si todo pasa y con 1 si alguna comprobación falla. Necesita `bash`, `curl` y `openssl` (Git Bash en Windows). El README de la entrega (F15) lo cita como la forma de repetir el recorrido de RD-06.
- Datos de demostración (F16-T3): `dev/demo-datos.sh [URL_BASE]` crea por la API, con los tokens de `dev/tokens.sh`, cinco productos (uno por tipo: `DEMO-AHO`, `DEMO-COR`, `DEMO-CDT`, `DEMO-TC` y `DEMO-CRE`) y cuatro solicitudes (1032456789 · `DEMO-AHO` 100.000 COP → PENDIENTE; 1032456790 · `DEMO-COR` 500.000 COP → APROBADA por el asesor; 1032456791 · `DEMO-CDT` 100 USD → RECHAZADA con `MONTO_INSUFICIENTE`, el mínimo es 1.000; 1032456790 · `DEMO-CDT` 2.000 USD → PENDIENTE), y al final relista las solicitudes por documento para imprimir el resumen (2 PENDIENTE · 1 APROBADA · 1 RECHAZADA). Admite `URL_BASE` por argumento o por entorno, `ENV_FILE` y `ESPERA_SALUD_S`; sale con 0 si las comprobaciones pasan. Una segunda pasada salta productos y PENDIENTE duplicados (409) pero volvería a crear la APROBADA y la RECHAZADA por monto; para empezar limpio, `docker compose down -v`.

### 14.2 Propiedades por servicio (resumen ejecutable)

Ya están en la tabla «Propiedades» de [arquitectura.html](arquitectura.html); para el `application.yml` de cada módulo:

| Propiedad | api-gateway | ms-productos | ms-solicitudes |
|---|---|---|---|
| `server.port` | 8080 | 8081 | 8082 |
| `spring.datasource.url` | — | `jdbc:postgresql://db-productos:5432/ms_productos` | `jdbc:postgresql://db-solicitudes:5432/ms_solicitudes` |
| `spring.flyway.enabled` | — | `true` | `true` |
| `spring.kafka.bootstrap-servers` | — | `kafka:9092` | `kafka:9092` |
| `productos.eventos.topic` | — | `productos.eventos` | `productos.eventos` |
| `productos.catalogo.url` | — | — | `http://ms-productos:8081` |
| `spring.cache.*` | — | Caffeine, `productos`, 600 s | — |
| resiliencia | — | — | instancia `catalogo` en `ResilienciaConfig` (sección 10.2); sin claves `resilience4j.*` en el yml |
| `jwt.secret` · `jwt.issuer` | `${JWT_SECRET}` · `${JWT_ISSUER}` | idem | idem |
| Rutas | `/api/productos/** → http://ms-productos:8081`, `/api/solicitudes/** → http://ms-solicitudes:8082` | — | — |
| `management.endpoints.web.exposure.include` | `health,info` | `health,info` | `health,info` |
| `springdoc.swagger-ui.path` | `/swagger-ui.html` (especificación agregada) | `/swagger-ui.html` | `/swagger-ui.html` |
| Documentación agregada | `springdoc.swagger-ui.urls` con dos documentos: `/docs/productos/v3/api-docs` y `/docs/solicitudes/v3/api-docs`; dos rutas con `SetPath=/v3/api-docs` hacia cada servicio | — | — |
| Servidor y seguridad del documento | `OpenApiConfig`: `servers: ["/"]` y esquema `bearerAuth` (HTTP Bearer JWT) como requisito global | idem | idem |

### 14.3 README de la entrega (RD-01 … RD-08)

| Punto | Qué debe contener |
|---|---|
| RD-01 | Descripción de la solución y decisiones con su porqué: Kafka frente a RabbitMQ (el evento es un aviso, no una cola de trabajo; un solo topic y un consumidor), por qué dos bases, por qué el índice único parcial de RN-05, por qué el gateway y la doble capa, por qué la instantánea |
| RD-02 | Requisitos: Docker con Compose v2 y, para desarrollo sin contenedores, JDK 17, Maven 3.9 y Node 20 |
| RD-03 | Clonar, `cp .env.example .env`, `docker compose up --build`; URLs de comprobación |
| RD-04 | Puertos: gateway 8080, frontend 4200, Swagger `/swagger-ui.html` por servicio; usuarios de prueba con su token |
| RD-05 | `mvn test` por servicio, `mvn verify` con Testcontainers y JaCoCo, `npm test` en el frontend |
| RD-06 | Ejemplos con `curl` o la colección de Postman; mínimo: crear producto, consultar, crear solicitud (PENDIENTE y RECHAZADA), aprobar, desactivar y ver el rechazo por evento |
| RD-07 | Puntos adicionales implementados: PA-01 a PA-11 con una línea cada uno y dónde verlo |
| RD-08 | Supuestos (los de la sección 16 y los declarados en cada página) y qué mejoraría con más tiempo |

El README incluye además los tres diagramas que exige el punto 4 de la entrega (VER-05): DIA-01 es [arquitectura.html](arquitectura.html), DIA-02 es [modelo-de-datos.html](modelo-de-datos.html) y DIA-03 es el diagrama 1 de [diagrama-de-secuencia.html](diagrama-de-secuencia.html). Se copian en `docs/diagramas/` como capturas o PDF, o se enlazan si el repositorio de la entrega publica estas páginas.

---

## 15. Matriz de la entrega

### 15.1 Requisitos técnicos (RT)

| Requisito | Cómo se cumple | Dónde se verifica |
|---|---|---|
| RT-01 | Java 17 y Spring Boot 3 (MVC, Data JPA, validation) en los dos servicios | Secciones 2.2, 3.1; `pom.xml` |
| RT-02 | Una base PostgreSQL por servicio; Flyway con `V1` (productos) y `V1`/`V2` (solicitudes) | Sección 8.1; `db/migration/` |
| RT-03 | `RestClient` para la consulta al catálogo y Kafka para el evento | Secciones 7, 9, 10.2 |
| RT-04 | JUnit 5 y Mockito en los dos servicios; `GestionSolicitudesServicioTest.crearConProductoSimulado` simula la respuesta del otro microservicio | Sección 12 |
| RT-05 | Maven en los tres módulos Java | Sección 3.1 |
| RT-06 | `docker compose up` levanta servicios, bases y broker | Sección 14.1; VER-02 |
| RT-07 | `ErrorRespuesta` con `codigo`, `mensaje` y `correlationId`; tabla de códigos | Sección 3.2 |

### 15.2 Puntos adicionales (PA)

| Punto | Cómo se cumple | Dónde |
|---|---|---|
| PA-01 | Puertos y adaptadores por servicio (sección 2.2); puertos publicados en los diagramas 3 y 4 de clases | 2.2, 4 |
| PA-02 | Caché Caffeine `productos` con TTL de 10 min; `@Cacheable` / `@CacheEvict` | 10.1 |
| PA-03 | `ProductoClienteRest`: timeouts de 2 s, dos reintentos, circuit breaker con fallback 503 | 10.2, 11.3 |
| PA-04 | `evento_procesado` con PK por evento; inserción `ON CONFLICT DO NOTHING` en la misma transacción del rechazo | 7.3, 8.3, 9 |
| PA-05 | `RutasGateway`; 8081 y 8082 sin publicar | 1, 14.1 |
| PA-06 | `JwtGlobalFilter` en el gateway; `SeguridadConfig`, `JwtAuthenticationFilter` y `@PreAuthorize` en los servicios | 3.3, 5 |
| PA-07 | `X-Correlation-Id` en filtro de entrada, interceptor de salida, evento y logs | 3.4, 9 |
| PA-08 | springdoc-openapi: `/swagger-ui.html` por servicio y especificación agregada en el gateway; anotaciones `@Tag`, `@Operation`, `@ApiResponse` en los controladores | 14.2 |
| PA-09 | Testcontainers (PostgreSQL y Kafka) en las pruebas `*IT`; reporte JaCoCo en `verify` | 12 |
| PA-10 | Workflow de CI con `mvn verify` y `npm test` (opcional, decisión incluirlo) | 12 |
| PA-11 | Frontend Angular con catálogo, formulario, servicios e interceptor | 13 |

### 15.3 Diagramas (DIA) y verificación (VER)

| Requisito | Dónde está |
|---|---|
| DIA-01 Arquitectura | [arquitectura.html](arquitectura.html) |
| DIA-02 Modelo de datos | [modelo-de-datos.html](modelo-de-datos.html) |
| DIA-03 Secuencia de creación | Diagrama 1 de [diagrama-de-secuencia.html](diagrama-de-secuencia.html) |
| VER-01 | Repositorio en GitHub o GitLab con acceso de lectura para el banco (entrega) |
| VER-02 | Clonar y `docker compose up --build` siguiendo el README (sección 14.1); comprobar `http://localhost:8080/actuator/health` de los servicios y `http://localhost:4200` |
| VER-03 | `mvn verify` en `ms-productos` y `ms-solicitudes`; `npm test` en `frontend` (sección 12) |
| VER-04 | README con los ocho puntos (sección 14.3) |
| VER-05 | Los tres diagramas en `docs/diagramas/` o enlazados desde el README |
| VER-06 | Sin contraseñas ni llaves en el código: `.env.example` y secretos por entorno (secciones 3.3, 14.1) |

---

## 16. Diferencias declaradas, deuda y supuestos

### 16.1 Diferencias mínimas entre este documento y los diagramas

Son las únicas; cada una nace de un detalle que el diagrama abrevia y que la implementación no puede cumplir sin ella.

| Tema | Diagrama | Implementación | Por qué |
|---|---|---|---|
| Firma de `IdempotenciaStore.procesarUnaVez` | `procesarUnaVez(eventoId, accion): boolean` (diagrama 5 de clases) | `procesarUnaVez(UUID eventoId, UUID productoId, Runnable accion)` | La columna `evento_procesado.producto_id` es NOT NULL y el almacén es quien inserta la fila; necesita el id del producto que trae el evento. |
| `productoId` en el consumo | §7.3 llama `evento.productoId()` | El listener pasa `evento.id()` como `eventoId` y como `productoId` | El payload de §9 solo trae un UUID, `id`, que es el id del producto desactivado (`Evento(producto.id(), …)` en ms-productos): `evento_procesado.evento_id` y `producto_id` guardan el mismo valor. Un producto reactivado y desactivado otra vez llevaría el mismo `id` y la idempotencia lo tomaría por repetido; hoy la reactivación no tiene ruta HTTP (deuda 1) y `DELETE` es idempotente. |
| Refresco de la instantánea al revalidar | `Solicitud` no lista el método; el modelo de datos dice «copia lo que el catálogo respondió al crear o al revalidar» | `Solicitud.actualizarInstantanea(ProductoConsultado)` (admite null) | Aprobar revalida contra el catálogo actual; sin este método no hay forma de guardar la respuesta nueva antes de `aprobar()` o `rechazar()`. |
| Retorno de `ProductoCatalogoPort.obtenerProducto` | `: Producto` (diagrama 4 de clases) | `: ProductoConsultado`, anulable si el catálogo responde 404 | En ms-solicitudes no existe la clase `Producto`: lo único que se guarda es la instantánea `ProductoConsultado`. |
| Retorno de `ValidadorSolicitud.validar` | `: Motivo` (diagrama 2 de clases) | `Optional<MotivoRechazo>` | La nota del mismo diagrama y la secuencia 2 fijan `Optional`; vacío = sin motivo. |
| `GET /api/productos/{codigo}` | UC-02 lista Administrador, Cliente y MS Solicitudes | admite también ASESOR | Token relay: al aprobar, el asesor revalida con su token. No abre escrituras. |
| `DELETE /api/productos/{codigo}` sobre un producto ya inactivo | No dibujado | `204` sin publicar evento | La operación es idempotente; el estado no cambia y no hay nada que avisar. |
| Aprobación cuya revalidación devuelve motivo | Nota: «la solicitud pasa a RECHAZADA con ese motivo» | `200 OK` con `RECHAZADA` y el motivo | El estado sí cambió; el 409 queda reservado para «no se tocó nada». |
| Catálogo de códigos de error | Los diagramas muestran `{codigo, mensaje}` y `{mensaje, correlationId}` | `ErrorRespuesta(codigo, mensaje, correlationId)` en todos los errores | Un solo formato; el 503 destaca el `correlationId` porque es su valor principal. |
| Deserialización del evento | El payload no fija tipos | JSON sin cabeceras de tipo; el consumidor tiene su propia clase `EventoProductoDesactivado` | Cada servicio es dueño de sus clases; no hay librería compartida (igual que `Monto` y `Moneda`). |
| Clases propias del gateway | `SeguridadConfig` y `RolUsuario` solo en los servicios; `JwtGlobalFilter` en el gateway | `security/SeguridadConfig` (`JwtDecoder` HS256 y cadena reactiva), `security/RolUsuario` y `web/ErrorRespuesta` propios del gateway | El gateway es reactivo (`ServerHttpSecurity`, no `HttpSecurity`), no comparte librería con los servicios (PA-01) y necesita su decodificador, el enum de roles y el formato de error de §3.2. |
| Correlación en el gateway | `CorrelationIdFilter` (servlet, en los dos servicios) | `CorrelationIdGlobalFilter` (`GlobalFilter`, orden `-200`) en `com.banca.tecnica.gateway.web` | El gateway no tiene servlets: el filtro reactivo lee o genera el `X-Correlation-Id`, lo deja en el MDC, lo reenvía al servicio y lo devuelve en la respuesta. |
| Especificación agregada y «Try it out» | springdoc con la especificación agregada en el gateway; un `/swagger-ui.html` por servicio | `springdoc.swagger-ui.urls` con un documento por servicio en `/docs/<servicio>/v3/api-docs` (rutas con `SetPath=/v3/api-docs`); `OpenApiConfig` en cada servicio con `bearerAuth` y `servers: ["/"]` | Swagger UI del 8080 ofrece los dos documentos en un selector (las nueve rutas); `bearerAuth` pone el botón Authorize y el servidor relativo hace que las llamadas salgan al mismo origen que sirve la página (el 8080 del gateway, o el puerto del servicio en su propio Swagger). No se usó `PreserveHostHeader`: el `ServerHttpRequest` de WebFlux no siempre trae `Host` y el filtro respondía 500. |
| Versión y pruebas del frontend | Angular 17 o superior; `npm test` (sección 12) | Angular 20 LTS (CLI 20.3.43, generado con `ng new`), Karma + Jasmine, `npm test` = `ng test --watch=false --browsers=ChromeHeadless` | Cumple «17 o superior» y es compatible con Node 20 (Dockerfile de F12) y con el Node 22 del entorno de desarrollo; el script `test` corre en una pasada para CI (F14) y `test:watch` queda para desarrollo. |

### 16.2 Deuda declarada

Lo que falta y por qué, heredado de las páginas y añadido por esta especificación:

1. **Ruta HTTP de reactivación (UC-06).** `Producto.reactivar()` existe y `reactivar` está en el diagrama de estados, pero el `ProductoController` publicado solo tiene cinco operaciones. En la entrega, o se añade `POST /api/productos/{codigo}/reactivacion` documentado como añadido a la matriz, o queda solo en dominio y pruebas.
2. **Sin outbox.** La publicación ocurre tras el commit; si Kafka no está disponible en ese instante, el evento se pierde (diagrama 4 de secuencia). La mitigación correcta sería una tabla outbox y un publicador periódico.
3. **Sin topic de descartes (DLT).** El consumidor reintenta y, si no puede, registra el error; la idempotencia hace seguro el reenvío, pero no hay dead-letter.
4. **Sin proveedor de identidad real ni pantalla de login.** Tokens HS256 firmados por un script de desarrollo y pegados en el README.
5. **Sin lista de solicitudes en el frontend.** `SolicitudService.listar` existe en el diagrama 6 de clases; el componente que la usa no está dibujado.
6. **Sin rate limiting ni mTLS dentro de la red.** Los puertos internos no se publican, pero la red del compose es plana.
7. **`evento_procesado` no se purga.** Crece un registro por evento; si el volumen lo pidiera, se añadiría retención por `procesado_en`.
8. **El documento del cliente no se normaliza.** Se guarda y se compara tal cual (declarado en el modelo de datos).
9. **Sin CI obligatorio.** PA-10 es opcional; el workflow es un extra.
10. **Pruebas de interfaz no incluidas.** Angular se prueba con `npm test` sobre servicios y componentes básicos; no hay pruebas end-to-end en navegador.
11. **`domain` no es 100 % libre de Spring.** `domain.model` (agregado y objetos de valor) no importa Spring ni JPA, pero `domain.port` usa `Page` y `Pageable` de Spring Data porque la firma publicada es `listar(filtro, pagina): Page<Producto>` (§4.1, diagrama 3), y `domain.exception` usa `HttpStatus` porque `ErrorDeNegocio` publica el estado (§3.2). Purificarlo del todo exigiría un `Pagina<T>` y un enumerado de estado propios y cambiar §3.5 y §4.1; no compensa para esta entrega.

### 16.3 Supuestos heredados del análisis

Los supuestos de cada página siguen vigentes y no se repiten aquí: los del diagrama de clases (sección «decisiones»), los del diagrama de secuencia (sin outbox, reintentos del productor), los del diagrama de estados (valores del circuito; `reactivar()` en dominio), los del modelo de datos (longitudes de `varchar`, PostgreSQL, Flyway, ausencia de claves foráneas) y los de arquitectura (puertos, JWT HS256 de desarrollo, token relay).

---

## 17. Apéndice: nombres publicados

Índice rápido de todo lo que el código debe llamarse así.

**Clases de dominio y aplicación (diagramas 1, 2, 3 y 4 de clases)**

- ms-productos: `Producto`, `CodigoProducto`, `TasaInteres`, `Monto`, `TipoProducto`, `Moneda`, `EstadoProducto`, `ProductoController`, `GestionProductosUseCase`, `GestionProductosServicio`, `ProductoRepository`, `ProductoEventoPublisher`, `ProductoJpaAdapter`, `ProductoJpaRepository`, `ProductoMapper`, `ProductoEntity`, `KafkaEventoPublisher`, `KafkaTopicoConfig`, `EventoJsonSerializer`, `Evento`.
- ms-solicitudes: `Solicitud`, `DocumentoCliente`, `Monto`, `ProductoConsultado`, `ValidadorSolicitud`, `EstadoSolicitud`, `MotivoRechazo`, `Moneda`, `CodigoProducto`, `TasaInteres`, `SolicitudController`, `ProductoDesactivadoListener`, `GestionSolicitudesUseCase`, `GestionSolicitudesServicio`, `SolicitudRepository`, `ProductoCatalogoPort`, `SolicitudJpaAdapter`, `SolicitudJpaRepository`, `SolicitudMapper`, `SolicitudEntity`, `ProductoClienteRest`.

**Transversales (diagrama 5 de clases)**

`SeguridadConfig`, `JwtAuthenticationFilter`, `RolUsuario`, `CorrelationIdFilter` (`HEADER = "X-Correlation-Id"`), `CorrelationIdInterceptor`, `CacheConfig` (`ttl` de 10 min), `ResilienciaConfig`, `RutasGateway`, `IdempotenciaStore`, `EventoProcesado`, `JwtGlobalFilter`.

**Frontend (diagrama 6 de clases)**

`CatalogoComponent`, `SolicitudFormComponent`, `ProductoService`, `SolicitudService`, `AuthInterceptor`, `FiltroCatalogo`.

**Tablas, columnas y restricciones (modelo de datos)**

- `producto`(`id`, `codigo`, `nombre`, `tipo`, `descripcion`, `tasa_anual`, `monto_minimo`, `moneda`, `estado`, `creado_en`, `actualizado_en`, `version`): `producto_pkey`, `uq_producto_codigo`, `ck_producto_tasa`, `ck_producto_monto`, `ck_producto_usd`, `ck_producto_tipo`, `ck_producto_moneda`, `ck_producto_estado`.
- `solicitud`(`id`, `documento`, `codigo_producto`, `monto_inicial`, `moneda`, `estado`, `motivo_rechazo`, `producto_nombre`, `producto_moneda`, `producto_monto_minimo`, `producto_tasa_anual`, `producto_activo`, `creado_en`, `actualizado_en`, `version`): `solicitud_pkey`, `ux_solicitud_pendiente`, `ix_solicitud_documento`, `ix_solicitud_producto`, `ck_solicitud_motivo`, `ck_solicitud_instantanea`, `ck_solicitud_sin_producto`, `ck_solicitud_estado`, `ck_solicitud_moneda`.
- `evento_procesado`(`evento_id`, `producto_id`, `procesado_en`): `evento_procesado_pkey`.

**Endpoints**

`POST /api/productos`, `GET /api/productos/{codigo}`, `GET /api/productos`, `PUT /api/productos/{codigo}`, `DELETE /api/productos/{codigo}`, `POST /api/solicitudes`, `POST /api/solicitudes/{id}/aprobacion`, `GET /api/solicitudes/{id}`, `GET /api/solicitudes?documento=…`.

**Infraestructura**

Contenedores `frontend`, `api-gateway`, `ms-productos`, `ms-solicitudes`, `db-productos`, `db-solicitudes`, `kafka`; bases `ms_productos` y `ms_solicitudes`; topic `productos.eventos`; configuraciones `productos` (caché) y `catalogo` (circuit breaker y reintentos); cabeceras `Authorization` y `X-Correlation-Id`; variables `JWT_SECRET`, `JWT_ISSUER`, `POSTGRES_USER`, `POSTGRES_PASSWORD`.




