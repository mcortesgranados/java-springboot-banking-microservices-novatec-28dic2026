# Prueba técnica · Líder Técnico Java

Solución de la prueba técnica: dos microservicios (catálogo de productos y solicitudes de apertura) en Java 17 y Spring Boot 3.5, cada uno con su base de datos, comunicados por REST y por eventos con Kafka, detrás de un API Gateway, con un frontend en Angular y todo levantado con `docker compose up`.

## Documentación

| Documento | Dónde |
|---|---|
| Repositorio en GitHub | <https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026> |
| Enunciado original | [docs/Prueba técnica Líder Técnico Java.pdf](docs/Prueba%20t%C3%A9cnica%20L%C3%ADder%20T%C3%A9cnico%20Java.pdf) |
| Sitio publicado (índice de todo) | <https://mcortesgranados.github.io/java-springboot-banking-microservices-novatec-28dic2026/> |
| Análisis y diseño UML | [casos de uso](docs/casos-de-uso.html) · [clases](docs/diagrama-de-clases.html) · [secuencia](docs/diagrama-de-secuencia.html) · [estados](docs/diagrama-de-estados.html) · [modelo de datos](docs/modelo-de-datos.html) · [arquitectura](docs/arquitectura.html) · [despliegue](docs/despliegue.html) |
| Especificación de implementación | [docs/especificacion-implementacion.md](docs/especificacion-implementacion.md) |
| Plan de implementación y bitácora | [docs/plan-implementacion.html](docs/plan-implementacion.html) |
| Verificación de la entrega (VER-01 a VER-06) | [docs/verificacion.html](docs/verificacion.html) |
| Diagramas como imagen SVG | [docs/diagramas/](docs/diagramas/) |

---

## 1. La solución y las decisiones (RD-01)

### 1.1 Componentes

| Componente | Tecnología | Expuesto | Qué hace |
|---|---|---|---|
| `ms-productos` | Java 17, Spring Boot 3.5.16, PostgreSQL 16, Flyway, Kafka | no (8081 interno) | Dueño del catálogo: registrar, consultar, listar, actualizar y desactivar productos. Valida RN-01 a RN-04 y publica el evento de desactivación. |
| `ms-solicitudes` | Java 17, Spring Boot 3.5.16, PostgreSQL 16, Flyway, Kafka | no (8082 interno) | Crea solicitudes (PENDIENTE o RECHAZADA con motivo), las aprueba, las consulta y consume el evento de producto desactivado. |
| `api-gateway` | Spring Cloud Gateway (WebFlux) | **8080** | Entrada única: enruta `/api/productos/**` y `/api/solicitudes/**`, valida el JWT y el rol, propaga el id de correlación y publica la documentación agregada. |
| `frontend` | Angular 20.3, nginx 1.27 | **4200** | Catálogo con filtros y formulario de solicitud de apertura. nginx sirve la SPA y hace de proxy de `/api/**` hacia el gateway. |
| `db-productos`, `db-solicitudes` | PostgreSQL 16 | no (5432 interno) | Una base por servicio, cada una con sus migraciones Flyway. |
| `kafka` | Apache Kafka 3.9 (KRaft, sin ZooKeeper) | no (9092 interno) | Topic `productos.eventos`, una partición. |

### 1.2 El camino de una solicitud

