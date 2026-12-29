# -*- coding: utf-8 -*-
"""Plan de implementación por fases: único origen de docs/plan-implementacion.html y .md.

Para registrar avance se edita este archivo y se ejecuta `python build_plan.py`:
  - el estado de una tarea se cambia en su último campo (HECHO, CURSO o PEND);
  - el porcentaje sale del estado (hecho 100, en curso 50, pendiente 0) o de AVANCE;
  - cada avance se añade como una fila nueva al final de BITACORA.
El detalle técnico de cada tarea (columna «Detalle técnico», mínimo 300 caracteres)
vive en plan_detalle.py y se pega aquí al cargar el módulo: cada tarea queda con
t['d'] (texto) y t['a'] (avance 0..100).
Los nombres de clases, tablas, rutas y códigos son los de las páginas publicadas
y de docs/especificacion-implementacion.md: no se renombran aquí.
"""
from plan_detalle import AVANCE, DETALLE

HECHO = 'hecho'
CURSO = 'en curso'
PEND = 'pendiente'

VERSION = '1.0'
FECHA = '2026-12-28'


def T(tid, titulo, entregable, hecho, refs, estado):
    return {'id': tid, 't': titulo, 'e': entregable, 'h': hecho, 'r': refs, 's': estado}


BLOQUES = [
    {'id': 'b1', 'n': 'B1', 't': 'Cimientos', 'rango': 'F0',
     'desc': 'El repositorio, el build vacío y este mismo plan. Nada de negocio todavía: lo que se cierra aquí es que los tres módulos compilan y que la configuración existe.'},
    {'id': 'b2', 'n': 'B2', 't': 'ms-productos', 'rango': 'F1–F4',
     'desc': 'El catálogo completo: dominio con sus reglas, persistencia con Flyway, API REST con errores y correlación, seguridad, caché y publicación del evento de desactivación.'},
    {'id': 'b3', 'n': 'B3', 't': 'ms-solicitudes', 'rango': 'F5–F9',
     'desc': 'Las solicitudes: dominio y validador, persistencia con el índice único parcial, cliente REST con timeout, reintentos y circuit breaker, API y consumo idempotente del evento.'},
    {'id': 'b4', 'n': 'B4', 't': 'Entrada y frontend', 'rango': 'F10–F12',
     'desc': 'El API Gateway como entrada única, la SPA Angular y el docker compose que levanta los siete contenedores con un comando.'},
    {'id': 'b5', 'n': 'B5', 't': 'Cierre', 'rango': 'F13–F16',
     'desc': 'Pruebas de integración con Testcontainers, cobertura, pipeline, README con los ocho puntos y la entrega.'},
]


