# -*- coding: utf-8 -*-
"""Detalle técnico y avance por tarea del plan.

Se importa desde plan_data.py. Cada clave es el id de la tarea (F0-T1 … F16-T5):

  - DETALLE: texto técnico de la columna «Detalle técnico» (mínimo 300 caracteres
    por tarea, sin emojis, en español). Admite el mismo marcado mínimo que
    plan_data.py (<code>, <strong>), pero se escribe en texto plano para que la
    columna no se estire. No usar los caracteres | < > sueltos.
  - AVANCE: porcentaje manual por tarea. Si una tarea no está aquí, su avance se
    deriva del estado: hecho = 100, en curso = 50, pendiente = 0. Para registrar
    un avance parcial distinto (por ejemplo 30 % de una tarea en curso) se añade
    la tarea a este diccionario y se regenera.
"""

DETALLE = {
    # ------------------------------------------------------------------ F0
    'F0-T1': 'El tablero, las fases, la trazabilidad y la bitácora se generan desde plan_data.py con build_plan.py, '
             'que escribe a la vez el HTML y el Markdown; los dos formatos no pueden divergir. La página reutiliza el '
             'bloque de estilos de index.html mediante page.page() y añade su propio CSS (barras, chips, cajas de fase) '
             'por el parámetro extra_css. check.py valida anclas, enlaces y número de SVG; el commit y el push publican '
             'en GitHub Pages en cerca de un minuto.',
    'F0-T2': 'Se crean las carpetas api-gateway, ms-productos, ms-solicitudes, frontend, postman y docs/diagramas, con '
             'los paquetes base com.banca.tecnica.productos, com.banca.tecnica.solicitudes y com.banca.tecnica.gateway. '
             'El .gitignore deja fuera target/, build/, node_modules/, dist/, .env, .idea y *.iml. Git no versiona '
             'carpetas vacías: cada hoja lleva su primer archivo real o un .gitkeep hasta que lleguen los pom.xml de F0-T3.',
    'F0-T3': 'Cada módulo es un proyecto Maven independiente con spring-boot-starter-parent 3.5.16 y java.version 17: '
             'ms-productos y ms-solicitudes usan web, data-jpa, validation, security, oauth2-resource-server, actuator, '
             'cache, caffeine, spring-kafka, postgresql en runtime, flyway-core, flyway-database-postgresql y springdoc '
             '2.8.13; ms-solicitudes añade resilience4j-spring-boot3 2.4.0; el gateway importa el BOM Spring Cloud 2025.0.3 '
             'y usa spring-cloud-starter-gateway 4.3.5, oauth2-resource-server, actuator y springdoc-openapi-starter-webflux-ui. '
             'Pruebas: starter-test, spring-security-test, spring-kafka-test y testcontainers 1.21.4. El spring-boot-maven-plugin '
             'entra en F3, F8 y F10, cuando exista la clase main.',
    'F0-T4': 'Cada application.yml fija server.port (8080, 8081, 8082), datasource hacia db-productos o db-solicitudes con '
             'credenciales por variables de entorno, flyway.enabled=true, kafka en kafka:9092, jwt.secret y jwt.issuer '
             'tomados de JWT_SECRET y JWT_ISSUER, management.endpoints.web.exposure.include=health,info, '
             'springdoc.swagger-ui.path=/swagger-ui.html y el patrón de log con %X{correlationId}. ms-productos declara '
             'spring.cache (Caffeine, productos, 600 s); ms-solicitudes, productos.catalogo.url y resilience4j.',
    'F0-T5': 'El archivo versionado lleva POSTGRES_USER, POSTGRES_PASSWORD, JWT_SECRET (al menos 32 caracteres para HS256) '
             'y JWT_ISSUER con valores de ejemplo que se cambian en cada máquina. El compose los inyecta como variables y '
             'ninguna contraseña se escribe en el YAML ni en el código; .env está en .gitignore y se copia con '
             'cp .env.example .env antes del primer docker compose up. Así se cumple ENT-04 y se deja listo VER-06.',

    # ------------------------------------------------------------------ F1
    'F1-T1': 'CodigoProducto exige de 2 a 20 caracteres con el patrón [A-Z0-9][A-Z0-9-]* y no normaliza; TasaInteres '
             'admite de 0 a 100 con escala 2; Monto es no negativo con escala 2 y ofrece esMayorQue y sumar; TipoProducto '
             'declara los cinco valores y admite(moneda) devuelve true para COP y solo CUENTA_AHORROS o CDT para USD; '
             'Moneda y EstadoProducto son enums. Todos son clases finales o records con equals y hashCode por valor, '
             'BigDecimal y RoundingMode.HALF_UP.',
    'F1-T2': 'Producto.registrar construye los objetos de valor, comprueba tipo.admite(moneda) y asigna id UUID y '
             'creadoEn igual a actualizadoEn; nace ACTIVO o INACTIVO según el estado recibido. actualizar llama primero a '
             'validarActualizable (409 si no está ACTIVO) y reemplaza nombre, descripcion, tasaAnual, montoMinimo y '
             'moneda sin tocar codigo, tipo ni estado. desactivar sobre un inactivo no cambia actualizadoEn y reactivar '
             'devuelve a ACTIVO renovando la fecha.',
    'F1-T3': 'ErrorDeNegocio es la base con codigo, mensaje y HttpStatus; de ella heredan DatosInvalidosException (400), '
             'ProductoNoEncontradoException (404), CodigoDuplicadoException, ProductoInactivoException y '
             'VersionDesactualizadaException (409). Cada subclase fija su código estable de la tabla de §3.2 y su texto en '
             'español. El paquete domain no importa Spring ni JPA: la anotación web vive en el manejador, no en la excepción.',
    'F1-T4': 'ProductoTest es una prueba JUnit 5 sin contexto de Spring que cubre los nueve casos de §12.1: alta activa e '
             'inactiva, tasa fuera de rango en -0.01 y 100.01 con 0 y 100 aceptados, monto mínimo negativo, USD con los '
             'cinco tipos, código inválido (vacío, un carácter, con espacio, 21 caracteres), actualizar en inactivo, código '
             'inmutable tras actualizar y el ciclo desactivar y reactivar. Las aserciones usan AssertJ y cada prueba lleva '
             'el nombre publicado.',
    'F1-T5': 'Los puertos de salida viven en domain.port.out y los de entrada en domain.port.in: GestionProductosUseCase '
             'expone registrar, consultarPorCodigo, listar, actualizar y desactivar; ProductoRepository, guardar, buscar, '
             'existePorCodigo y listar con Pageable; ProductoEventoPublisher, publicar(Evento). El record Evento lleva id, '
             'codigoProducto, ocurridoEn y correlationId, sin el agregado. La regla de dependencia de PA-01 queda así: '
             'application conoce domain y los adaptadores implementan sus puertos.',

    # ------------------------------------------------------------------ F2
    'F2-T1': 'V1__crear_producto.sql crea la tabla producto con las doce columnas del modelo de datos: id uuid como PK, '
             'codigo varchar(20), nombre varchar(120), tipo varchar(20), descripcion varchar(500), tasa_anual '
             'numeric(5,2), monto_minimo numeric(19,2), moneda varchar(3), estado varchar(10), creado_en y actualizado_en '
             'timestamptz y version bigint. Añade uq_producto_codigo y los seis CHECK con nombre: ck_producto_tasa, '
             'ck_producto_monto, ck_producto_usd, ck_producto_tipo, ck_producto_moneda y ck_producto_estado.',
    'F2-T2': 'ProductoEntity es la clase JPA con @Id UUID, @Version long version, @Enumerated(EnumType.STRING) en tipo, '
             'moneda y estado, codigo con updatable igual a false y fechas Instant; los nombres de columna siguen '
             'CamelCaseToUnderscores. ProductoMapper traduce en los dos sentidos y es el único sitio donde se construyen '
             'CodigoProducto, TasaInteres y Monto desde la fila, de modo que el dominio nunca ve tipos de JPA ni anotaciones.',
    'F2-T3': 'ProductoJpaRepository extiende JpaRepository y JpaSpecificationExecutor; declara findByCodigo y '
             'existsByCodigo. El listado se arma con una Specification por criterio no nulo (tipo, estado, tasaMin y '
             'tasaMax con mayor o igual y menor o igual) combinadas con Specification.where, y PageRequest.of(page, size, '
             'Sort.by("codigo").ascending()). Un parámetro nulo no añade predicado; un rango invertido se rechaza antes, '
             'en el caso de uso.',
    'F2-T4': 'ProductoJpaAdapter implementa ProductoRepository: guardar hace saveAndFlush para que la versión y las fechas '
             'vuelvan al agregado en la misma transacción, y traduce DataIntegrityViolationException sobre '
             'uq_producto_codigo a CodigoDuplicadoException, que el manejador convierte en 409 CODIGO_DUPLICADO. buscar '
             'devuelve Optional y listar delega en la Specification con el Pageable que llega del caso de uso.',
    'F2-T5': 'ProductoJpaAdapterIT levanta un PostgreSQL 16 con Testcontainers y aplica las migraciones Flyway reales. '
             'Comprueba guardar y buscar por código, que un código repetido produce 409 y no 500, que dos actualizaciones '
             'con la misma versión hacen saltar el bloqueo optimista con ObjectOptimisticLockingFailureException y que los '
             'filtros por tipo, estado y rango de tasa paginan con el orden por código.',

    # ------------------------------------------------------------------ F3
    'F3-T1': 'GestionProductosServicio implementa GestionProductosUseCase con @Transactional en las escrituras y readOnly '
             'en las lecturas. registrar comprueba existePorCodigo y lanza 409 antes de guardar; actualizar busca, compara '
             'producto.version con cmd.version y lanza VersionDesactualizadaException si difieren, luego actualiza y '
             'guarda; desactivar solo publica el evento si el producto estaba activo. El correlationId sale del MDC al '
             'construir el Evento.',
    'F3-T2': 'ProductoRequest y ProductoActualizarRequest son records con las validaciones de Jakarta (obligatorios, '
             'tamaños, tasa entre 0 y 100, monto no negativo); este último lleva version y no admite codigo, tipo ni '
             'estado. ProductoResponse reproduce el JSON de §5.1 con dos decimales, fechas ISO-8601 y version. '
             'FiltroProducto agrupa tipo, estado, tasaMin y tasaMax, y PaginaRespuesta genérica expone contenido, pagina, '
             'tamano, totalElementos y totalPaginas. ProductoWebMapper convierte sin lógica de negocio.',
    'F3-T3': 'ProductoController publica las cinco rutas de §5.1 a §5.5: POST devuelve 201 con Location: '
             '/api/productos/{codigo}; GET por código y GET con filtros; PUT y DELETE. Cada método lleva @PreAuthorize con '
             'hasRole ADMINISTRADOR salvo las lecturas, y en el listado el criterio estado se fuerza a ACTIVO cuando el '
             'usuario no es ADMINISTRADOR. DELETE responde 204 sin cuerpo. Las anotaciones @Tag, @Operation y @ApiResponse '
             'documentan cada respuesta para springdoc.',
    'F3-T4': 'ErrorRespuesta es un record con codigo, mensaje y correlationId. ManejadorErrores, anotado con '
             '@RestControllerAdvice, captura las subclases de ErrorDeNegocio, MethodArgumentNotValidException y '
             'DataIntegrityViolationException y devuelve el mismo JSON con el código HTTP de cada una: 400 DATOS_INVALIDOS, '
             '404 PRODUCTO_NO_ENCONTRADO, 409 CODIGO_DUPLICADO, PRODUCTO_INACTIVO o VERSION_DESACTUALIZADA. El '
             'correlationId se toma del MDC y también viaja en la cabecera.',
    'F3-T5': 'CorrelationIdFilter es un OncePerRequestFilter con la constante HEADER igual a X-Correlation-Id: lee la '
             'cabecera, genera un UUID si falta, lo guarda en el MDC con la clave correlationId, lo devuelve en la '
             'respuesta y lo limpia en el finally para que no se herede entre hilos del pool. El patrón de log incluye '
             '%X{correlationId}, de modo que cada línea de la petición se puede seguir desde el gateway hasta la base.',
    'F3-T6': 'ProductoControllerTest usa @WebMvcTest con el controlador y el manejador de errores, y seguridad simulada '
             'con @WithMockUser o un JwtDecoder de prueba. Verifica 401 sin token, 403 cuando CLIENTE intenta POST o PUT, '
             '201 con ADMINISTRADOR y cabecera Location, y que el listado de un CLIENTE llega al caso de uso con estado '
             'ACTIVO forzado aunque pida INACTIVO. No levanta base ni Kafka.',

    # ------------------------------------------------------------------ F4
    'F4-T1': 'SeguridadConfig declara el SecurityFilterChain: csrf desactivado por ser una API sin sesión, sesiones '
             'stateless, rutas públicas de Swagger, /actuator/health y /actuator/info, autenticación obligatoria en el '
             'resto y @EnableMethodSecurity para @PreAuthorize. JwtAuthenticationFilter valida firma HS256, vigencia y '
             'emisor con JwtDecoder, y el converter mapea la claim roles a autoridades ROLE_ADMINISTRADOR, ROLE_ASESOR y '
             'ROLE_CLIENTE. Sin token o con token inválido responde 401; con rol insuficiente, 403.',
    'F4-T2': 'CacheConfig lleva @EnableCaching y expone un CaffeineCacheManager con la caché productos; los valores viven '
             'en application.yml: maximumSize=1000 y expireAfterWrite=600s, que es el ttl de 10 minutos publicado. Caffeine '
             'es una dependencia local, no un servidor de caché, así que el compose no gana contenedores. La caché guarda '
             'objetos de dominio y páginas, y se invalida por completo en cada escritura.',
    'F4-T3': 'consultarPorCodigo y listar llevan @Cacheable("productos") y las cuatro escrituras (registrar, actualizar, '
             'desactivar, reactivar) llevan @CacheEvict(value = "productos", allEntries = true). La clave la deriva Spring '
             'de los argumentos: el código en la consulta puntual, el filtro y la página en el listado. El TTL de 10 '
             'minutos es la red de seguridad si alguna escritura no pasara por el servicio; tras un PUT la siguiente '
             'lectura devuelve el valor nuevo.',
    'F4-T4': 'KafkaEventoPublisher implementa ProductoEventoPublisher con KafkaTemplate de clave String y valor Evento; el '
             'topic viene de productos.eventos.topic (productos.eventos) y la clave de partición es codigoProducto. El '
             'envío se hace después del commit con TransactionSynchronizationManager o un evento de aplicación, para que '
             'no salga un aviso de algo que la transacción acabó revirtiendo. KafkaTopicoConfig declara el bean NewTopic '
             'con una partición y réplica 1; el productor usa acks=all e idempotencia. El value-serializer es EventoJsonSerializer, un JsonSerializer con ObjectMapper propio (JavaTimeModule y WRITE_DATES_AS_TIMESTAMPS desactivado) para que ocurridoEn salga como texto ISO-8601 y no como número epoch.',
    'F4-T5': 'KafkaEventoPublisherIT arranca un Kafka de Testcontainers con el topic creado por el bean NewTopic y un '
             'consumidor de prueba que espera el mensaje. Comprueba que al desactivar un producto ACTIVO llega un JSON con '
             'id, codigoProducto, ocurridoEn y correlationId, que la clave es codigoProducto y que el correlationId es el '
             'del MDC. Desactivar un producto que ya estaba INACTIVO no produce mensaje. Es la prueba que respalda COM-02. No usa org.testcontainers.kafka.KafkaContainer porque con apache/kafka:3.9.0 omite CONTROLLER en advertised.listeners y el broker sale con código 1; monta un GenericContainer con las variables de §14.1 y un puerto libre del host.',

    # ------------------------------------------------------------------ F5
    'F5-T1': 'ms-solicitudes no depende de ms-productos: DocumentoCliente (de 6 a 20 caracteres alfanuméricos, sin '
             'normalizar), Monto, Moneda, CodigoProducto y TasaInteres son copias locales con las mismas reglas que el '
             'catálogo. Es la decisión de PA-01 de no compartir librería entre servicios: cada uno evoluciona su modelo sin '
             'acoplar el despliegue. Los constructores rechazan con DatosInvalidosException, que el manejador traduce a 400 '
             'DATOS_INVALIDOS.',
    'F5-T2': 'ProductoConsultado es la instantánea inmutable del producto que devolvió el catálogo: codigo, nombre, moneda, '
             'montoMinimo, tasaAnual y activo. cubreMonto(importe) compara importe mayor o igual que montoMinimo, de modo '
             'que el importe exacto al mínimo cubre; monedaCoincide compara moneda.name() con el texto que trajo el '
             'catálogo. Se persiste incrustada en cinco columnas producto_* y admite null cuando el motivo es '
             'PRODUCTO_NO_EXISTE.',
    'F5-T3': 'Solicitud.crear valida el documento, asigna id y fechas, nace PENDIENTE sin motivo y guarda la instantánea, '
             'que puede ser null. aprobar y rechazar llaman a exigirEstadoPendiente, que lanza SolicitudNoPendienteException '
             'si el estado es APROBADA o RECHAZADA; rechazar exige motivo no nulo. actualizarInstantanea reemplaza la copia '
             'del producto al revalidar y admite null. esDelProducto compara el código y estaPendiente mira el enum. exigirEstadoPendiente es público porque lo llama el servicio antes de consultar el catálogo (secuencia 3, paso 5) y rehidratar reconstruye el agregado para el mapper de JPA.',
    'F5-T4': 'ValidadorSolicitud es un componente sin estado con validar(producto, monto, moneda) que devuelve un Optional '
             'con el MotivoRechazo y aplica el orden estable publicado: primero producto nulo (PRODUCTO_NO_EXISTE), después '
             'inactivo (PRODUCTO_INACTIVO), luego moneda distinta (MONEDA_NO_COINCIDE) y por último importe por debajo del '
             'mínimo (MONTO_INSUFICIENTE). Devuelve Optional.empty() si todo cumple; el primer motivo gana, y por eso el '
             'orden es contrato y no detalle.',
    'F5-T5': 'EstadoSolicitud declara PENDIENTE, APROBADA y RECHAZADA con esFinal() verdadero para las dos últimas; '
             'MotivoRechazo tiene los cinco valores, incluido PRODUCTO_DESACTIVADO, que solo llega por evento. '
             'ValidadorSolicitudTest y SolicitudTest cubren las siete pruebas de §12.2 sin Spring: orden de motivos, importe '
             'exacto al mínimo, alta PENDIENTE, rechazo con motivo, operar sobre una cerrada, documento inválido y refresco '
             'de la instantánea con null.',

    # ------------------------------------------------------------------ F6
    'F6-T1': 'V1__crear_solicitud.sql crea solicitud (id uuid, documento varchar(20), codigo_producto, monto_inicial '
             'numeric(19,2), moneda, estado, motivo_rechazo varchar(32), las cinco producto_* anulables, creado_en, '
             'actualizado_en y version) y evento_procesado (evento_id uuid PK, producto_id uuid, procesado_en timestamptz). '
             'Los cinco CHECK: ck_solicitud_motivo, ck_solicitud_instantanea con num_nonnulls entre 0 y 5, '
             'ck_solicitud_sin_producto, ck_solicitud_estado y ck_solicitud_moneda.',
    'F6-T2': 'V2__indice_pendiente.sql crea ux_solicitud_pendiente como índice único parcial sobre (documento, '
             'codigo_producto) con WHERE estado = PENDIENTE, más ix_solicitud_documento (documento, creado_en DESC) para el '
             'listado por cliente e ix_solicitud_producto sobre codigo_producto con el mismo filtro para el UPDATE del '
             'evento. El índice parcial es la última defensa de RN-05: dos PENDIENTE iguales chocan, pero una APROBADA o '
             'RECHAZADA antigua convive con una nueva PENDIENTE.',
    'F6-T3': 'SolicitudEntity mapea la tabla con @Version y un @Embedded ProductoConsultadoEmbeddable con '
             '@AttributeOverrides a producto_nombre, producto_moneda, producto_monto_minimo, producto_tasa_anual y '
             'producto_activo, las cinco nullables. Hibernate trata el componente como null cuando todas sus columnas lo '
             'son, que es exactamente el caso PRODUCTO_NO_EXISTE; el código del producto no se duplica en la instantánea y '
             'se reconstruye desde codigo_producto.',
    'F6-T4': 'SolicitudJpaRepository declara existsByDocumentoAndCodigoProductoAndEstado, '
             'findByDocumentoOrderByCreadoEnDesc y el UPDATE masivo rechazarPendientes con @Modifying(clearAutomatically, '
             'flushAutomatically) que asigna estado RECHAZADA, motivo, actualizadoEn y version = version + 1 a todas las '
             'PENDIENTE de un código; sin ese incremento el bloqueo optimista no vería el cambio. SolicitudJpaAdapter hace '
             'saveAndFlush y traduce ux_solicitud_pendiente a 409 SOLICITUD_PENDIENTE_DUPLICADA.',
    'F6-T5': 'EventoProcesadoRepository.insertarSiNoExiste es una consulta nativa: insert into evento_procesado (evento_id, '
             'producto_id, procesado_en) values (...) on conflict (evento_id) do nothing, que devuelve 0 filas si el evento '
             'ya estaba. No se captura la excepción de PK porque en PostgreSQL un INSERT fallido aborta la transacción en '
             'curso y el UPDATE posterior ya no podría ejecutarse; con ON CONFLICT la transacción sigue viva y la base '
             'decide sin ventana de carrera.',

    # ------------------------------------------------------------------ F7
    'F7-T1': 'ProductoClienteRest usa RestClient con la URL base productos.catalogo.url (http://ms-productos:8081), un '
             'ClientHttpRequestFactory con 2 s de conexión y 2 s de lectura, y el método obtenerProducto(codigo) que llama a '
             'GET /api/productos/{codigo}. Un 200 se mapea a ProductoConsultado, un 404 devuelve null (PRODUCTO_NO_EXISTE) y '
             'un 5xx, un error de conexión o un timeout lanzan CatalogoNoDisponibleException, que termina en 503.',
    'F7-T2': 'ResilienciaConfig declara los beans de Resilience4j y la instancia catalogo: ventana deslizante COUNT_BASED '
             'de 10 llamadas, umbral de fallos del 50 %, 30 s en abierto, 3 llamadas permitidas en semiabierto y transición '
             'automática; retry con maxAttempts 3 y espera de 500 ms. El circuit breaker envuelve al reintento, así que la '
             'ventana cuenta llamadas lógicas y no intentos. Un 4xx no es fallo: hubo respuesta.',
    'F7-T3': 'El fallback(codigo, ex) del circuit breaker no devuelve un producto por defecto: lanza '
             'CatalogoNoDisponibleException para que la petición HTTP responda 503 CATALOGO_NO_DISPONIBLE con mensaje y '
             'correlationId, sin guardar ni modificar nada. Con el circuito abierto no sale ninguna petición al catálogo. Así '
             'se cumple COM-03: si el catálogo no responde, la solicitud no se aprueba ni se pierde, y al crear no se guarda '
             'nada.',
    'F7-T4': 'CorrelationIdInterceptor es un ClientHttpRequestInterceptor que copia el valor del MDC a la cabecera '
             'X-Correlation-Id de cada llamada saliente; el Authorization de la petición que atiende ms-solicitudes se '
             'reenvía tal cual (token relay), por eso GET /api/productos/{codigo} admite al ASESOR. El catálogo responde '
             'con el mismo identificador y su log se puede correlacionar con el de la solicitud original en la aprobación o '
             'en la creación.',
    'F7-T5': 'ProductoClienteRestTest usa MockRestServiceServer para simular al otro microservicio sin red: 200 con JSON de '
             'producto se convierte en ProductoConsultado, 404 se traduce en null, 500 lanza CatalogoNoDisponibleException '
             'tras agotar los reintentos, el timeout también, y con el circuito abierto se verifica que no sale petición y '
             'que se ejecuta el fallback. Es la prueba que exige RT-04 al pedir simular la respuesta del otro servicio.',

    # ------------------------------------------------------------------ F8
    'F8-T1': 'GestionSolicitudesServicio.crear sigue el orden de §7.1: construye DocumentoCliente, Monto y CodigoProducto; '
             'si existePendiente ya es cierto lanza 409 sin llamar al catálogo; consulta el catálogo; valida con '
             'ValidadorSolicitud; crea la solicitud con la instantánea; si hay motivo la rechaza; guarda con saveAndFlush y '
             'devuelve el estado resultante. Un fallo del catálogo lanza 503 antes de guardar, y un rechazo por reglas '
             'guarda igualmente y responde 201.',
    'F8-T2': 'aprobar(id, asesor) busca la solicitud o lanza 404, exige estado PENDIENTE, revalida contra el catálogo '
             'actual, refresca la instantánea con lo que respondió y, si validar devuelve motivo, rechaza con ese motivo; si '
             'no, aprueba y anota el asesor en el log. Un 503 del catálogo no toca nada. La respuesta es 200 con el estado '
             'resultante, APROBADA o RECHAZADA, y dos aprobaciones simultáneas chocan por version.',
    'F8-T3': 'consultar(id) y listarPorCliente(documento, pagina) corren en transacciones de solo lectura; la primera '
             'devuelve 404 SOLICITUD_NO_ENCONTRADA si el id no existe y comprueba que un CLIENTE solo vea solicitudes cuyo '
             'documento coincide con el sub de su token (403 SIN_PERMISO si no). El listado usa ix_solicitud_documento y '
             'devuelve la página ordenada por creadoEn descendente con el sobre PaginaRespuesta.',
    'F8-T4': 'SolicitudController expone las cuatro rutas de §5.6 a §5.9 con @PreAuthorize por método: crear es de '
             'CLIENTE, aprobar de ASESOR, consultar y listar de ASESOR y CLIENTE. CrearSolicitudRequest lleva documento, '
             'codigoProducto, montoInicial y moneda con validaciones Jakarta; la respuesta es SolicitudResponse con producto '
             'anulable. El 201 lleva Location con el id y el cuerpo con estado y motivoRechazo tal como quedaron.',
    'F8-T5': 'El servicio repite la seguridad del catálogo: SeguridadConfig con rutas públicas de Swagger y actuator, '
             'JwtAuthenticationFilter con el mismo JwtDecoder HS256, CorrelationIdFilter con X-Correlation-Id y '
             'ManejadorErrores con ErrorRespuesta(codigo, mensaje, correlationId) y los mismos códigos. CLIENTE en la '
             'aprobación recibe 403, ASESOR 200, y un 409 devuelve los tres campos con el correlationId de la petición.',
    'F8-T6': 'GestionSolicitudesServicioTest usa Mockito para el repositorio y el puerto del catálogo: cubre los nueve '
             'casos de §12.2, entre ellos crearConProductoSimulado, que es la prueba de RT-04, el 409 sin llamada al '
             'catálogo con verify(catalogo, never()), el 503 sin guardar y la aprobación que revalida a RECHAZADA. '
             'SolicitudControllerTest, con @WebMvcTest, comprueba 403, 200, 409, 503 y la consulta de una solicitud ajena.',

    # ------------------------------------------------------------------ F9
    'F9-T1': 'EventoProductoDesactivado es el record propio del consumidor con id, codigoProducto, ocurridoEn y '
             'correlationId; no comparte clase con el productor. La configuración usa JsonDeserializer con '
             'spring.json.trusted.packages apuntando al paquete de messaging, spring.json.value.default.type con esa clase '
             'y spring.json.add.type.headers desactivado en el productor, de modo que el JSON publicado se deserializa sin '
             'cabeceras de tipo y sin acoplar paquetes entre servicios.',
    'F9-T2': 'IdempotenciaStore.procesarUnaVez(eventoId, productoId, accion) llama a insertarSiNoExiste dentro de la '
             'transacción del listener: si el insert devuelve 0 filas, el evento ya se había procesado y la acción no se '
             'ejecuta; si devuelve 1, ejecuta la acción y devuelve true. La firma lleva productoId porque '
             'evento_procesado.producto_id es NOT NULL y el almacén es quien inserta la fila, como declara §16.1.',
    'F9-T3': 'ProductoDesactivadoListener.onProductoDesactivado se anota con @KafkaListener sobre productos.eventos con '
             'groupId ms-solicitudes y @Transactional: escribe el correlationId del evento en el MDC, lo limpia en el '
             'finally y ejecuta el rechazo dentro de procesarUnaVez. El offset se confirma cuando el método vuelve sin '
             'excepción, es decir, después del commit; el INSERT en evento_procesado y el UPDATE de las pendientes se '
             'confirman juntos o no se confirma ninguno.',
    'F9-T4': 'rechazarPendientes(codigo, eventoId) es transaccional y delega en el UPDATE masivo del repositorio: todas '
             'las solicitudes PENDIENTE de ese código pasan a RECHAZADA con motivo PRODUCTO_DESACTIVADO, actualizadoEn '
             'nuevo y version incrementada. Las APROBADA y RECHAZADA no se tocan, y el método devuelve el número de filas '
             'afectadas para el log. El eventoId identifica el aviso que provocó el cambio.',
    'F9-T5': 'ProductoDesactivadoListenerIT levanta PostgreSQL 16 y Kafka con Testcontainers: publica un '
             'ProductoDesactivado real, espera a que el listener lo consuma y comprueba que las PENDIENTE del código quedan '
             'RECHAZADA con PRODUCTO_DESACTIVADO y que las APROBADA siguen igual. Después reenvía el mismo evento y verifica '
             'que no cambia nada y que evento_procesado tiene una sola fila con ese evento_id.',

    # ------------------------------------------------------------------ F10
    'F10-T1': 'El gateway es Spring Cloud Gateway en modo reactivo con spring-cloud-starter-gateway y dos rutas declaradas '
              'en application.yml: /api/productos/** con uri http://ms-productos:8081 y /api/solicitudes/** con uri '
              'http://ms-solicitudes:8082. No hay Eureka ni Consul: los nombres resuelven por DNS de la red del compose. '
              'Solo el 8080 se publica, de modo que 8081 y 8082 no son alcanzables desde fuera y PA-05 queda cerrado.',
    'F10-T2': 'JwtGlobalFilter es un GlobalFilter que valida con el JwtDecoder HS256 firma, vigencia y emisor antes de '
              'reenviar; si falta o no vale responde 401 NO_AUTENTICADO. Con el token válido aplica la matriz de roles de '
              '§5 por prefijo y método: ADMINISTRADOR para POST, PUT y DELETE de /api/productos; CLIENTE para POST '
              '/api/solicitudes; ASESOR para la aprobación; lectura para los roles que la tabla indica. Un rol insuficiente '
              'es 403 SIN_PERMISO.',
    'F10-T3': 'El gateway reenvía Authorization y X-Correlation-Id sin tocarlos, y si el cliente no manda el identificador '
              'lo genera él antes de enrutar; la respuesta devuelve el mismo valor que entró. Con eso el servicio de '
              'destino lo encuentra en su MDC y las líneas de log del gateway y del microservicio comparten identificador. '
              'Los servicios siguen validando el token por su cuenta: la seguridad es de dos capas, no se delega.',
    'F10-T4': 'springdoc se configura en el gateway con la especificación agregada de los dos servicios, de modo que '
              '/swagger-ui.html en el 8080 lista las nueve rutas y permite probarlas con el token; /actuator/health queda '
              'expuesto para VER-02. Cada servicio conserva su propio Swagger en 8081 y 8082. El gateway no lleva healthcheck '
              'en el compose porque nadie lo espera con condición de sano.',

    # ------------------------------------------------------------------ F11
    'F11-T1': 'El proyecto Angular vive en frontend/ con Angular 17 o superior y componentes standalone; proxy.conf.json '
              'reenvía /api a http://localhost:8080 para ng serve. Las rutas son /catalogo hacia CatalogoComponent, '
              '/solicitudes/nueva/:codigo hacia SolicitudFormComponent y el resto redirige a /catalogo. En el contenedor no '
              'hay proxy: nginx sirve la SPA y reenvía /api al gateway.',
    'F11-T2': 'Los modelos Producto, Solicitud y FiltroCatalogo reproducen los JSON de §5 en camelCase, con producto '
              'anulable en Solicitud y los enums como uniones de cadenas. ProductoService expone listar(filtros) y '
              'obtener(codigo) contra /api/productos; SolicitudService expone crear(solicitud) y listar(documento) contra '
              '/api/solicitudes. Los dos devuelven Observables y no conocen URLs de microservicios, solo /api.',
    'F11-T3': 'AuthInterceptor es un HttpInterceptor funcional que clona cada petición y añade Authorization: Bearer con el '
              'token de sessionStorage (clave token) y X-Correlation-Id con crypto.randomUUID(); si no hay token, la '
              'petición sale igual y el gateway responde 401. El servicio de sesión mínimo lee y guarda ese token; no hay '
              'pantalla de login en la entrega y el README explica cómo obtenerlo.',
    'F11-T4': 'CatalogoComponent mantiene productos y filtro, y en ngOnInit carga con ProductoService.listar; '
              'buscar(filtro) recarga con los criterios de tipo, estado y rango de tasa, y abrirSolicitud(codigo) navega a '
              '/solicitudes/nueva/:codigo con el Router. La tabla muestra código, nombre, tipo, tasa, monto mínimo, moneda y '
              'estado, y un error 401 o 503 se enseña como aviso con su correlationId.',
    'F11-T5': 'SolicitudFormComponent tiene un FormGroup con documento, montoInicial y moneda; el código del producto llega '
              'por la ruta. enviar() marca enviando, llama a SolicitudService.crear y muestra el estado resultante: '
              'PENDIENTE con su mensaje o RECHAZADA con el motivo traducido a texto legible. manejarError(respuesta) '
              'convierte 400, 409 y 503 en un mensaje claro y muestra el correlationId para poder rastrearlo en los logs.',

    # ------------------------------------------------------------------ F12
    'F12-T1': 'Cada módulo Java lleva un Dockerfile multi-etapa: maven:3.9-eclipse-temurin-17 compila y empaqueta con '
              'mvn -DskipTests package, y eclipse-temurin:17-jre-alpine ejecuta el jar con un usuario no root. El frontend '
              'usa node:20-alpine para ng build y nginx:1.27-alpine para servir dist con nginx.conf. Las imágenes se '
              'construyen con docker compose build y cada contenedor arranca escuchando en su puerto interno.',
    'F12-T2': 'docker-compose.yml declara los siete servicios en la red por defecto: db-productos y db-solicitudes con '
              'postgres:16-alpine y healthcheck pg_isready, kafka con apache/kafka en KRaft de un nodo, ms-productos y '
              'ms-solicitudes con healthcheck wget a /actuator/health, api-gateway y frontend. depends_on usa condition '
              'service_healthy donde importa, los volúmenes son pg-productos, pg-solicitudes y kafka-data, y solo 4200 y '
              '8080 se publican.',
    'F12-T3': 'Kafka corre como apache/kafka en modo KRaft de un solo nodo (KAFKA_NODE_ID=1, roles broker y controller, '
              'listener PLAINTEXT://kafka:9092) con KAFKA_AUTO_CREATE_TOPICS_ENABLE=false. El topic productos.eventos lo '
              'crea ms-productos al arrancar con el bean NewTopic de KafkaAdmin, una partición y réplica 1, así que el orden '
              'del compose garantiza que exista antes de que el consumidor se suscriba o el productor publique.',
    'F12-T4': 'nginx.conf sirve la SPA con try_files $uri $uri/ /index.html para que recargar /catalogo no dé 404, y '
              'declara location /api/ con proxy_pass http://api-gateway:8080, de modo que el navegador solo habla con el 4200 '
              'y nunca con un microservicio. Cabeceras de proxy estándar (Host, X-Real-IP, X-Forwarded-For) y caché '
              'desactivada para index.html.',
    'F12-T5': 'El guion de humo encadena con curl el recorrido completo contra el 8080: crear producto como ADMINISTRADOR, '
              'consultarlo, crear una solicitud PENDIENTE y otra RECHAZADA por moneda, aprobar como ASESOR, desactivar el '
              'producto y comprobar que la PENDIENTE restante pasa a RECHAZADA con PRODUCTO_DESACTIVADO. Se repite desde cero '
              'con docker compose down -v y up --build, que es la prueba de VER-02.',

    # ------------------------------------------------------------------ F13
    'F13-T1': 'Los pom incorporan las dependencias de Testcontainers (postgresql, kafka y junit-jupiter) en ámbito test y '
              'el maven-failsafe-plugin enlazado a la fase verify con includes *IT.java; surefire sigue con *Test.java en '
              'test. Así mvn test corre solo lo rápido y mvn verify añade las pruebas de integración con contenedores '
              'reales, que necesitan Docker en la máquina.',
    'F13-T2': 'ProductoJpaAdapterIT y SolicitudJpaAdapterIT son las pruebas de integración de persistencia: las dos usan '
              'Testcontainers PostgreSQL 16 y Flyway real. La de productos cubre el duplicado y los filtros; la de '
              'solicitudes cubre ux_solicitud_pendiente con una PENDIENTE y una APROBADA conviviendo, los tres CHECK de la '
              'instantánea y del motivo, y que rechazarPendientes incrementa version en cada fila.',
    'F13-T3': 'KafkaEventoPublisherIT y ProductoDesactivadoListenerIT usan un Kafka de Testcontainers y validan el contrato '
              'del evento de punta a punta: los cuatro campos del JSON, la clave codigoProducto, el correlationId propagado '
              'y el reenvío del mismo evento, que no cambia nada y deja una sola fila en evento_procesado. Son las pruebas '
              'que sostienen COM-02 y PA-04 con infraestructura real y no con dobles.',
    'F13-T4': 'El jacoco-maven-plugin se declara con prepare-agent en initialize y report en verify, de modo que mvn verify '
              'deja el informe en target/site/jacoco/index.html con cobertura por paquete y por clase. No se fija un umbral '
              'que rompa el build: el informe se adjunta como evidencia de PA-09 y el README lo enlaza. El reporte no se '
              'versiona; lo genera cada ejecución.',

    # ------------------------------------------------------------------ F14
    'F14-T1': '.github/workflows/ci.yml define un job con actions/checkout, actions/setup-java 17 con caché de Maven y '
              'actions/setup-node 20; ejecuta mvn -B verify en ms-productos y en ms-solicitudes y npm ci seguido de npm test '
              'en frontend. Se dispara en push y en pull_request, y falla si falla cualquier prueba. Testcontainers funciona '
              'en los runners ubuntu-latest, que traen Docker. Es PA-10, opcional, pero el coste es bajo.',
    'F14-T2': 'La prueba del frontend es un spec de Jasmine o Jest con HttpClientTestingModule que verifica que '
              'ProductoService.listar llama a /api/productos con los parámetros del filtro y que CatalogoComponent pinta las '
              'filas que devuelve el servicio. npm test la ejecuta en local y el pipeline en cada push, con lo que RD-05 se '
              'puede enseñar en la entrevista.',

    # ------------------------------------------------------------------ F15
    'F15-T1': 'RD-01 describe la solución y cada decisión con su alternativa descartada: Kafka frente a RabbitMQ porque el '
              'aviso no es una cola de trabajo y basta un topic con un consumidor; una base por servicio por autonomía de '
              'despliegue; el índice único parcial para RN-05; gateway y doble capa de seguridad; e instantánea del producto '
              'para que la solicitud no dependa del catálogo al consultarse.',
    'F15-T2': 'RD-02, RD-03 y RD-04: requisitos (Docker con Compose v2; JDK 17, Maven 3.9 y Node 20 si se compila fuera), '
              'pasos (clonar, cp .env.example .env, docker compose up --build), URLs (http://localhost:4200, '
              'http://localhost:8080/actuator/health, Swagger en /swagger-ui.html) y los tres usuarios de prueba con su token '
              'y el comando que lo regenera. La prueba es que alguien con Git y Docker llegue a la SPA.',
    'F15-T3': 'RD-05, RD-06 y RD-07: comandos de prueba (mvn test, mvn verify, npm test), la colección '
              'postman/banco-tecnica.postman_collection.json con la variable token y peticiones encadenadas que crean '
              'producto, consultan, crean solicitudes, aprueban y desactivan, y la lista PA-01 a PA-11 con una línea y el '
              'archivo o la URL donde se ve cada uno.',
    'F15-T4': 'RD-08 reúne los supuestos de §16 y los declarados en cada página, lo que se mejoraría con más tiempo '
              '(outbox, DLT, proveedor de identidad real, lista de solicitudes en la SPA) y los diagramas: DIA-01 '
              'arquitectura, DIA-02 modelo de datos y DIA-03 secuencia de creación, copiados a docs/diagramas/ o enlazados '
              'desde el README, que es lo que pide VER-05.',

    # ------------------------------------------------------------------ F16
    'F16-T1': 'El repaso recorre VER-01 a VER-06 y anota al lado de cada punto la evidencia reproducible: el enlace al '
              'repositorio, la salida de docker compose up --build desde cero, mvn verify y npm test en verde, el README con '
              'los ocho puntos, los tres diagramas en docs/diagramas y la búsqueda de secretos en el código. Un punto sin '
              'comando o enlace no se marca.',
    'F16-T2': 'El cruce revisa que clases, paquetes, tablas, columnas, restricciones, rutas, estados y códigos de error del '
              'código coincidan con las páginas y con §17 de la especificación. Cualquier diferencia tiene que estar en la '
              'lista de §16.1 o en la deuda de §16.2; si no, se corrige el código o se documenta la diferencia antes de '
              'entregar. Es la tarea que evita que la entrevista encuentre un nombre que no existe en el diseño.',
    'F16-T3': 'El guion de datos de demostración crea cinco productos, uno por tipo (CUENTA_AHORROS, CUENTA_CORRIENTE, CDT, '
              'TARJETA_CREDITO y CREDITO_CONSUMO), con códigos legibles como AHO-01 o CDT-01, y deja solicitudes en '
              'PENDIENTE, APROBADA y RECHAZADA para que el catálogo y los listados se vean poblados al abrir la SPA. Se '
              'apoya en la colección de Postman o en curl y se documenta en RD-06.',
    'F16-T4': 'La limpieza final revisa git status y git ls-files: no debe haber target/, node_modules/, dist/, .env, '
              'capturas temporales ni ficheros de IDE versionados; .gitignore los cubre y los commits tienen mensajes que '
              'cuentan el avance. Es ENT-03, ENT-05 y VER-06: el repositorio queda con lo justo para que quien evalúa vea el '
              'trabajo y no el ruido.',
    'F16-T5': 'La entrega es el tag v1.0.0 sobre el commit final, el README con el enlace al repositorio y la comprobación '
              'de la fecha límite (PC-01: 48 horas). Se clona en un equipo limpio, se copia .env.example, se levanta con '
              'docker compose up --build y se sigue la prueba de humo. Si algo falla ahí, se corrige antes de entregar; el '
              'repositorio tiene que ser clonable y reproducible.',
}

# Avance manual por tarea (0 a 100). Lo que no esté aquí se deriva del estado:
# hecho = 100, en curso = 50, pendiente = 0.
AVANCE = {
    # F0-T4: los tres application.yml están escritos y validados; falta el arranque con
    # mvn spring-boot:run, que no se puede comprobar hasta que exista la clase main (F3, F8, F10).
    'F0-T4': 70,
}