1. El navegador (4200) llama a `/api/solicitudes`; nginx lo reenvía al gateway (8080).
2. El gateway valida la firma, el emisor y la vigencia del JWT y comprueba que el rol pueda usar ese método; si la petición no trae `X-Correlation-Id`, lo genera y lo reenvía.
3. `ms-solicitudes` vuelve a exigir el rol con `@PreAuthorize` (doble capa), comprueba que el cliente no tenga ya una PENDIENTE de ese producto (RN-05) y consulta el catálogo por REST: `GET /api/productos/{codigo}`, con timeout de 2 s, reintentos y circuit breaker (Resilience4j).
4. Con la respuesta, `ValidadorSolicitud` aplica las reglas en orden fijo: existe → activo → moneda → monto. Si hay motivo, la solicitud se guarda RECHAZADA con ese motivo; si no, PENDIENTE. Las dos responden **201** con el recurso creado.
5. Si el catálogo no responde a tiempo o el circuito está abierto, la respuesta es **503** con el `correlationId` y **no se guarda nada**: el cliente reintenta sin perder lo escrito.
6. Al aprobar, la solicitud tiene que estar PENDIENTE y se revalida el producto contra el catálogo: si ya no cumple, queda RECHAZADA con el motivo nuevo; si cumple, APROBADA.
7. Al desactivar un producto, `ms-productos` publica en `productos.eventos` (clave = código del producto). `ms-solicitudes` lo consume, registra el `evento_id` en `evento_procesado` dentro de la misma transacción y pasa a RECHAZADA las PENDIENTE de ese código con motivo `PRODUCTO_DESACTIVADO`. Un reenvío del mismo evento no cambia nada.

### 1.3 Decisiones, con la alternativa que descarté

| Decisión | Alternativa descartada | Por qué |
|---|---|---|
| **Kafka** (KRaft, un broker, topic `productos.eventos` de una partición) | RabbitMQ | RT-03 pide uno de los dos. Kafka conserva el evento, permite releerlo y ordena por clave (el código del producto); con una partición el orden es total y el consumidor es más simple. RabbitMQ se opera más fácil, pero pierde la retención y el orden por clave. La idempotencia del consumidor hace que cualquiera de los dos sea seguro. |
| **Una base por servicio** (dos PostgreSQL, cada uno con sus migraciones Flyway) | Un esquema compartido | RT-02 lo exige y evita acoplar migraciones: cada servicio despliega y evoluciona su esquema. El precio es que no hay consultas cruzadas; se paga con la instantánea del producto. |
| **REST síncrono con `RestClient`** | `WebClient` o OpenFeign | Los dos servicios son MVC (servlet); `RestClient` es el cliente bloqueante oficial de Spring 6, sin dependencias extra. `WebClient` sería reactivo dentro de un MVC y OpenFeign añadiría otra librería para lo mismo. |
| **Índice único parcial** `ux_solicitud_pendiente`: `(documento, codigo_producto) WHERE estado = 'PENDIENTE'` | Comprobarlo solo en el servicio | Con dos peticiones simultáneas la comprobación previa pierde; la base de datos es la última línea de defensa de RN-05. El servicio lo comprueba antes para dar un 409 claro sin llamar al catálogo. |
| **JWT HS256 emitido por `dev/tokens.sh`** | Un proveedor OIDC (Keycloak) | La prueba no incluye identidad real (PA-06 pide Spring Security + JWT). Un emisor de desarrollo con `openssl` deja el token reproducible y sin levantar otro contenedor; el día que haya IdP solo cambia el `JwtDecoder`. |
| **Instantánea `ProductoConsultado` dentro de la solicitud** | Guardar solo el código y consultar el catálogo al leer | Leer una solicitud no depende del otro servicio y lo que se le prometió al cliente no cambia si el catálogo cambia después. |
| **Revalidar el producto al aprobar** | Confiar en la validación de la creación | Evita aprobar una solicitud cuyo producto se desactivó y cuyo evento llegó tarde. Cuesta una llamada REST y es la lectura literal de COM-03. |
| **Gateway como entrada única + validación en cada servicio** | Validar solo en el gateway | El gateway no es la única puerta posible (dentro de la red los servicios se ven); `@PreAuthorize` en el controlador es la segunda capa y no cuesta nada. |
| **Caché Caffeine de 10 minutos con `@CacheEvict(allEntries = true)`** | Redis, o invalidar por clave | El catálogo es pequeño y las lecturas son por código; vaciar todo en cada escritura es correcto y no deja datos viejos. Redis sería otro contenedor para el mismo resultado. |
| **Arquitectura hexagonal** (puertos y adaptadores) | Capas en tres carpetas | PA-01: el dominio y la aplicación dependen de interfaces; JPA, Kafka, HTTP y resiliencia quedan en los adaptadores. Cambiar de broker es escribir un adaptador. |