FASES = [
    # ------------------------------------------------------------------ F0
    {'id': 'F0', 'b': 'b1', 'nombre': 'Preparación del repositorio y del entorno',
     'objetivo': 'Dejar el monorepo con la forma que fija la especificación y un build que compila vacío. Es la única fase que no toca negocio.',
     'deps': [], 'reqs': ['ENT-01', 'ENT-04', 'ENT-05', 'RT-01', 'RT-05'], 'spec': '§2, §3.1',
     'puerta': 'los tres módulos compilan vacíos con <code>mvn -q -DskipTests package</code> y <code>docker compose config</code> valida el esqueleto',
     'tareas': [
         T('F0-T1', 'Publicar el plan y su registro de avance',
           'esta página, <code>docs/plan-implementacion.html</code>, y su versión <code>docs/plan-implementacion.md</code>, generadas por <code>build_plan.py</code> desde <code>plan_data.py</code>',
           'la página está enlazada desde <code>index.html</code> y <code>check.py</code> sale limpio', [], HECHO),
         T('F0-T2', 'Crear el esqueleto del monorepo',
           'carpetas <code>api-gateway/</code>, <code>ms-productos/</code>, <code>ms-solicitudes/</code>, <code>frontend/</code>, <code>postman/</code> y <code>docs/diagramas/</code>, más <code>.gitignore</code>',
           'el árbol coincide con el de la especificación (§2.1) y <code>git status</code> no ofrece <code>target/</code>, <code>node_modules/</code>, <code>.env</code> ni <code>dist/</code>', ['ENT-01', 'ENT-05'], HECHO),
         T('F0-T3', 'POM de cada módulo',
           '<code>pom.xml</code> de <code>ms-productos</code>, <code>ms-solicitudes</code> y <code>api-gateway</code> con las dependencias de §3.1 (Resilience4j en ms-solicitudes; Spring Cloud Gateway en el gateway)',
           '<code>mvn -q -DskipTests package</code> produce un jar en los tres módulos y <code>mvn -q dependency:tree</code> resuelve sin conflictos', ['RT-01', 'RT-05'], HECHO),
         T('F0-T4', 'application.yml base de los tres módulos',
           'los tres <code>application.yml</code> con <code>server.port</code> (8080, 8081, 8082), datasource, flyway, kafka, jwt, actuator y springdoc, con los valores de §14.2',
           'cada módulo arranca con <code>mvn spring-boot:run</code> sin fallos de enlace de propiedades y escucha en su puerto', ['RT-01'], CURSO),
         T('F0-T5', 'Variables de entorno de ejemplo',
           '<code>.env.example</code> con <code>POSTGRES_USER</code>, <code>POSTGRES_PASSWORD</code>, <code>JWT_SECRET</code> y <code>JWT_ISSUER</code>; <code>.env</code> dentro de <code>.gitignore</code>',
           '<code>.env.example</code> se versiona, <code>.env</code> no, y ninguna contraseña aparece en el YAML ni en el código', ['ENT-04', 'VER-06'], HECHO),
     ]},

    # ------------------------------------------------------------------ F1
    {'id': 'F1', 'b': 'b2', 'nombre': 'ms-productos: dominio',
     'objetivo': 'El agregado y sus objetos de valor con todas las reglas del PDF, probados sin levantar Spring. Si esta fase sale mal, las reglas quedan repartidas por el controlador y ya no se pueden probar.',
     'deps': ['F0'], 'reqs': ['PRD-01', 'RN-01', 'RN-02', 'RN-03', 'RN-04', 'RT-04'], 'spec': '§4.1, §6.1',
     'puerta': '<code>mvn -q test -Dtest=ProductoTest</code> verde y <code>domain.model</code> sin imports de Spring ni de JPA (<code>domain.port</code> usa <code>Page</code> y <code>domain.exception</code> usa <code>HttpStatus</code>, publicados en §4.1 y §3.2)',
     'tareas': [
         T('F1-T1', 'Objetos de valor del catálogo',
           '<code>CodigoProducto</code>, <code>TasaInteres</code>, <code>Monto</code>, <code>Moneda</code>, <code>TipoProducto</code> con <code>admite(moneda)</code> y <code>EstadoProducto</code>',
           'cada constructor rechaza con <code>DatosInvalidosException</code> lo que fija §4.1 (código de 2 a 20 con su patrón, tasa entre 0 y 100, monto no negativo) y <code>equals</code>/<code>hashCode</code> son por valor', ['RN-01', 'RN-02', 'RN-03'], HECHO),
         T('F1-T2', 'Agregado Producto',
           '<code>Producto</code> con <code>registrar</code>, <code>actualizar</code>, <code>desactivar</code>, <code>reactivar</code>, <code>estaActivo</code> y los privados <code>validarActualizable</code> y <code>validarMonedaPermitida</code>',
           '<code>registrar</code> asigna id y fechas; <code>actualizar</code> no toca código, tipo ni estado y falla en INACTIVO; <code>desactivar</code> sobre un inactivo no cambia <code>actualizadoEn</code>', ['PRD-01', 'PRD-04', 'PRD-05', 'RN-04'], HECHO),
         T('F1-T3', 'Excepciones de dominio',
           '<code>ErrorDeNegocio</code> como base y sus hijas <code>DatosInvalidosException</code>, <code>ProductoInactivoException</code>, <code>CodigoDuplicadoException</code>, <code>VersionDesactualizadaException</code> y <code>ProductoNoEncontradoException</code>',
           'cada excepción lleva <code>codigo</code>, <code>mensaje</code> y <code>HttpStatus</code> de la tabla de §3.2, y el dominio no importa nada de Spring', ['RT-07', 'PA-01'], HECHO),
         T('F1-T4', 'Pruebas del agregado',
           '<code>ProductoTest</code> con las 9 pruebas de §12.1: alta activa e inactiva, tasa, monto, USD por tipo, código, actualizar en inactivo, código inmutable, desactivar y reactivar',
           '<code>mvn -q test -Dtest=ProductoTest</code> sale verde y las 9 pruebas existen con esos nombres', ['RT-04'], HECHO),
         T('F1-T5', 'Puertos de dominio',
           '<code>GestionProductosUseCase</code>, <code>ProductoRepository</code>, <code>ProductoEventoPublisher</code> con <code>publicar(evento)</code> y el record <code>Evento</code>',
           'las firmas coinciden con el diagrama de clases y el paquete <code>domain</code> no depende de <code>infrastructure</code>', ['PA-01'], HECHO),
     ]},

    # ------------------------------------------------------------------ F2
    {'id': 'F2', 'b': 'b2', 'nombre': 'ms-productos: persistencia',
     'objetivo': 'La tabla <code>producto</code> tal como la dibuja el modelo de datos, con sus restricciones como última línea de defensa, y el adaptador JPA que implementa el puerto del dominio.',
     'deps': ['F1'], 'reqs': ['PRD-03', 'RN-01', 'RT-02', 'DIA-02'], 'spec': '§8.1, §8.2, §8.3',
     'puerta': '<code>ProductoJpaAdapterIT</code> verde contra PostgreSQL 16 en Testcontainers',
     'tareas': [
         T('F2-T1', 'Migración V1 de productos',
           '<code>db/migration/V1__crear_producto.sql</code> con la tabla <code>producto</code>, <code>uq_producto_codigo</code> y los 6 CHECK de §8.1',
           'Flyway aplica sobre una base vacía y la tabla queda con 12 columnas y las 7 restricciones con los nombres del modelo de datos', ['DIA-02', 'RT-02'], HECHO),
         T('F2-T2', 'Entidad y mapper',
           '<code>ProductoEntity</code> con <code>@Version</code>, <code>@Enumerated(STRING)</code> y <code>codigo</code> no actualizable; <code>ProductoMapper</code> de ida y vuelta',
           'el viaje entidad a agregado y de vuelta conserva <code>version</code>, fechas y objetos de valor', ['PA-01'], HECHO),
         T('F2-T3', 'Repositorio Spring Data',
           '<code>ProductoJpaRepository</code> con <code>findByCodigo</code>, <code>existsByCodigo</code> y <code>JpaSpecificationExecutor</code>; una <code>Specification</code> por criterio no nulo y orden por <code>codigo</code>',
           'el listado filtra por tipo, estado y rango de tasa, y pagina con <code>Pageable</code>', ['PRD-03'], HECHO),
         T('F2-T4', 'Adaptador JPA',
           '<code>ProductoJpaAdapter</code> que implementa <code>ProductoRepository</code>, guarda con <code>saveAndFlush</code> y traduce la violación de <code>uq_producto_codigo</code> a <code>CodigoDuplicadoException</code>',
           'un alta con código repetido responde 409 y no 500', ['RN-01', 'RT-07'], HECHO),
         T('F2-T5', 'Prueba de integración de persistencia',
           '<code>ProductoJpaAdapterIT</code> con Testcontainers PostgreSQL 16',
           'cubre guardar y buscar por código, el duplicado, <code>@Version</code> y los filtros del listado', ['PA-09', 'RT-04'], HECHO),
     ]},

    # ------------------------------------------------------------------ F3
    {'id': 'F3', 'b': 'b2', 'nombre': 'ms-productos: aplicación y web',
     'objetivo': 'El caso de uso, las cinco rutas de §5.1 a §5.5, el JSON único de error y el filtro que pone el <code>X-Correlation-Id</code> en el MDC. Al terminar, el catálogo se puede usar por HTTP.',
     'deps': ['F1', 'F2'], 'reqs': ['PRD-01', 'PRD-02', 'PRD-03', 'PRD-04', 'PRD-05', 'RT-07', 'PA-07', 'PA-08'], 'spec': '§5.1–5.5, §6.1',
     'puerta': '<code>ProductoControllerTest</code> verde y las cinco rutas visibles en <code>/swagger-ui.html</code>',
     'tareas': [
         T('F3-T1', 'Servicio de aplicación',
           '<code>GestionProductosServicio</code> con <code>registrar</code>, <code>consultarPorCodigo</code>, <code>listar(filtro, pagina)</code>, <code>actualizar</code>, <code>desactivar</code> y <code>reactivar</code>',
           'registrar comprueba <code>existePorCodigo</code> antes de guardar y actualizar compara el <code>version</code> recibido, lanzando <code>VersionDesactualizadaException</code> si no coincide', ['PRD-01', 'PRD-04', 'PRD-05'], HECHO),
         T('F3-T2', 'DTO de entrada y salida',
           '<code>ProductoRequest</code>, <code>ProductoActualizarRequest</code> (con <code>version</code>), <code>ProductoResponse</code>, <code>FiltroProducto</code>, <code>PaginaRespuesta</code> y <code>ProductoWebMapper</code>',
           'los JSON de §5.1 a §5.4 se leen y escriben con esos campos, en camelCase y con dos decimales en importes y tasa', ['§3.5', '§5'], HECHO),
         T('F3-T3', 'Controlador de productos',
           '<code>ProductoController</code> con las cinco rutas, <code>@PreAuthorize</code> por método y <code>Location</code> en el 201',
           'POST devuelve 201 con <code>Location: /api/productos/{codigo}</code>; el listado fuerza <code>estado = ACTIVO</code> si el rol no es ADMINISTRADOR; DELETE responde 204', ['PRD-01', 'PRD-02', 'PRD-03', 'PRD-05'], HECHO),
         T('F3-T4', 'Errores con el JSON único',
           '<code>ErrorRespuesta</code> y <code>ManejadorErrores</code> con <code>@RestControllerAdvice</code>, cubriendo los 11 códigos de §3.2',
           '400, 404 y 409 devuelven <code>{codigo, mensaje, correlationId}</code> con el mismo formato que usará ms-solicitudes', ['RT-07'], HECHO),
         T('F3-T5', 'Filtro de correlación',
           '<code>CorrelationIdFilter</code> con <code>HEADER = "X-Correlation-Id"</code>, MDC y limpieza en <code>finally</code>; patrón de log con <code>%X{correlationId}</code>',
           'sin cabecera se genera un UUID, se devuelve en la respuesta y aparece en cada línea de log de la petición', ['PA-07'], HECHO),
         T('F3-T6', 'Prueba del controlador',
           '<code>ProductoControllerTest</code> con <code>@WebMvcTest</code>',
           '401 sin token, 403 con rol CLIENTE en POST, 201 con ADMINISTRADOR y listado con estado forzado para CLIENTE', ['RT-04'], HECHO),
     ]},

    # ------------------------------------------------------------------ F4
    {'id': 'F4', 'b': 'b2', 'nombre': 'ms-productos: seguridad, caché y eventos',
     'objetivo': 'Cerrar el servicio: el token se valida aquí aunque ya lo haya validado el gateway, la consulta por código sale de la caché y la desactivación publica el evento que mueve a ms-solicitudes.',
     'deps': ['F3'], 'reqs': ['COM-02', 'PA-02', 'PA-06', 'RN-06', 'RT-03'], 'spec': '§3.3, §9, §10.1',
     'puerta': '<code>KafkaEventoPublisherIT</code> verde y las pruebas de F1 y F3 siguen pasando',
     'tareas': [
         T('F4-T1', 'Seguridad del servicio',
           '<code>SeguridadConfig</code> con <code>securityFilterChain</code>, rutas públicas de Swagger y actuator, <code>@EnableMethodSecurity</code>; <code>JwtAuthenticationFilter</code> y el mapeo de la claim <code>roles</code> a <code>ROLE_*</code>',
           'con token ADMINISTRADOR la escritura pasa; con CLIENTE responde 403; sin token, 401', ['PA-06'], HECHO),
         T('F4-T2', 'Configuración de caché',
           '<code>CacheConfig</code> con <code>@EnableCaching</code>, <code>CaffeineCacheManager</code>, la caché <code>productos</code> y <code>ttl</code> de 10 minutos',
           'dos consultas seguidas del mismo código llegan una sola vez al repositorio', ['PA-02', 'RN-06'], HECHO),
         T('F4-T3', 'Anotaciones de caché en el servicio',
           '<code>@Cacheable("productos")</code> en <code>consultarPorCodigo</code> y <code>listar</code>; <code>@CacheEvict(allEntries = true)</code> en registrar, actualizar, desactivar y reactivar',
           'tras un PUT la siguiente consulta devuelve el valor nuevo y no el de la caché', ['PA-02'], HECHO),
         T('F4-T4', 'Publicador de eventos',
           '<code>KafkaEventoPublisher</code> con <code>KafkaTemplate&lt;String, Evento&gt;</code>, topic <code>productos.eventos</code> por configuración, bean <code>NewTopic</code> y publicación después del commit',
           'al desactivar un producto activo sale un mensaje con <code>id</code>, <code>codigoProducto</code>, <code>ocurridoEn</code> y el <code>correlationId</code> del MDC, con clave <code>codigoProducto</code>', ['COM-02', 'RT-03'], HECHO),
         T('F4-T5', 'Prueba del publicador',
           '<code>KafkaEventoPublisherIT</code> con Testcontainers Kafka',
           'el mensaje llega al topic con los cuatro campos y la clave; desactivar un producto ya inactivo no publica nada', ['COM-02', 'PA-09'], HECHO),
     ]},

    # ------------------------------------------------------------------ F5
    {'id': 'F5', 'b': 'b3', 'nombre': 'ms-solicitudes: dominio',
     'objetivo': 'El agregado <code>Solicitud</code>, la instantánea del producto consultado y el validador con su orden estable de motivos. Se prueba sin Spring, igual que el dominio del catálogo.',
     'deps': ['F0'], 'reqs': ['SOL-01', 'SOL-02', 'RN-01', 'RN-02', 'RN-03', 'RT-04'], 'spec': '§4.2, §6.2',
     'puerta': '<code>ValidadorSolicitudTest</code> y <code>SolicitudTest</code> verdes',
     'tareas': [
         T('F5-T1', 'Objetos de valor locales',
           '<code>DocumentoCliente</code>, <code>Monto</code>, <code>Moneda</code>, <code>CodigoProducto</code> y <code>TasaInteres</code> como copias propias, sin librería compartida',
           '<code>DocumentoCliente</code> admite de 6 a 20 caracteres alfanuméricos y el resto replica las reglas de ms-productos', ['RN-01', 'RN-02', 'PA-01'], HECHO),
         T('F5-T2', 'Instantánea del producto',
           '<code>ProductoConsultado</code> con <code>cubreMonto(importe)</code> y <code>monedaCoincide(moneda)</code>',
           'un importe igual al mínimo cubre, y la moneda se compara con el texto que devolvió el catálogo', ['COM-01'], HECHO),
         T('F5-T3', 'Agregado Solicitud',
           '<code>Solicitud</code> con <code>crear</code>, <code>aprobar</code>, <code>rechazar</code>, <code>estaPendiente</code>, <code>esDelProducto</code>, <code>actualizarInstantanea</code> y <code>exigirEstadoPendiente</code>',
           '<code>crear</code> deja PENDIENTE sin motivo; aprobar o rechazar sobre un estado final lanza <code>SolicitudNoPendienteException</code>; <code>actualizarInstantanea</code> admite null', ['SOL-01', 'SOL-02'], HECHO),
         T('F5-T4', 'Validador de solicitudes',
           '<code>ValidadorSolicitud</code> como componente sin estado, con <code>validar(producto, monto, moneda)</code> devolviendo <code>Optional&lt;MotivoRechazo&gt;</code>',
           'el orden es el de §4.2 (producto nulo, inactivo, moneda y monto) y devuelve vacío cuando todo cumple', ['COM-01', 'RN-03'], HECHO),
         T('F5-T5', 'Enums y pruebas de dominio',
           '<code>EstadoSolicitud</code> con <code>esFinal()</code>, <code>MotivoRechazo</code> con sus cinco valores, <code>ValidadorSolicitudTest</code> y <code>SolicitudTest</code>',
           'las 7 pruebas de §12.2 pasan, incluido el orden de motivos y el importe exacto al mínimo', ['RT-04'], HECHO),
     ]},

    # ------------------------------------------------------------------ F6
    {'id': 'F6', 'b': 'b3', 'nombre': 'ms-solicitudes: persistencia e idempotencia',
     'objetivo': 'Las tablas <code>solicitud</code> y <code>evento_procesado</code>, el índice único parcial de RN-05 y las dos piezas que no se pueden hacer con JPA de libro: el UPDATE masivo que sube <code>version</code> y el INSERT que no falla con un evento repetido.',
     'deps': ['F5'], 'reqs': ['RN-05', 'RT-02', 'PA-04', 'DIA-02'], 'spec': '§8.1, §8.2, §8.3',
     'puerta': '<code>SolicitudJpaAdapterIT</code> verde con las restricciones y el índice parcial',
     'tareas': [
         T('F6-T1', 'Migración V1 de solicitudes',
           '<code>V1__crear_solicitud.sql</code> con las tablas <code>solicitud</code> y <code>evento_procesado</code> y los 5 CHECK de §8.1',
           'Flyway aplica sobre una base vacía y el esquema coincide con la figura 2 del modelo de datos', ['DIA-02', 'RT-02'], HECHO),
         T('F6-T2', 'Índices de solicitud',
           '<code>V2__indice_pendiente.sql</code> con <code>ux_solicitud_pendiente</code> (único parcial), <code>ix_solicitud_documento</code> e <code>ix_solicitud_producto</code>',
           'dos PENDIENTE del mismo documento y código fallan por el índice, y una APROBADA convive con una PENDIENTE', ['RN-05'], HECHO),
         T('F6-T3', 'Entidad con instantánea incrustada',
           '<code>SolicitudEntity</code> con <code>@Version</code> y <code>@Embedded ProductoConsultadoEmbeddable</code> con las cinco columnas <code>producto_*</code> anulables',
           'con instantánea nula el viaje de ida y vuelta devuelve null, y con datos devuelve el objeto de valor completo', ['PA-01'], HECHO),
         T('F6-T4', 'Repositorio y adaptador',
           '<code>SolicitudJpaRepository</code> con <code>existsByDocumentoAndCodigoProductoAndEstado</code>, <code>findByDocumentoOrderByCreadoEnDesc</code> y el UPDATE masivo con <code>s.version = s.version + 1</code>; <code>SolicitudJpaAdapter</code> traduce <code>ux_solicitud_pendiente</code> a 409',
           '<code>rechazarPendientes</code> devuelve las filas afectadas y sube <code>version</code> en cada una', ['RN-05'], HECHO),
         T('F6-T5', 'Idempotencia en la base',
           '<code>EventoProcesado</code> y <code>EventoProcesadoRepository.insertarSiNoExiste</code> con <code>insert … on conflict (evento_id) do nothing</code>',
           'dos inserciones del mismo evento dejan una sola fila y la segunda devuelve 0', ['PA-04'], HECHO),
     ]},

    # ------------------------------------------------------------------ F7
    {'id': 'F7', 'b': 'b3', 'nombre': 'ms-solicitudes: cliente REST y resiliencia',
     'objetivo': 'La llamada al catálogo con su contrato: 2 s de espera, dos reintentos, circuit breaker por fuera y un fallback que se convierte en 503. Es la parte que exige COM-01, COM-03 y PA-03.',
     'deps': ['F5'], 'reqs': ['COM-01', 'COM-03', 'PA-03', 'PA-07', 'RT-04'], 'spec': '§10.2, §3.3, §3.4',
     'puerta': '<code>ProductoClienteRestTest</code> verde con <code>MockRestServiceServer</code>',
     'tareas': [
         T('F7-T1', 'Cliente del catálogo',
           '<code>ProductoClienteRest</code> con <code>RestClient</code>, URL base <code>productos.catalogo.url</code>, espera de 2 s y <code>obtenerProducto(codigo)</code>',
           '200 devuelve <code>ProductoConsultado</code>, 404 devuelve null y 5xx o timeout lanzan <code>CatalogoNoDisponibleException</code>', ['COM-01', 'COM-03'], HECHO),
         T('F7-T2', 'Configuración de resiliencia',
           '<code>ResilienciaConfig</code> con <code>circuitBreakerFactory</code> y <code>retryRegistry</code>; instancia <code>catalogo</code> con los valores de §10.2 (ventana de 10 llamadas, 50 %, 30 s abierto, 3 sondas, 3 intentos)',
           'el circuit breaker envuelve al reintento: la ventana cuenta llamadas lógicas y no intentos', ['PA-03'], HECHO),
         T('F7-T3', 'Fallback y traducción a 503',
           '<code>fallback(codigo, ex)</code>, que lanza <code>CatalogoNoDisponibleException</code>, y su traducción a 503 en el manejador de errores',
           'con el circuito abierto no sale ninguna petición y la respuesta es 503 con mensaje y <code>correlationId</code>', ['COM-03', 'RT-07'], HECHO),
         T('F7-T4', 'Correlación y token en la llamada saliente',
           '<code>CorrelationIdInterceptor</code>, que añade <code>X-Correlation-Id</code> desde el MDC, y el reenvío de la cabecera <code>Authorization</code>',
           'el catálogo recibe las dos cabeceras y el <code>X-Correlation-Id</code> de la respuesta coincide con el de la petición original', ['PA-07', 'PA-06'], HECHO),
         T('F7-T5', 'Prueba del cliente',
           '<code>ProductoClienteRestTest</code> con <code>MockRestServiceServer</code>',
           'cubre 200, 404, 500, timeout y circuito abierto; es la prueba que simula la respuesta del otro microservicio', ['RT-04', 'PA-03'], HECHO),
     ]},

    # ------------------------------------------------------------------ F8
    {'id': 'F8', 'b': 'b3', 'nombre': 'ms-solicitudes: aplicación, web y seguridad',
     'objetivo': 'Los casos de uso de crear, aprobar, consultar y listar, con la revalidación del catálogo al aprobar, más las cuatro rutas de §5.6 a §5.9 y la misma seguridad y el mismo JSON de error que el otro servicio.',
     'deps': ['F6', 'F7'], 'reqs': ['SOL-01', 'SOL-02', 'SOL-03', 'PA-06', 'RT-07'], 'spec': '§5.6–5.9, §7.1, §7.2',
     'puerta': '<code>GestionSolicitudesServicioTest</code> y <code>SolicitudControllerTest</code> verdes',
     'tareas': [
         T('F8-T1', 'Caso de uso crear',
           '<code>GestionSolicitudesServicio.crear</code>: valida el documento, comprueba <code>existePendiente</code> antes de llamar al catálogo, consulta, valida y guarda PENDIENTE o RECHAZADA con motivo',
           'los seis casos de creación de §12.2 pasan, incluido el 409 sin llamada al catálogo y el 503 sin guardar', ['SOL-01', 'RN-05', 'COM-01', 'COM-03'], PEND),
         T('F8-T2', 'Caso de uso aprobar',
           '<code>aprobar(id, asesor)</code>: exige PENDIENTE, revalida el catálogo, actualiza la instantánea y aprueba o rechaza según <code>validar</code>',
           'si al revalidar aparece un motivo, la solicitud queda RECHAZADA con ese motivo y la respuesta es 200', ['SOL-02'], PEND),
         T('F8-T3', 'Consultas',
           '<code>consultar(id)</code> y <code>listarPorCliente(documento, pagina)</code> en transacciones de solo lectura',
           'una solicitud inexistente da 404 y el listado sale ordenado por fecha de creación descendente', ['SOL-03'], PEND),
         T('F8-T4', 'Controlador de solicitudes',
           '<code>SolicitudController</code> con las cuatro rutas, <code>@PreAuthorize</code> y los DTO <code>CrearSolicitudRequest</code> y <code>SolicitudResponse</code>',
           'los códigos y cuerpos de §5.6 a §5.9 se cumplen, incluido el 201 con el estado resultante', ['SOL-01', 'SOL-02', 'SOL-03'], PEND),
         T('F8-T5', 'Seguridad, errores y correlación del servicio',
           '<code>SeguridadConfig</code>, <code>JwtAuthenticationFilter</code>, <code>CorrelationIdFilter</code> y <code>ManejadorErrores</code> con el mismo JSON que ms-productos',
           'CLIENTE en la aprobación recibe 403, ASESOR 200, y un 409 devuelve los tres campos', ['PA-06', 'PA-07', 'RT-07'], PEND),
         T('F8-T6', 'Pruebas de servicio y controlador',
           '<code>GestionSolicitudesServicioTest</code> (9 casos) y <code>SolicitudControllerTest</code>',
           'pasan, y en el caso duplicado se verifica que el catálogo no se llamó', ['RT-04'], PEND),
     ]},

    # ------------------------------------------------------------------ F9
    {'id': 'F9', 'b': 'b3', 'nombre': 'ms-solicitudes: consumo del evento',
     'objetivo': 'El extremo consumidor de COM-02: llega <code>ProductoDesactivado</code>, se registra una sola vez y las solicitudes pendientes de ese producto pasan a RECHAZADA con motivo <code>PRODUCTO_DESACTIVADO</code>.',
     'deps': ['F6', 'F8'], 'reqs': ['COM-02', 'PA-04'], 'spec': '§7.3, §9',
     'puerta': '<code>ProductoDesactivadoListenerIT</code> verde, incluido el reenvío',
     'tareas': [
         T('F9-T1', 'Mensaje propio del consumidor',
           '<code>EventoProductoDesactivado</code> y la configuración del consumidor: <code>JsonDeserializer</code> sin cabeceras de tipo, grupo <code>ms-solicitudes</code> y paquetes de confianza',
           'un JSON con los cuatro campos publicado en el topic se deserializa a ese record', ['COM-02'], PEND),
         T('F9-T2', 'Tienda de idempotencia',
           '<code>IdempotenciaStore.procesarUnaVez(eventoId, productoId, accion)</code> sobre <code>insertarSiNoExiste</code>',
           'si el insert devuelve 0 filas la acción no se ejecuta y el reenvío no cambia nada', ['PA-04'], PEND),
         T('F9-T3', 'Escucha del evento',
           '<code>ProductoDesactivadoListener.onProductoDesactivado(evento)</code>: escribe el <code>correlationId</code> en el MDC y ejecuta el rechazo dentro de <code>procesarUnaVez</code>',
           'el insert en <code>evento_procesado</code> y el update de las pendientes se confirman juntos o no se confirma ninguno', ['COM-02', 'PA-04', 'PA-07'], PEND),
         T('F9-T4', 'Rechazo masivo en el caso de uso',
           '<code>rechazarPendientes(codigo, eventoId)</code> transaccional, que llama al repositorio y devuelve las filas afectadas',
           'solo cambia solicitudes PENDIENTE de ese código; las APROBADA y RECHAZADA quedan intactas', ['COM-02'], PEND),
         T('F9-T5', 'Prueba de integración del consumo',
           '<code>ProductoDesactivadoListenerIT</code> con Testcontainers PostgreSQL y Kafka',
           'un evento rechaza las pendientes con <code>PRODUCTO_DESACTIVADO</code> y el reenvío del mismo evento deja una sola fila en <code>evento_procesado</code>', ['PA-04', 'PA-09'], PEND),
     ]},

    # ------------------------------------------------------------------ F10
    {'id': 'F10', 'b': 'b4', 'nombre': 'api-gateway',
     'objetivo': 'La entrada única: dos rutas por prefijo y un filtro que valida el token y decide el rol antes de que la petición llegue al servicio. Se puede construir en paralelo con B2 y B3; se prueba cuando F3 y F8 están en pie.',
     'deps': ['F0'], 'reqs': ['PA-05', 'PA-06', 'PA-07', 'PA-08'], 'spec': '§1, §3.3, §14.2',
     'puerta': 'las nueve rutas responden por el 8080 con los códigos de rol de §5',
     'tareas': [
         T('F10-T1', 'Rutas del gateway',
           '<code>RutasGateway</code> en <code>application.yml</code>: <code>/api/productos/**</code> a <code>http://ms-productos:8081</code> y <code>/api/solicitudes/**</code> a <code>http://ms-solicitudes:8082</code>',
           'una petición a <code>/api/productos</code> por el 8080 llega al servicio y devuelve su respuesta', ['PA-05'], PEND),
         T('F10-T2', 'Filtro global de JWT',
           '<code>JwtGlobalFilter</code>: valida firma HS256, vigencia y emisor; 401 si falta o no vale; regla de rol por prefijo y método; 403 si el rol no alcanza',
           'la matriz de roles de §5 se cumple en el gateway, antes de llegar al servicio', ['PA-06'], PEND),
         T('F10-T3', 'Propagación de cabeceras',
           'el gateway reenvía <code>Authorization</code> y <code>X-Correlation-Id</code>, y genera el identificador si el cliente no lo manda',
           'la respuesta trae el mismo <code>X-Correlation-Id</code> que entró y el servicio lo ve en su MDC', ['PA-07'], PEND),
         T('F10-T4', 'Documentación y salud',
           'springdoc con la especificación agregada de los dos servicios en <code>/swagger-ui.html</code> y <code>/actuator/health</code>',
           'el Swagger del gateway lista las nueve rutas y el health responde UP', ['PA-08'], PEND),
     ]},

    # ------------------------------------------------------------------ F11
    {'id': 'F11', 'b': 'b4', 'nombre': 'frontend Angular',
     'objetivo': 'La SPA de PA-11: catálogo con filtros, formulario de solicitud y el interceptor que pone el token y el identificador de correlación en cada llamada. Sin pantalla de login: el token se carga en <code>sessionStorage</code>.',
     'deps': ['F10'], 'reqs': ['PA-11', 'PA-06', 'PA-07'], 'spec': '§13',
     'puerta': 'el catálogo y el formulario funcionan en el navegador contra el compose',
     'tareas': [
         T('F11-T1', 'Proyecto Angular y rutas',
           'proyecto en <code>frontend/</code> con <code>proxy.conf.json</code>, rutas <code>/catalogo</code> y <code>/solicitudes/nueva/:codigo</code> y redirección al catálogo',
           '<code>ng serve</code> levanta en 4200 y las llamadas a <code>/api</code> salen hacia el gateway', ['PA-11'], PEND),
         T('F11-T2', 'Modelos y servicios HTTP',
           '<code>Producto</code>, <code>Solicitud</code> y <code>FiltroCatalogo</code>; <code>ProductoService</code> con <code>listar</code> y <code>obtener</code>; <code>SolicitudService</code> con <code>crear</code> y <code>listar</code>',
           'los campos coinciden con los JSON de §5 y el proyecto compila', ['PA-11'], PEND),
         T('F11-T3', 'Interceptor y sesión',
           '<code>AuthInterceptor</code>, que añade <code>Authorization: Bearer</code> y <code>X-Correlation-Id</code>; token en <code>sessionStorage</code> con clave <code>token</code>',
           'cada llamada sale con las dos cabeceras y siempre hacia <code>/api</code>', ['PA-06', 'PA-07'], PEND),
         T('F11-T4', 'Pantalla de catálogo',
           '<code>CatalogoComponent</code> con <code>productos</code>, <code>filtro</code>, <code>ngOnInit</code>, <code>buscar</code> y <code>abrirSolicitud</code>',
           'lista los productos activos, filtra y navega al formulario con el código elegido', ['PRD-03'], PEND),
         T('F11-T5', 'Formulario de solicitud',
           '<code>SolicitudFormComponent</code> con <code>form</code>, <code>enviando</code>, <code>enviar</code> y <code>manejarError</code>',
           'muestra PENDIENTE, RECHAZADA con su motivo y los errores 400, 409 y 503 con mensaje legible y <code>correlationId</code>', ['SOL-01', 'RT-07'], PEND),
     ]},

    # ------------------------------------------------------------------ F12
    {'id': 'F12', 'b': 'b4', 'nombre': 'contenedores y docker compose',
     'objetivo': 'Los siete contenedores y el arranque ordenado de RT-06. Al terminar esta fase, <code>docker compose up --build</code> es la única instrucción que necesita quien evalúa (ENT-06).',
     'deps': ['F3', 'F8', 'F9', 'F10', 'F11'], 'reqs': ['RT-06', 'VER-02', 'COM-02'], 'spec': '§14.1',
     'puerta': '<code>docker compose up --build</code> deja los siete contenedores sanos y la prueba de humo pasa',
     'tareas': [
         T('F12-T1', 'Imágenes de los servicios',
           '<code>Dockerfile</code> multi-etapa en los tres módulos Java (maven 3.9 con JDK 17 para compilar, JRE 17 alpine para ejecutar) y en <code>frontend</code> (node 20 alpine y nginx 1.27 alpine)',
           'cada imagen construye con <code>docker build</code> y el contenedor arranca', ['RT-06'], PEND),
         T('F12-T2', 'docker-compose completo',
           'siete servicios con healthchecks, <code>depends_on</code> con condición de sano, volúmenes <code>pg-productos</code>, <code>pg-solicitudes</code> y <code>kafka-data</code>, y solo 4200 y 8080 publicados',
           '<code>docker compose config</code> valida y los siete contenedores quedan sanos', ['RT-06'], PEND),
         T('F12-T3', 'Kafka en KRaft y creación del topic',
           'broker <code>apache/kafka</code> de un nodo con auto-creación desactivada y el bean <code>NewTopic</code> en ms-productos',
           'el topic <code>productos.eventos</code> existe al arrancar y el consumidor recibe lo que publica ms-productos', ['COM-02'], PEND),
         T('F12-T4', 'nginx del frontend',
           '<code>nginx.conf</code> con <code>try_files $uri $uri/ /index.html</code> y <code>location /api/</code> hacia <code>http://api-gateway:8080</code>',
           'recargar <code>/catalogo</code> en el navegador no da 404 y las llamadas a <code>/api</code> llegan al gateway', ['PA-11', 'PA-05'], PEND),
         T('F12-T5', 'Prueba de humo del compose',
           'guion de comprobaciones con <code>curl</code>: crear producto, consultarlo, crear una solicitud PENDIENTE y otra RECHAZADA, aprobar, desactivar y ver el rechazo por evento',
           'las llamadas devuelven los códigos esperados y <code>docker compose down -v &amp;&amp; docker compose up --build</code> repite el resultado desde cero', ['VER-02', 'VER-03', 'RT-06'], PEND),
     ]},

    # ------------------------------------------------------------------ F13
    {'id': 'F13', 'b': 'b5', 'nombre': 'pruebas de integración y cobertura',
     'objetivo': 'Lo que no se puede probar con dobles: PostgreSQL de verdad para las restricciones y Kafka de verdad para el mensaje. Testcontainers y JaCoCo son PA-09.',
     'deps': ['F2', 'F4', 'F6', 'F9'], 'reqs': ['PA-09', 'RT-04'], 'spec': '§12',
     'puerta': '<code>mvn verify</code> verde en los dos servicios y reporte de JaCoCo generado',
     'tareas': [
         T('F13-T1', 'Testcontainers y failsafe',
           'dependencias de Testcontainers y <code>maven-failsafe-plugin</code>, para que <code>*IT</code> corra en <code>verify</code> y <code>*Test</code> en <code>test</code>',
           '<code>mvn verify</code> ejecuta unitarias y de integración en los dos servicios', ['PA-09', 'RT-04'], PEND),
         T('F13-T2', 'Integración de persistencia',
           '<code>ProductoJpaAdapterIT</code> y <code>SolicitudJpaAdapterIT</code>',
           'cubren los CHECK, el índice único parcial y el incremento de <code>version</code> en el update masivo', ['PA-09', 'RN-05'], PEND),
         T('F13-T3', 'Integración de mensajería',
           '<code>KafkaEventoPublisherIT</code> y <code>ProductoDesactivadoListenerIT</code>',
           'cubren los cuatro campos, la clave del mensaje y el reenvío idempotente', ['PA-04', 'PA-09'], PEND),
         T('F13-T4', 'Cobertura',
           '<code>jacoco-maven-plugin</code> con <code>prepare-agent</code> y <code>report</code> en <code>verify</code>',
           'el reporte queda en <code>target/site/jacoco/index.html</code> y el README lo enlaza', ['PA-09'], PEND),
     ]},

    # ------------------------------------------------------------------ F14
    {'id': 'F14', 'b': 'b5', 'nombre': 'pipeline de integración continua',
     'objetivo': 'Que las pruebas corran solas en cada push. Es PA-10, el punto adicional que el PDF marca como opcional; va después de F13 porque el pipeline ejecuta lo que F13 dejó verde.',
     'deps': ['F11', 'F13'], 'reqs': ['PA-10'], 'spec': '§12, §14.3',
     'puerta': 'el workflow termina en verde en GitHub Actions',
     'tareas': [
         T('F14-T1', 'Workflow de integración continua',
           '<code>.github/workflows/ci.yml</code> con <code>mvn -B verify</code> en los dos servicios y <code>npm test</code> en el frontend',
           'corre en cada push y falla si una prueba falla', ['PA-10'], PEND),
         T('F14-T2', 'Pruebas del frontend',
           'al menos una prueba de servicio o de componente para <code>ProductoService</code> o <code>CatalogoComponent</code>',
           '<code>npm test</code> corre en local y en el pipeline', ['PA-10', 'RD-05'], PEND),
     ]},

    # ------------------------------------------------------------------ F15
    {'id': 'F15', 'b': 'b5', 'nombre': 'README, Postman y supuestos',
     'objetivo': 'Los ocho puntos de RD-01 a RD-08. Es la única puerta de entrada que tiene quien evalúa: si el README no basta, el resto no se mira (ENT-06).',
     'deps': ['F12'], 'reqs': ['RD-01', 'RD-02', 'RD-03', 'RD-04', 'RD-05', 'RD-06', 'RD-07', 'RD-08', 'ENT-06', 'VER-04', 'VER-05'], 'spec': '§14.3',
     'puerta': 'una persona con Git y Docker sigue el README y llega a la SPA sin preguntar',
     'tareas': [
         T('F15-T1', 'README: solución y decisiones',
           'RD-01 con Kafka frente a RabbitMQ, dos bases, el índice parcial de RN-05, gateway y doble capa, e instantánea del producto',
           'cada decisión dice también qué alternativa se descartó y por qué', ['RD-01'], PEND),
         T('F15-T2', 'README: requisitos, arranque y puertos',
           'RD-02, RD-03 y RD-04: Docker con Compose v2, <code>cp .env.example .env</code>, <code>docker compose up --build</code>, URLs, usuarios de prueba con token y cómo regenerarlo',
           'alguien con Git y Docker sigue el README en una máquina limpia y llega a la SPA', ['RD-02', 'RD-03', 'RD-04', 'ENT-06'], PEND),
         T('F15-T3', 'README: pruebas, ejemplos y adicionales',
           'RD-05, RD-06 y RD-07: comandos de prueba, colección <code>postman/banco-tecnica.postman_collection.json</code> con variable <code>token</code> y PA-01 a PA-11 con una línea y dónde verlo',
           'la colección importa en Postman y corre de arriba abajo contra el compose', ['RD-05', 'RD-06', 'RD-07'], PEND),
         T('F15-T4', 'README: supuestos, mejoras y diagramas',
           'RD-08 con los supuestos de §16 y los de cada página, qué se mejoraría con más tiempo, y los tres diagramas (más la vista de despliegue) enlazados o copiados a <code>docs/diagramas/</code>',
           'DIA-01, DIA-02 y DIA-03 son alcanzables desde el README y los supuestos coinciden con la especificación', ['RD-08', 'VER-05'], PEND),
     ]},

    # ------------------------------------------------------------------ F16
    {'id': 'F16', 'b': 'b5', 'nombre': 'cierre: verificación y entrega',
     'objetivo': 'Repasar la lista de verificación con evidencia, cruzar el código contra el diseño y entregar. Es la fase que evita que un requisito cumplido se pierda por no poder demostrarlo.',
     'deps': ['F13', 'F14', 'F15'], 'reqs': ['VER-01', 'VER-02', 'VER-03', 'VER-04', 'VER-05', 'VER-06'], 'spec': '§15, §16',
     'puerta': 'la lista VER-01 a VER-06 está marcada con evidencia y el tag v1.0.0 existe',
     'tareas': [
         T('F16-T1', 'Repaso de la lista de verificación',
           'checklist de VER-01 a VER-06 con la evidencia de cada punto: compilación, compose desde cero, pruebas, diagramas, README y secretos',
           'cada punto tiene un comando o un enlace que lo demuestra', ['VER-01', 'VER-02', 'VER-03', 'VER-04', 'VER-05', 'VER-06'], PEND),
         T('F16-T2', 'Revisión de coherencia con el diseño',
           'cruce de nombres, rutas, estados, códigos de error y tablas contra las páginas y la especificación',
           'no hay nombres renombrados y las diferencias son solo las declaradas en §16.1', ['DIA-01', 'DIA-02', 'DIA-03'], PEND),
         T('F16-T3', 'Datos de demostración',
           'script o instrucciones que dejan cinco productos (uno por tipo) y solicitudes en los tres estados',
           'tras el arranque el catálogo y los listados se ven poblados para la demostración', ['RD-06'], PEND),
         T('F16-T4', 'Limpieza del repositorio',
           'revisión de <code>git status</code>, sin <code>target/</code>, <code>node_modules/</code>, <code>.env</code> ni capturas temporales versionadas',
           'el repositorio queda con lo justo y los commits cuentan el avance', ['ENT-03', 'ENT-05', 'VER-06'], PEND),
         T('F16-T5', 'Entrega',
           'tag <code>v1.0.0</code>, README con el enlace al repositorio y comprobación final de la fecha límite',
           'el repositorio es clonable y <code>docker compose up --build</code> funciona desde cero en un equipo limpio', ['VER-01', 'VER-02', 'PC-01'], PEND),
     ]},
]