### 1.4 Lo que no está (deuda declarada)

Está en detalle en la [especificación §16.2](docs/especificacion-implementacion.md). En corto: no hay ruta HTTP para reactivar un producto (UC-06 está en dominio y pruebas), no hay outbox (el evento se publica tras el commit), no hay dead-letter topic, no hay proveedor de identidad real ni pantalla de login, el documento del cliente no se normaliza y el frontend no lista solicitudes. Nada de eso impide el flujo que pide el enunciado.

---

## 2. Requisitos previos (RD-02)

- **Docker** con **Compose v2** (`docker compose version`). Con Docker Desktop basta; en Linux, Docker Engine y el plugin `compose`.
- **Puertos libres**: 8080 (gateway) y 4200 (frontend). Los demás no se publican.
- Para levantar todo no hace falta Java ni Node: las imágenes compilan el código.
- Solo para trabajar fuera de Docker: **JDK 17**, **Maven 3.9**, **Node 20 o superior** (el frontend es Angular 20 LTS), **Git** y Docker para las pruebas de integración.
- Para emitir tokens de prueba: **bash** con **openssl** (en Windows, Git Bash).

---

## 3. Instalación desde el repositorio (RD-03)

```bash
git clone https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026.git
cd java-springboot-banking-microservices-novatec-28dic2026

cp .env.example .env
# Editar .env: POSTGRES_USER, POSTGRES_PASSWORD y JWT_SECRET (mínimo 32 caracteres) y JWT_ISSUER.
# Ninguna clave vive en el código (ENT-04); el .env no se versiona.

docker compose up --build -d
docker compose ps
```

La primera vez compila las tres imágenes Java y la del frontend; después arranca en segundos. `docker compose ps` tiene que mostrar los siete servicios en marcha y los cinco que tienen healthcheck (`db-productos`, `db-solicitudes`, `kafka`, `ms-productos` y `ms-solicitudes`) en `healthy`.

Comprobación rápida:

```bash
curl -s http://localhost:8080/actuator/health
```

Para parar: `docker compose down`. Para empezar de cero (se borran las bases): `docker compose down -v`.

Si el 8080 o el 4200 ya están ocupados en tu máquina, cambia el puerto publicado en `docker-compose.yml` (por ejemplo `18080:8080`) y usa esa dirección en el resto de los ejemplos.

---

## 4. Direcciones, puertos y usuarios de prueba (RD-04)

### 4.1 Direcciones

| URL | Qué es |
|---|---|
| <http://localhost:4200> | Frontend Angular: catálogo con filtros y formulario de solicitud de apertura. |
| <http://localhost:4200/api/…> | La misma API a través de nginx (mismo origen que la SPA). |
| <http://localhost:8080/api/productos> | Catálogo, a través del gateway. |
| <http://localhost:8080/api/solicitudes> | Solicitudes, a través del gateway. |
| <http://localhost:8080/swagger-ui.html> | Swagger UI con los dos documentos en un selector (las nueve rutas). Botón **Authorize** para pegar el token. |
| <http://localhost:8080/docs/productos/v3/api-docs> | Especificación OpenAPI de productos (sin token). |
| <http://localhost:8080/docs/solicitudes/v3/api-docs> | Especificación OpenAPI de solicitudes (sin token). |
| <http://localhost:8080/actuator/health> | Estado del gateway. |

Dentro de la red del compose: `ms-productos:8081`, `ms-solicitudes:8082`, `db-productos:5432` (base `ms_productos`), `db-solicitudes:5432` (base `ms_solicitudes`) y `kafka:9092`.

### 4.2 Usuarios de prueba y token

No hay pantalla de login: los tokens los firma `dev/tokens.sh` con el `JWT_SECRET` del `.env`. El subject del token es el usuario; para el rol `CLIENTE` es el número de documento, porque la API lo compara con el documento de la solicitud.

| Rol | Subject | Cómo se emite |
|---|---|---|
| `ADMINISTRADOR` | `usuario-admin` | `bash dev/tokens.sh usuario-admin ADMINISTRADOR` |
| `ASESOR` | `usuario-asesor` | `bash dev/tokens.sh usuario-asesor ASESOR` |
| `CLIENTE` | `1032456789` (documento) | `bash dev/tokens.sh 1032456789 CLIENTE` |

```bash
export TOKEN_ADMIN="$(bash dev/tokens.sh usuario-admin ADMINISTRADOR)"
export TOKEN_ASESOR="$(bash dev/tokens.sh usuario-asesor ASESOR)"
export TOKEN_CLIENTE="$(bash dev/tokens.sh 1032456789 CLIENTE)"
```

El token dura 600 segundos (`TOKEN_VIGENCIA_S` lo cambia). Cuando caduque, se vuelve a emitir con el mismo comando. El script lee `JWT_SECRET` y `JWT_ISSUER` del entorno o del `.env` (o del archivo que diga `ENV_FILE`).

### 4.3 Quién puede hacer qué

| Operación | ADMINISTRADOR | ASESOR | CLIENTE | Anónimo |
|---|:---:|:---:|:---:|:---:|
| `POST /api/productos` | sí | 403 | 403 | 401 |
| `GET /api/productos/{codigo}` | sí | sí | sí | 401 |
| `GET /api/productos` (listado) | sí | 403 | sí (solo activos) | 401 |
| `PUT /api/productos/{codigo}` | sí | 403 | 403 | 401 |
| `DELETE /api/productos/{codigo}` | sí | 403 | 403 | 401 |
| `POST /api/solicitudes` | 403 | 403 | sí | 401 |
| `POST /api/solicitudes/{id}/aprobacion` | 403 | sí | 403 | 401 |
| `GET /api/solicitudes/{id}` | 403 | sí | solo las suyas | 401 |
| `GET /api/solicitudes?documento=…` | 403 | sí | solo su documento | 401 |

Las dos capas repiten la misma matriz: el gateway responde 401/403 antes de enrutar y el servicio lo vuelve a exigir.

### 4.4 Usar el frontend (http://localhost:4200)

La SPA no tiene pantalla de login (decisión de la entrega, especificación §13): guarda el JWT en `sessionStorage` con la clave `token` y el interceptor lo añade a cada llamada. Si se abre `/catalogo` sin token, el gateway responde 401 `NO_AUTENTICADO` y la pantalla muestra «El token es obligatorio o no es válido. (correlationId: …)»; es lo esperado, no un fallo.

1. Emitir un token con el rol con el que se quiere entrar. La pantalla del catálogo llama a `GET /api/productos` (listado): funciona con `CLIENTE` (solo productos activos; es también el único rol que puede enviar el formulario de solicitud) y con `ADMINISTRADOR` (todos, también los INACTIVOS). Con `ASESOR` el listado responde 403 `SIN_PERMISO` (el asesor aprueba por API o Swagger, no navega el catálogo). En Git Bash, `| clip` deja el token en el portapapeles:

   ```bash
   TOKEN_VIGENCIA_S=3600 bash dev/tokens.sh 1032456789 CLIENTE | clip
   # otras opciones: usuario-admin ADMINISTRADOR
   ```

   Si `clip` no está disponible, copiar a mano la salida del script (una sola línea).

2. Con `http://localhost:4200` abierto, abrir la consola del navegador (F12 → Console), pegar el token entre las comillas y recargar:

   ```js
   sessionStorage.setItem('token', '<pegar aquí el token>'); location.reload();
   ```