# El detalle técnico (plan_detalle.py) y el avance de cada tarea se pegan a la ficha:
# t['d'] es el texto de la columna «Detalle técnico» y t['a'] el porcentaje 0..100.
_AVANCE_POR_ESTADO = {HECHO: 100, CURSO: 50, PEND: 0}
for _f in FASES:
    for _t in _f['tareas']:
        _t['d'] = DETALLE[_t['id']]
        _t['a'] = AVANCE.get(_t['id'], _AVANCE_POR_ESTADO[_t['s']])


# Cada avance es una fila. La primera es la publicación de este plan.
BITACORA = [
    {'f': '2026-12-28', 'fase': 'F0',
     'a': 'Se publica el plan: 17 fases, 81 tareas, tablero de avance, orden de dependencias, trazabilidad y bitácora. F0-T1 pasa a hecho; el resto queda pendiente.',
     'e': 'docs/plan-implementacion.html · docs/plan-implementacion.md'},
    {'f': '2026-12-28', 'fase': 'F0',
     'a': 'Se crea el esqueleto del monorepo: carpetas api-gateway, ms-productos, ms-solicitudes, frontend, postman y docs/diagramas; en los tres módulos Java, el paquete base (com.banca.tecnica.gateway, productos y solicitudes), src/main/resources y src/test/java; en los dos servicios, resources/db/migration. El .gitignore cubre target/, build/, node_modules/, dist/, .angular/, .env, .idea/, *.iml, __pycache__ y *.pyc. F0-T2 pasa a hecho; el tablero queda en 2/81.',
     'e': 'commit a707357 · .gitignore · docs/diagramas/'},
    {'f': '2026-12-28', 'fase': 'F0',
     'a': 'Se crean los tres pom.xml: ms-productos y ms-solicitudes con spring-boot-starter-parent 3.5.16, java.version 17 y las dependencias de §3.1 (web, data-jpa, validation, security, oauth2-resource-server, actuator, cache, caffeine, spring-kafka, postgresql, flyway-core, flyway-database-postgresql, springdoc 2.8.13); ms-solicitudes añade resilience4j-spring-boot3 2.4.0; el gateway importa el BOM Spring Cloud 2025.0.3 y usa spring-cloud-starter-gateway 4.3.5, oauth2-resource-server, actuator y springdoc-openapi-starter-webflux-ui. mvn -q -DskipTests package produce un jar en los tres módulos y dependency:tree sale sin conflictos. F0-T3 pasa a hecho; el tablero queda en 3/81. La especificación §3.1 se actualizó a Spring Boot 3.5.16 y Spring Cloud 2025.0.3.',
     'e': 'commit d0ada68 · ms-productos/pom.xml · ms-solicitudes/pom.xml · api-gateway/pom.xml'},
    {'f': '2026-12-29', 'fase': 'F0',
     'a': 'Se escriben los tres application.yml con los valores de §14.2: puertos 8081, 8082 y 8080; datasource hacia db-productos y db-solicitudes con usuario y contraseña por entorno; Flyway activo; Kafka en kafka:9092 con productor idempotente en ms-productos y consumidor con grupo ms-solicitudes en ms-solicitudes; caché Caffeine productos (600 s); resilience4j instancia catalogo; jwt.secret y jwt.issuer por entorno; actuator health,info; springdoc en /swagger-ui.html; patrón de log con %X{correlationId}. Los tres YAML se validaron por script (56 comprobaciones, 0 fallos) y viajan dentro del jar. F0-T4 queda en curso al 70 %: el arranque con mvn spring-boot:run no se puede comprobar hasta que exista la clase main (F3, F8, F10).',
     'e': 'commit cb17f81 · ms-productos/src/main/resources/application.yml · ms-solicitudes/src/main/resources/application.yml · api-gateway/src/main/resources/application.yml'},
    {'f': '2026-12-29', 'fase': 'F0',
     'a': 'Se crea .env.example en la raíz con POSTGRES_USER, POSTGRES_PASSWORD, JWT_SECRET (43 caracteres, por encima del mínimo de 32 de HS256) y JWT_ISSUER, con el uso comentado (cp .env.example .env). Comprobado: git check-ignore confirma que .env está ignorado y .env.example no, git ls-files no lista ningún .env, y ninguno de los valores de ejemplo aparece en los tres application.yml ni en los tres pom.xml. F0-T5 pasa a hecho; el tablero queda en 4/81 con F0-T4 todavía en curso al 70 %.',
     'e': 'commit 401eaeb · .env.example · .gitignore'},
    {'f': '2026-12-29', 'fase': 'F1',
     'a': 'Fase F1 completa (F1-T1 a F1-T5): se escribe el dominio de ms-productos con 23 archivos y 837 líneas. En domain.model, los objetos de valor CodigoProducto, TasaInteres, Monto y los enums Moneda, TipoProducto (admite) y EstadoProducto, los records RegistrarProductoCmd, ActualizarProductoCmd y FiltroProducto, y el agregado Producto (registrar, rehidratar, actualizar, desactivar, reactivar, estaActivo). En domain.exception, ErrorDeNegocio con codigo, mensaje y HttpStatus y sus cinco hijas (400, 404 y tres 409). En domain.port, GestionProductosUseCase, ProductoRepository, ProductoEventoPublisher y el record Evento. ProductoTest con las 9 pruebas de §12.1 en verde (mvn -q test -Dtest=ProductoTest: 9, 0 fallos). domain.model tiene 0 imports de Spring ni de JPA; domain.port usa Page y Pageable y domain.exception usa HttpStatus porque así lo publican §4.1 y §3.2 (deuda 11 de §16.2; la puerta de F1 se precisó en consecuencia). Tablero: 9/81 hechas, 1 en curso, 70 % global; F1 5/5 · 100 %.',
     'e': 'commit 66f3242 · ms-productos/src/main/java/com/banca/tecnica/productos/domain/ · ms-productos/src/test/java/com/banca/tecnica/productos/domain/model/ProductoTest.java'},
    {'f': '2026-12-29', 'fase': 'F2',
     'a': 'Fase F2 completa (F2-T1 a F2-T5): persistencia de ms-productos. V1__crear_producto.sql con las 12 columnas y las 7 restricciones de §8.1; ProductoEntity con codigo y tipo updatable=false, enums STRING, @Version y longitudes explícitas; ProductoMapper estático en los dos sentidos (aDominio usa Producto.rehidratar); ProductoEspecificaciones con una Specification por criterio no nulo combinadas con and; ProductoJpaRepository con findByCodigo y existsByCodigo; ProductoJpaAdapter con saveAndFlush y traducción de uq_producto_codigo a CodigoDuplicadoException, y orden por codigo por defecto si el Pageable no trae sort. ProductoJpaAdapterIT: 4 pruebas contra PostgreSQL 16 con Testcontainers y Flyway real (guardar y buscar, código duplicado 409, bloqueo optimista con dos versiones iguales y filtros, paginación y orden), 0 fallos en 15,7 s. Tablero: 14/81 hechas, 1 en curso, 18 % global; F2 5/5 · 100 %.',
     'e': 'commit e1fd4cb · V1__crear_producto.sql · infrastructure/persistence/ · ProductoJpaAdapterIT'},
    {'f': '2026-12-29', 'fase': 'F3',
     'a': 'Fase F3 completa (F3-T1 a F3-T6): aplicación y web de ms-productos, 12 archivos y 928 líneas. GestionProductosServicio con @Transactional/readOnly, @Cacheable y @CacheEvict en la caché productos, 409 CODIGO_DUPLICADO antes de guardar, 409 VERSION_DESACTUALIZADA comparando version, evento solo si el producto estaba activo (con correlationId del MDC) y reactivar() sin ruta. DTOs en infrastructure/web/dto: ProductoRequest, ProductoActualizarRequest, ProductoResponse, PaginaRespuesta y ErrorRespuesta; ProductoWebMapper; ProductoController con las cinco rutas, @PreAuthorize por método y estado forzado a ACTIVO para quien no es ADMINISTRADOR; ManejadorErrores con el mismo ErrorRespuesta de tres campos para ErrorDeNegocio, validación, JSON ilegible, uq_producto_codigo y bloqueo optimista; CorrelationIdFilter con HEADER y MDC. Se añade ProductosApplication (@SpringBootApplication). ProductoControllerTest: 11 pruebas con @WebMvcTest y seguridad simulada, 0 fallos; suite mvn test: 20 pruebas (9 + 11), 0 fallos; el IT de persistencia sigue en 4, 0 fallos. Tablero: 20/81 hechas, 1 en curso, 26 % global; F3 6/6 · 100 %.',
     'e': 'commit 49a4e12 · application/GestionProductosServicio.java · infrastructure/web/ · ProductoControllerTest'},
    {'f': '2026-12-29', 'fase': 'F4',
     'a': 'Fase F4 completa (F4-T1 a F4-T5): seguridad, caché y eventos de ms-productos. En infrastructure/config: SeguridadConfig (securityFilterChain sin sesión ni CSRF, rutas públicas de Swagger, health e info, @EnableMethodSecurity, JwtDecoder HS256 con jwt.secret y jwt.issuer, 401 NO_AUTENTICADO y 403 SIN_PERMISO con ErrorRespuesta y el correlationId del MDC), JwtAuthenticationFilter (claim roles a ROLE_*, sin registro doble como filtro de servlet), RolUsuario y CacheConfig (@EnableCaching, CaffeineCacheManager, caché productos, 1000 entradas, ttl de 10 min). En infrastructure/messaging: KafkaEventoPublisher (KafkaTemplate de clave String y valor Evento, envío en afterCommit si hay transacción), KafkaTopicoConfig (NewTopic de una partición y una réplica) y EventoJsonSerializer. Dos decisiones: (1) org.testcontainers.kafka.KafkaContainer con apache/kafka:3.9.0 no arranca (su guion anuncia PLAINTEXT y BROKER pero omite CONTROLLER en advertised.listeners y Kafka sale con código 1, «advertised.listeners cannot use the nonroutable meta-address 0.0.0.0»); KafkaEventoPublisherIT usa un GenericContainer con las variables de §14.1, CONTROLLER anunciado en localhost y un puerto libre del host. (2) El JsonSerializer por defecto escribía ocurridoEn como número epoch; EventoJsonSerializer lo escribe como texto ISO-8601 según el contrato de §9 y es el value-serializer de application.yml. Además se corrige ProductoJpaAdapterIT, intermitente porque PostgreSQL redondea a microsegundos y el test truncaba: ahora compara con isCloseTo y tolerancia de 1 µs. Pruebas: GestionProductosServicioTest 8, ProductoControllerTest 12 (con la cadena de seguridad real), CacheProductosIT 3, KafkaEventoPublisherIT 4, ProductoJpaAdapterIT 4; mvn test 29, 0 fallos; ITs 11, 0 fallos. Tablero: 25/81 hechas, 1 en curso (F0-T4 al 70 %, a la espera de las clases main de ms-solicitudes y api-gateway), 55 pendientes, 32 % global; F4 5/5 · 100 %.',
     'e': 'commit 61f97a9 · infrastructure/config/ · infrastructure/messaging/ · GestionProductosServicioTest · CacheProductosIT · KafkaEventoPublisherIT'},
    {'f': '2026-12-29', 'fase': 'F5',
     'a': 'Fase F5 completa (F5-T1 a F5-T5): dominio de ms-solicitudes, 19 archivos (17 en main y 2 de prueba). En solicitudes.domain.model: DocumentoCliente (6 a 20 caracteres [A-Za-z0-9], sin normalizar), Monto (no negativo, dos decimales HALF_UP, sumar), Moneda (COP, USD), CodigoProducto y TasaInteres como copias locales con las reglas de ms-productos (PA-01, sin librería compartida); ProductoConsultado como record inmutable (codigo, nombre, moneda, montoMinimo, tasaAnual, activo) con cubreMonto(importe) y monedaCoincide(Moneda), que compara name() con el texto del catálogo; EstadoSolicitud con esFinal() y MotivoRechazo con sus cinco valores; CrearSolicitudCmd; Solicitud con crear (valida documento, código, monto y moneda; nace PENDIENTE sin motivo, con instantánea anulable, version 0 y creadoEn igual a actualizadoEn), aprobar(asesor), rechazar(motivo) (exige motivo no nulo), estaPendiente, esDelProducto, actualizarInstantanea (admite null), rehidratar para el mapper de JPA y exigirEstadoPendiente; ValidadorSolicitud como @Component sin estado con validar(producto, monto, moneda) que devuelve Optional con el primer motivo en el orden estable PRODUCTO_NO_EXISTE, PRODUCTO_INACTIVO, MONEDA_NO_COINCIDE, MONTO_INSUFICIENTE. En domain.exception, ErrorDeNegocio con DatosInvalidosException (400), SolicitudNoEncontradaException (404), SolicitudPendienteDuplicadaException y SolicitudNoPendienteException (409) y CatalogoNoDisponibleException (503), la lista completa de §3.2 como en F1. Decisión: exigirEstadoPendiente es público porque lo llama el servicio antes de consultar el catálogo (secuencia 3, paso 5, y §7.2); se cambió el diagrama 2 de clases (cd2.py lo marca con + y se regeneró diagrama-de-clases.html) y la fila de §4.2. ValidadorSolicitud lleva @Component dentro de domain.model, como pide §4.2. Pruebas: ValidadorSolicitudTest (ordenDeMotivos, montoExactoAlMinimo) y SolicitudTest (crearPendiente, rechazarYMotivo, aprobarCerrada, documentoInvalido, actualizarInstantanea); mvn -o package en ms-solicitudes: 7 pruebas, 0 fallos. Tablero: 30/81 hechas, 1 en curso (F0-T4 al 70 %), 50 pendientes, 38 % global; F5 5/5 · 100 %.',
     'e': 'commit 37e473b · ms-solicitudes/src/main/java/com/banca/tecnica/solicitudes/domain/ · SolicitudTest · ValidadorSolicitudTest · diagrama-de-clases.html'},
     {'f': '2026-12-29', 'fase': 'F6',
      'a': 'Fase F6 completa (F6-T1 a F6-T5): persistencia e idempotencia de ms-solicitudes, 10 archivos en main y 1 de prueba. Migraciones: V1__crear_solicitud.sql con las tablas solicitud (15 columnas) y evento_procesado (3) y los 5 CHECK del modelo (ck_solicitud_motivo, ck_solicitud_instantanea con num_nonnulls, ck_solicitud_sin_producto, ck_solicitud_estado y ck_solicitud_moneda); V2__indice_pendiente.sql con ux_solicitud_pendiente (único parcial sobre documento y codigo_producto WHERE estado = PENDIENTE), ix_solicitud_documento (documento, creado_en DESC) e ix_solicitud_producto (codigo_producto WHERE estado = PENDIENTE); se retira el .gitkeep de db/migration. Puerto nuevo en domain/port/out: SolicitudRepository (guardar, buscarPorId, existePendiente, listarPorCliente y rechazarPendientes con el código como cadena, porque llega del evento de otro servicio y un código inexistente afecta 0 filas). En infrastructure/persistence: ProductoConsultadoEmbeddable (cinco columnas anulables), SolicitudEntity (@Version long version, enums STRING, documento, codigo_producto, monto_inicial, moneda y creado_en con updatable = false, @Embedded con @AttributeOverrides a producto_nombre, producto_moneda, producto_monto_minimo, producto_tasa_anual y producto_activo), SolicitudMapper (arma los objetos de valor; el codigo de la instantánea se reconstruye desde codigo_producto y un embeddable nulo da ProductoConsultado nulo), SolicitudJpaRepository (existsByDocumentoAndCodigoProductoAndEstado, findByDocumentoOrderByCreadoEnDesc y el UPDATE masivo rechazarPendientes con @Modifying(clearAutomatically, flushAutomatically) y version = version + 1), SolicitudJpaAdapter (saveAndFlush, traduce ux_solicitud_pendiente a SolicitudPendienteDuplicadaException 409, listarPorCliente ignora el Sort que traiga el Pageable porque la consulta derivada ya ordena por creadoEn descendente, rechazarPendientes fija RECHAZADA, PRODUCTO_DESACTIVADO e Instant.now()), EventoProcesado y EventoProcesadoRepository.insertarSiNoExiste (insert nativo con on conflict (evento_id) do nothing, devuelve 1 o 0). Decisión: SolicitudJpaAdapter.rechazarPendientes lleva @Transactional (REQUIRED) porque un @Modifying de Spring Data sin transacción falla con TransactionRequiredException; en F9 se une a la transacción del listener y así el INSERT en evento_procesado y el UPDATE se confirman juntos. Pruebas: SolicitudJpaAdapterIT con Testcontainers PostgreSQL 16 y Flyway real, 14 pruebas, 0 fallos, 25,7 s: ida y vuelta con instantánea y con instantánea nula (cinco columnas NULL), rechazo con motivo e instantánea, duplicado PENDIENTE 409, convivencia de APROBADA y RECHAZADA con una nueva PENDIENTE, existePendiente, listado ordenado y paginado, rechazarPendientes (2 filas, version + 1, motivo PRODUCTO_DESACTIVADO, sin tocar APROBADA, RECHAZADA ni otro producto; la segunda llamada devuelve 0), bloqueo optimista del asesor con versión vieja tras el masivo, los CHECK rechazando filas inconsistentes (incluida una PENDIENTE sin instantánea, que ck_solicitud_sin_producto prohíbe) e idempotencia con ON CONFLICT dentro de una transacción que sigue viva para el UPDATE. Hallazgo de las pruebas: las tres PENDIENTE del listado por cliente tienen que ser de códigos distintos, porque dos PENDIENTE iguales choca con ux_solicitud_pendiente (que es lo que se busca). mvn -o package en ms-solicitudes: 7 pruebas unitarias (SolicitudTest 5, ValidadorSolicitudTest 2), 0 fallos, jar ms-solicitudes-1.0.0.jar. Tablero: 35/81 hechas, 1 en curso (F0-T4 al 70 %), 45 pendientes, 44 % global; F6 5/5 · 100 %.',
      'e': 'commit 5062f92 · V1__crear_solicitud.sql · V2__indice_pendiente.sql · infrastructure/persistence/ · SolicitudJpaAdapterIT'},
     {'f': '2026-12-29', 'fase': 'F7',
      'a': 'Fase F7 completa (F7-T1 a F7-T5): cliente REST del catálogo y resiliencia de ms-solicitudes, 6 archivos en main y 1 de prueba. Puerto ProductoCatalogoPort (obtenerProducto(codigo): ProductoConsultado; 200 devuelve la instantánea, 404 devuelve null y sin respuesta lanza CatalogoNoDisponibleException). En infrastructure/client: ProductoResponse (copia propia con codigo, nombre, moneda, montoMinimo, tasaAnual y estado; @JsonIgnoreProperties(ignoreUnknown) porque el catálogo devuelve los 12 campos de §5.1), CorrelationIdInterceptor (ClientHttpRequestInterceptor que copia el correlationId del MDC a X-Correlation-Id y reenvía el Authorization de la petición de entrada, token relay; sin petición HTTP solo viaja la correlación) y ProductoClienteRest (RestClient con base productos.catalogo.url y SimpleClientHttpRequestFactory de 2 s de conexión y 2 s de lectura; obtenerProducto: 200 a ProductoConsultado con activo = estado ACTIVO; 404 a null; 4xx distinto de 404 a CatalogoNoDisponibleException sin contar como fallo; 5xx, timeout o conexión a tres intentos y fallback que lanza CatalogoNoDisponibleException; el fallback se aplica capturando la excepción de executeSupplier porque CircuitBreaker no tiene run(supplier, fallback)). En infrastructure/config: ResilienciaConfig con circuitBreakerRegistry(), retryRegistry() y circuitBreakerFactory(), y los valores de la instancia catalogo en circuitBreakerConfig() (COUNT_BASED, ventana 10, minimumNumberOfCalls 10, umbral 50 %, 30 s abierto, 3 sondas, transición automática, ignoreExceptions CatalogoNoDisponibleException) y retryConfig() (maxAttempts 3, espera 500 ms, retryExceptions IOException, ResourceAccessException y HttpServerErrorException); CircuitBreakerFactory es una fachada propia de un método (create(nombre)) sobre el registro, porque Resilience4j 2.4.0 ya no trae Resilience4JCircuitBreakerFactory. Decisiones: (1) los valores viven en ResilienciaConfig y se retiró el bloque resilience4j.* de application.yml (actualizados §10.2, §3.4 y §14.2 de la especificación); (2) minimumNumberOfCalls = 10 igual a la ventana, porque el valor por defecto de la librería es 100 y el circuito no abriría con 10 llamadas; (3) HttpServerErrorException en retryExceptions para que un 5xx se reintente como un timeout, según la nota de la máquina del circuito («una llamada que agota los reintentos es un solo fallo»). Pruebas: ProductoClienteRestTest con MockRestServiceServer, 9 pruebas, 0 fallos, 6 s: 200 con los 12 campos, INACTIVO da activo false, 404 da null sin fallo, 500 da 3 intentos y 503 con 1 sola llamada lógica en la ventana, timeout de lectura da 3 intentos y 503, 400 da 1 intento sin abrir el circuito, circuito abierto (ventana de 2) no envía petición y da 503, X-Correlation-Id y Authorization reenviados, y sin petición HTTP solo la correlación. mvn -o package en ms-solicitudes: 16 pruebas unitarias (7 + 9), 0 fallos, jar ms-solicitudes-1.0.0.jar; SolicitudJpaAdapterIT sigue en 14, 0 fallos. Tablero: 40/81 hechas, 1 en curso (F0-T4 al 70 %), 40 pendientes, 50 % global; F7 5/5 · 100 %.',
      'e': 'commit c4fb4d8 · infrastructure/client/ · infrastructure/config/ · ProductoClienteRestTest · especificacion-implementacion.md'},
]