3. El token vive en `sessionStorage`: al cerrar la pestaña se borra y, cuando caduca (600 s por omisión), hay que repetir el paso 1. Para cerrar sesión: `sessionStorage.removeItem('token')`.

Para ver el catálogo con contenido: `bash dev/demo-datos.sh` (sección 6) deja cinco productos y siete solicitudes de demostración.

---

## 5. Pruebas automáticas (RD-05)

```bash
# ms-productos: 30 unitarias; con verify, 15 de integración (Testcontainers) y JaCoCo
cd ms-productos
mvn -B test
mvn -B verify

# ms-solicitudes: 53 unitarias; con verify, 18 de integración y JaCoCo
cd ../ms-solicitudes
mvn -B test
mvn -B verify

# api-gateway: 57 unitarias
cd ../api-gateway
mvn -B test

# frontend: 42 pruebas (Karma + Jasmine sobre ChromeHeadless)
cd ../frontend
npm ci
npm test
```

- Las `*Test` no levantan Spring: prueban el agregado, el validador y el servicio con dobles de los puertos (JUnit 5, Mockito, AssertJ). Las `*IT` usan Testcontainers con PostgreSQL 16 y Kafka reales, y se ejecutan en la fase `verify` (failsafe). **Las `*IT` necesitan el daemon de Docker**: sin él, `mvn verify` falla en `integration-test`.
- Cobertura (JaCoCo, se genera en `verify`): `ms-productos/target/site/jacoco/index.html` (89,1 % de líneas) y `ms-solicitudes/target/site/jacoco/index.html` (87,9 % de líneas). Sin umbral que rompa el build.
- Una prueba de integración suelta: `mvn -o -B test -Dtest=ProductoJpaAdapterIT`.
- **Pipeline** (PA-10, opcional): `.github/workflows/ci.yml` corre en cada push y pull request, con una matriz para `ms-productos`, `ms-solicitudes` y `api-gateway` (`mvn -B verify`, con el Docker del runner para los Testcontainers, y el reporte de JaCoCo como artefacto) y un trabajo para `frontend` (`npm ci` y `npm test`).
- Prueba de humo del compose, con los contenedores arriba: `bash dev/humo-compose.sh` recorre el flujo completo (alta de productos, solicitud, aprobación, desactivación y rechazo por evento). Necesita bash, curl y openssl.

---

## 6. Ejemplos de uso de la API (RD-06)

La colección está en [`postman/banco-tecnica.postman_collection.json`](postman/banco-tecnica.postman_collection.json): importarla en Postman, poner `baseUrl` (`http://localhost:8080`) y `token`, y correrla de arriba abajo. Los mismos pasos, con `curl`:

```bash
# 1) Crear un producto (ADMINISTRADOR) -> 201
curl -s -X POST http://localhost:8080/api/productos \
  -H "Authorization: Bearer $TOKEN_ADMIN" -H "Content-Type: application/json" \
  -d '{"codigo":"AHO-01","nombre":"Cuenta de ahorros","tipo":"CUENTA_AHORROS",
       "descripcion":"Cuenta de ahorros para clientes de persona natural",
       "tasaAnual":4.5,"montoMinimo":50000,"moneda":"COP","estado":"ACTIVO"}'

# 2) Consultar por código (cualquier rol) -> 200
curl -s http://localhost:8080/api/productos/AHO-01 -H "Authorization: Bearer $TOKEN_CLIENTE"

# 3) Listar con filtros y paginación -> 200 (contenido, pagina, tamano, totalElementos, totalPaginas)
curl -s "http://localhost:8080/api/productos?tipo=CUENTA_AHORROS&estado=ACTIVO&tasaMin=1&tasaMax=10&page=0&size=20" \
  -H "Authorization: Bearer $TOKEN_ADMIN"

# 4) Actualizar (ADMINISTRADOR) -> 200; el código no cambia y la versión tiene que ser la actual
curl -s -X PUT http://localhost:8080/api/productos/AHO-01 \
  -H "Authorization: Bearer $TOKEN_ADMIN" -H "Content-Type: application/json" \
  -d '{"nombre":"Cuenta de ahorros","descripcion":"Cuenta de ahorros con tasa preferencial",
       "tasaAnual":5.25,"montoMinimo":50000,"moneda":"COP","version":0}'

# 5) Crear una solicitud (CLIENTE, documento = subject del token) -> 201 PENDIENTE
curl -s -X POST http://localhost:8080/api/solicitudes \
  -H "Authorization: Bearer $TOKEN_CLIENTE" -H "Content-Type: application/json" \
  -d '{"documento":"1032456789","codigoProducto":"AHO-01","montoInicial":100000,"moneda":"COP"}'

# 6) Aprobar (ASESOR) -> 200 APROBADA
curl -s -X POST http://localhost:8080/api/solicitudes/$ID_SOLICITUD/aprobacion \
  -H "Authorization: Bearer $TOKEN_ASESOR"

# 7) Consultar y listar por cliente
curl -s http://localhost:8080/api/solicitudes/$ID_SOLICITUD -H "Authorization: Bearer $TOKEN_ASESOR"
curl -s "http://localhost:8080/api/solicitudes?documento=1032456789&page=0&size=20" \
  -H "Authorization: Bearer $TOKEN_ASESOR"

# 8) Desactivar el producto (ADMINISTRADOR) -> 204; el evento rechaza las PENDIENTE de ese código
curl -s -X DELETE http://localhost:8080/api/productos/AHO-01 -H "Authorization: Bearer $TOKEN_ADMIN"
```

Errores: todos tienen la forma `{"codigo":"…","mensaje":"…","correlationId":"…"}`. Los que conviene provocar una vez:

| Caso | Respuesta |
|---|---|
| Sin token o token caducado | 401 `NO_AUTENTICADO` |
| Token de CLIENTE en `POST /api/productos` | 403 `SIN_PERMISO` |
| Producto o solicitud que no existe | 404 `PRODUCTO_NO_ENCONTRADO` o `SOLICITUD_NO_ENCONTRADA` |
| Producto con el mismo código | 409 `CODIGO_DUPLICADO` |
| `PUT` con una `version` vieja | 409 `VERSION_DESACTUALIZADA` |
| `PUT` sobre un producto INACTIVO (RN-04) | 409 `PRODUCTO_INACTIVO` |
| Tasa fuera de 0–100, moneda USD en cuenta corriente, monto negativo | 400 `DATOS_INVALIDOS` |
| Solicitud con USD en un producto en COP | 201 con estado `RECHAZADA` y motivo `MONEDA_NO_COINCIDE` |
| Segunda PENDIENTE del mismo producto y documento (RN-05) | 409 `SOLICITUD_PENDIENTE_DUPLICADA` |
| Aprobar una solicitud que ya no está PENDIENTE | 409 `SOLICITUD_NO_PENDIENTE` |
| Catálogo caído al crear o al aprobar (COM-03) | 503 `CATALOGO_NO_DISPONIBLE` con `correlationId` |

Para dejar el sistema con datos de demostración (un producto de cada tipo y solicitudes en los tres estados), con los contenedores arriba: `bash dev/demo-datos.sh` crea por la API, con los tokens de `dev/tokens.sh`, los productos `DEMO-AHO`, `DEMO-COR`, `DEMO-CDT`, `DEMO-TC` y `DEMO-CRE` y cuatro solicitudes (1032456789 · `DEMO-AHO` 100.000 COP → PENDIENTE; 1032456790 · `DEMO-COR` 500.000 COP → APROBADA por el asesor; 1032456791 · `DEMO-CDT` 100 USD → RECHAZADA con `MONTO_INSUFICIENTE`; 1032456790 · `DEMO-CDT` 2.000 USD → PENDIENTE); al final relista las solicitudes por documento y resume (2 PENDIENTE · 1 APROBADA · 1 RECHAZADA). Acepta la URL base por argumento (`bash dev/demo-datos.sh http://localhost:18080`) o por `URL_BASE`. Sobre los mismos datos se puede repetir, pero crearía otra APROBADA y otra RECHAZADA por monto; para empezar limpio, `docker compose down -v`.