# Requisito -> fases que lo cierran. Los códigos y las exigencias son los del PDF.
TRAZ = [
    ('RT-01', 'Java 17 o superior y Spring Boot 3 en ambos microservicios', 'F0, F3, F8'),
    ('RT-02', 'Una base por microservicio, con scripts versionados en Flyway', 'F2, F6'),
    ('RT-03', 'REST entre microservicios y eventos con Kafka', 'F4, F7, F9'),
    ('RT-04', 'JUnit 5 y Mockito, incluida una prueba que simule al otro servicio', 'F1, F3, F5, F7, F8'),
    ('RT-05', 'Maven o Gradle', 'F0'),
    ('RT-06', 'docker compose up levanta servicios, bases y broker', 'F12'),
    ('RT-07', 'Errores con mensajes claros y códigos HTTP correctos', 'F3, F7, F8'),
    ('PA-01', 'Arquitectura hexagonal o limpia', 'F1, F5, F6, F8'),
    ('PA-02', 'Caché en ms-productos que se actualiza cuando el producto cambia', 'F4'),
    ('PA-03', 'Resiliencia en la llamada entre servicios: espera, reintentos y circuit breaker', 'F7'),
    ('PA-04', 'Consumidor que no falla si recibe el mismo evento dos veces', 'F6, F9'),
    ('PA-05', 'API Gateway como entrada única', 'F10'),
    ('PA-06', 'Spring Security y JWT: administrador gestiona productos, asesor aprueba', 'F4, F8, F10, F11'),
    ('PA-07', 'Identificador de correlación entre los dos servicios y en los logs', 'F3, F7, F8, F9, F10, F11'),
    ('PA-08', 'Documentación de la API con OpenAPI/Swagger', 'F3, F10'),
    ('PA-09', 'Pruebas de integración con Testcontainers y reporte con JaCoCo', 'F2, F13'),
    ('PA-10', 'Pipeline de integración continua', 'F14'),
    ('PA-11', 'Frontend en Angular con el catálogo y el formulario', 'F11, F12'),
    ('PRD-01', 'Registrar un producto con todos sus campos', 'F1, F2, F3'),
    ('PRD-02', 'Consultar un producto por su código', 'F3'),
    ('PRD-03', 'Listar con paginación y filtros por tipo, estado y rango de tasa', 'F2, F3, F11'),
    ('PRD-04', 'Actualizar un producto', 'F1, F3'),
    ('PRD-05', 'Desactivar sin borrar; deja de aparecer para la app de clientes', 'F1, F3'),
    ('SOL-01', 'Crear una solicitud: pendiente si pasa, rechazada con motivo si no', 'F5, F8'),
    ('SOL-02', 'Aprobar una solicitud pendiente', 'F5, F8'),
    ('SOL-03', 'Consultar una solicitud por id y listar las de un cliente', 'F8'),
    ('COM-01', 'Comunicación directa (REST) para validar el producto al crear', 'F7, F8'),
    ('COM-02', 'Comunicación por eventos: al desactivar, rechazar las pendientes', 'F4, F9, F12'),
    ('COM-03', 'Respuesta clara si el catálogo no responde; la solicitud no se aprueba ni se pierde', 'F7, F8'),
    ('RN-01', 'Código único e inmutable', 'F1, F2, F5'),
    ('RN-02', 'Tasa entre 0 % y 100 %; monto mínimo no negativo', 'F1, F5'),
    ('RN-03', 'Los productos en USD solo pueden ser cuentas de ahorros o CDT', 'F1, F5'),
    ('RN-04', 'Un producto inactivo no se actualiza hasta reactivarlo', 'F1, F3'),
    ('RN-05', 'Un cliente no puede tener dos pendientes del mismo producto', 'F6, F8'),
    ('RN-06', 'La consulta por código responde rápido', 'F4'),
    ('ENT-01', 'Un repositorio con una carpeta por microservicio', 'F0'),
    ('ENT-02', 'Acceso de lectura al repositorio si es privado', 'F16'),
    ('ENT-03', 'Commits frecuentes con mensajes claros', 'F16'),
    ('ENT-04', 'Sin contraseñas ni llaves reales; .env.example versionado', 'F0'),
    ('ENT-05', 'Sin carpetas generadas versionadas; .gitignore', 'F0, F16'),
    ('ENT-06', 'Se instala en un equipo limpio solo con el README', 'F15'),
    ('DIA-01', 'Arquitectura (ya dibujada en esta publicación)', 'F15'),
    ('DIA-02', 'Modelo de datos (ya dibujado en esta publicación)', 'F15'),
    ('DIA-03', 'Secuencia de creación (ya dibujada en esta publicación)', 'F15'),
    ('VER-01', 'Repositorio con acceso para el banco', 'F16'),
    ('VER-02', 'Clonar y levantar con docker compose up siguiendo el README', 'F12, F16'),
    ('VER-03', 'Las pruebas automáticas pasan', 'F13'),
    ('VER-04', 'README con los ocho puntos', 'F15'),
    ('VER-05', 'Los tres diagramas están en el repositorio', 'F15'),
    ('VER-06', 'Sin contraseñas ni llaves reales', 'F0, F16'),
    ('PC-01', 'Plazo de 48 horas', 'F16'),
    ('PC-04', 'Supuesto razonable anotado en el README', 'F15'),
]


# Qué entra y qué se cae si el reloj aprieta. El orden es el de recorte.
RECORTES = [
    ('Nivel 1 · mínimo obligatorio',
     'F0 a F10, F12, F15 y F16: el catálogo, las solicitudes, los dos canales, el compose, el README y la verificación. Cubre RT-01 a RT-07, COM-01 a COM-03, RN-01 a RN-06, ENT-01 a ENT-06, RD-01 a RD-08 y los tres diagramas.',
     'F11 (frontend), F13 (Testcontainers y JaCoCo), F14 (pipeline) y los PA que no son obligatorios.',
     'Se anota en la bitácora, en RD-08 y en §16.2 de la especificación. El compose se queda con seis contenedores, sin <code>frontend</code>.'),
    ('Nivel 2 · recomendado',
     'Nivel 1 más F11 y F13: la SPA de PA-11 y las pruebas de integración de PA-09 con su reporte de cobertura.',
     'F14 (pipeline) y los PA-02, PA-03, PA-04 y PA-08 si no diera el tiempo.',
     'PA-10 queda declarado como no implementado en RD-07.'),
    ('Nivel 3 · completo',
     'Las 17 fases: los once puntos adicionales, con caché, resiliencia, idempotencia, gateway, seguridad, correlación, OpenAPI, Testcontainers, cobertura, pipeline y frontend.',
     'Nada.',
     'Es el estado que se entrega si el plan se cumple entero.'),
]


PASOS = [
    ('El catálogo existe y responde',
     'F0 → F1 → F2 → F3. Sin esto no hay nada que consultar desde ms-solicitudes, y es lo que se puede enseñar antes: un producto creado y consultado por HTTP.'),
    ('El catálogo publica y las solicitudes leen',
     'F4 → F5 → F6 → F7. El tramo más largo: se cierra la seguridad y la caché del catálogo mientras se levanta el dominio de solicitudes y su cliente REST.'),
    ('Las solicitudes tienen API y escuchan el evento',
     'F8 → F9 → F10. Con las cuatro rutas y el consumidor idempotente, más la entrada única del gateway, el sistema ya cumple COM-01, COM-02 y COM-03.'),
    ('Todo se levanta con un comando',
     'F11 → F12. La SPA y el compose: es la primera vez que se puede seguir el README de principio a fin.'),
    ('Se demuestra y se entrega',
     'F13 → F14 → F15 → F16. Integración, cobertura, pipeline, README y lista de verificación con evidencia.'),
]