---

## 7. Puntos adicionales implementados (RD-07)

| Punto | Cómo está hecho | Dónde verlo |
|---|---|---|
| PA-01 | Arquitectura hexagonal en los dos microservicios: dominio con objetos de valor y agregados, puertos de entrada y salida, adaptadores REST, JPA, Kafka y resiliencia. | [clases](docs/diagrama-de-clases.html) · [especificación §2 y §4](docs/especificacion-implementacion.md) |
| PA-02 | Caché Caffeine de 10 minutos con `@Cacheable` en las lecturas y `@CacheEvict(allEntries = true)` en cada escritura. | `CacheConfig`, `GestionProductosServicio` · [especificación §10](docs/especificacion-implementacion.md) |
| PA-03 | Resilience4j en la llamada al catálogo: timeout de 2 s, reintentos y circuit breaker; el fallback responde 503 con el id de correlación. | `ProductoClienteRest`, `ResilienciaConfig` |
| PA-04 | Consumidor idempotente: `evento_procesado` con `evento_id` como clave primaria, escrito en la misma transacción que el rechazo. | `IdempotenciaStore`, `ProductoDesactivadoListener`, `ProductoDesactivadoListenerIT` |
| PA-05 | Spring Cloud Gateway como entrada única; los puertos internos no se publican y nginx solo conoce el gateway. | `api-gateway`, `docker-compose.yml`, `frontend/nginx.conf` |
| PA-06 | Spring Security con JWT HS256: `ADMINISTRADOR` gestiona productos, `ASESOR` aprueba, `CLIENTE` crea y consulta lo suyo; el gateway y cada servicio aplican la matriz. | `SeguridadConfig`, `JwtAuthenticationFilter`, `JwtGlobalFilter` |
| PA-07 | `X-Correlation-Id`: el gateway lo genera si falta, los servicios lo ponen en el MDC (patrón de log), y viaja en la llamada REST y en las cabeceras del evento. | `CorrelationIdFilter`, `CorrelationIdInterceptor`, `CorrelationIdGlobalFilter` |
| PA-08 | springdoc en los tres módulos: Swagger UI por servicio y agregada en el gateway, con `bearerAuth` para pegar el token. | `/swagger-ui.html`, `/docs/…/v3/api-docs` |
| PA-09 | Testcontainers (PostgreSQL 16 y Kafka) en las pruebas de integración y JaCoCo en `verify` con el reporte en `target/site/jacoco`. | §5 de este README · [especificación §12](docs/especificacion-implementacion.md) |
| PA-10 | Workflow de GitHub Actions con matriz de servicios y pruebas del frontend. | `.github/workflows/ci.yml` |
| PA-11 | Angular 20: catálogo con filtros, formulario de solicitud con el motivo del rechazo, interceptor que añade el token y la correlación. | `frontend/` · [clases, diagrama 6](docs/diagrama-de-clases.html) |

---

## 8. Supuestos, deuda y qué mejoraría (RD-08)

### 8.1 Supuestos

Los de cada diagrama están declarados en su página y los de la especificación en su §16. Los que más pesan:

- **UC-06 (reactivar producto)** no está listado en el enunciado, pero RN-04 lo exige («no se puede actualizar hasta que se reactive»). Existe `Producto.reactivar()` en dominio y en pruebas; la ruta HTTP quedó como deuda.
- **Un intento duplicado de RN-05** responde 409 y no crea registro: una rechazada extra solo ensuciaría la base. La regla se defiende además con un índice único parcial.
- **El motivo de rechazo es un enum** (`PRODUCTO_NO_EXISTE`, `PRODUCTO_INACTIVO`, `MONEDA_NO_COINCIDE`, `MONTO_INSUFICIENTE`, `PRODUCTO_DESACTIVADO`), no texto libre, y se evalúa en orden fijo.
- **Aprobar revalida el catálogo**; si la revalidación falla, la solicitud pasa a RECHAZADA con ese motivo y la respuesta es 200 (el estado sí cambió), no 409.
- **La moneda no se infiere**: la solicitud trae la suya y se compara con la del producto.
- **El documento del cliente no se normaliza** (se guarda y se compara tal cual); el token de un CLIENTE usa el documento como subject.
- **Cada microservicio tiene su propio `Monto` y su propia `Moneda`**: no hay librería compartida, igual que no la hay para el evento.
- **Los datos de prueba se crean por API**; no hay semilla en las migraciones, para que el flujo se vea completo en la colección.

### 8.2 Qué mejoraría con más tiempo

1. **Outbox** para el evento: hoy se publica después del commit y, si Kafka no está en ese instante, el evento se pierde; el consumidor es idempotente, pero no alcanza para eso.
2. **Dead-letter topic** y reintentos con espera en el consumidor.
3. **Ruta HTTP de reactivación** (`POST /api/productos/{codigo}/reactivacion`) y su fila en la matriz de roles.
4. **Identidad real** (OIDC) y pantalla de login en lugar de `dev/tokens.sh`.
5. **Lista de solicitudes en el frontend** (el servicio ya existe).
6. **Pruebas de contrato** entre solicitudes y productos, y pruebas end-to-end con navegador.
7. **Purga de `evento_procesado`** por retención, si el volumen lo pidiera.
8. **Rate limiting** en el gateway y mTLS dentro de la red.
9. **Dominio 100 % libre de Spring**: hoy `domain.port` usa `Page`/`Pageable` y `domain.exception` usa `HttpStatus` (está explicado en §16.2).

### 8.3 Diagramas

Los diagramas están en las páginas enlazadas arriba y, como imagen, en [`docs/diagramas/`](docs/diagramas/) (26 figuras en SVG, con su índice en [`docs/diagramas/README.md`](docs/diagramas/README.md)):

- **DIA-01 Arquitectura** — [página](docs/arquitectura.html) · [SVG](docs/diagramas/arquitectura.svg)
- **DIA-02 Modelo de datos** — [página](docs/modelo-de-datos.html) · [SVG](docs/diagramas/modelo-de-datos.svg)
- **DIA-03 Secuencia de creación de una solicitud** — [página](docs/diagrama-de-secuencia.html) · [SVG](docs/diagramas/diagrama-de-secuencia.svg)
- **Estados** de producto y de solicitud — [página](docs/diagrama-de-estados.html) · [SVG](docs/diagramas/diagrama-de-estados.svg)
- **Despliegue** — [página](docs/despliegue.html) · [SVG](docs/diagramas/despliegue.svg)
- **Casos de uso y clases** — [casos de uso](docs/casos-de-uso.html) · [clases](docs/diagrama-de-clases.html) · SVG en la misma carpeta

---

## Estructura del repositorio

```
ms-productos/        microservicio de catálogo (Java 17, Spring Boot 3.5, PostgreSQL, Kafka)
ms-solicitudes/      microservicio de solicitudes (Java 17, Spring Boot 3.5, PostgreSQL, Kafka)
api-gateway/         Spring Cloud Gateway: rutas, JWT, correlación, Swagger agregado
frontend/            Angular 20 + nginx
dev/                 tokens.sh (token de prueba), humo-compose.sh (prueba de humo) y demo-datos.sh (datos de demostración)
postman/             colección de Postman
docs/                enunciado, análisis UML, especificación, plan y diagramas (GitHub Pages)
AI CONTEXT/          contexto de trabajo y generadores de las páginas
docker-compose.yml   los siete servicios
.env.example         variables de entorno (copiar a .env)
```
