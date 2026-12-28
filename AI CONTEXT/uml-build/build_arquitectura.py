# -*- coding: utf-8 -*-
"""Construye docs/arquitectura.html"""
import io
import os

import ar1
import ar2
import ar3
import htmlkit as hk
import page

OUT = os.path.join(page.DOC, 'arquitectura.html')


def R(*ids):
    return ' '.join(hk.rid(i) for i in ids)


s_como = """
      <section id="como-leer">
        <h2>Cómo leer la arquitectura</h2>
        <p>La arquitectura está en tres figuras. La primera enseña qué hay y quién habla con quién; la segunda, cómo se hablan los dos microservicios entre sí; la tercera abre un servicio por dentro y fija la regla de dependencia. Todo lo que aparece sale de una regla del PDF: DIA-01 pide la vista, RT-02 una base por servicio, RT-03 REST y eventos, RT-06 docker compose, PA-05 el gateway y PA-01 la hexagonal.</p>
        <div class="grid-cards">
          <div class="mini"><h4>Figura 1</h4><span class="big">Vista de componentes</span><p>Navegador → frontend (Angular, :4200) → api-gateway (:8080) → ms-productos (:8081) y ms-solicitudes (:8082), cada uno con su PostgreSQL, y Kafka entre ambos.</p></div>
          <div class="mini"><h4>Figura 2</h4><span class="big">Los dos canales</span><p>REST síncrono para consultar el producto (con timeout, reintentos y circuit breaker) y un evento por Kafka para avisar de la desactivación.</p></div>
          <div class="mini"><h4>Figura 3</h4><span class="big">Paquetes y dependencia</span><p>Los paquetes de cada servicio en tres capas —domain, application, infrastructure— con la flecha que va hacia dentro y la que nunca se permite.</p></div>
        </div>
        <div class="lit">
          <ul>
            <li><strong>Cabeceras de color:</strong> gris el frontend, azul oscuro el gateway, azul los microservicios, verde agua las bases y ámbar Kafka. La píldora del ángulo superior derecho de cada caja es el puerto.</li>
            <li><strong>Flechas azules:</strong> peticiones REST (del navegador al gateway, del gateway a los servicios y la llamada interna de ms-solicitudes al catálogo). <strong>Flechas ámbar:</strong> el evento, que es asíncrono y va por Kafka.</li>
            <li><strong>Dos capas de seguridad (PA-06):</strong> el gateway valida el token y decide el rol; cada servicio vuelve a exigir el rol en el endpoint.</li>
            <li><strong>Los puertos son valores de diseño</strong>, no del PDF: 8080 publica el gateway, 8081 y 8082 son internos, 5432 es el de cada PostgreSQL, 9092 el de Kafka y 4200 el del frontend.</li>
          </ul>
        </div>
        <div class="note"><strong>Lo que no hay:</strong> ni servidor de descubrimiento (Eureka, Consul) ni service mesh; con dos servicios, las rutas estáticas de <code>application.yml</code> alcanzan. Tampoco hay outbox ni un segundo topic: esos dos riesgos quedan declarados en el <a href="diagrama-de-secuencia.html#evento">diagrama 4 de secuencia</a> y en las decisiones.</div>
      </section>
"""

s_vista = """
      <section id="vista">
        <h2>Figura 1 · Vista de componentes (DIA-01)</h2>
        <p>El usuario entra por una sola puerta: el frontend sirve la SPA y hace de proxy de <code>/api/**</code> hacia el gateway. El gateway enruta por prefijo a los dos servicios, que no publican su puerto al host. Cada servicio es dueño de su base y de sus tablas; el único camino entre ellos es la llamada REST o el evento.</p>
        __FIG_AR1__
        <div class="lit">
          <ul>
            <li><strong>Entrada única (PA-05).</strong> El navegador solo conoce <code>localhost:4200</code>; nginx sirve la SPA y reenvía <code>/api/**</code> a <code>api-gateway:8080</code>. El frontend no sabe en qué puerto vive cada servicio.</li>
            <li><strong>El gateway hace dos cosas:</strong> valida el token (<code>JwtGlobalFilter</code>: firma, vigencia, emisor y rol) y enruta con <code>RutasGateway</code>. Un token ausente o inválido da 401; un rol insuficiente, 403.</li>
            <li><strong>Cada servicio es una aplicación Spring Boot 3 con arquitectura hexagonal (PA-01):</strong> el controlador entra por el puerto <code>Gestion*UseCase</code>; la persistencia y la mensajería salen por puertos propios.</li>
            <li><strong>Cada servicio con su base (RT-02).</strong> <code>ms-productos</code> escribe solo en <code>db-productos</code>; <code>ms-solicitudes</code>, solo en <code>db-solicitudes</code>. Ningún servicio lee la base del otro: lo que necesita viaja por REST o por el evento.</li>
            <li><strong>Caché del catálogo (PA-02):</strong> <code>@Cacheable("productos")</code> con TTL de 10 minutos y <code>@CacheEvict(allEntries = true)</code> en cada escritura.</li>
            <li><strong>La llamada al catálogo no pasa por el gateway:</strong> <code>ProductoClienteRest</code> va directo a <code>http://ms-productos:8081/api/productos/{codigo}</code>, con el corte de 2 s, dos reintentos y circuit breaker (PA-03).</li>
          </ul>
        </div>
        __TBL_RUTAS__
      </section>
"""

s_com = """
      <section id="comunicacion">
        <h2>Figura 2 · Cómo se comunican los dos servicios</h2>
        <p>Son dos canales con contratos distintos y no son intercambiables. Consultar el producto es una pregunta que necesita respuesta ahora: va por REST, con timeout, reintentos y un fallback que responde 503. Avisar que un producto se desactivó es un hecho que puede esperar: va por Kafka y el consumidor es idempotente.</p>
        __FIG_AR2__
        __TBL_CANALES__
        __TBL_CONTRATOS__
      </section>
"""

s_paquetes = """
      <section id="paquetes">
        <h2>Figura 3 · Paquetes y regla de dependencia (PA-01)</h2>
        <p>La figura 1 enseña los componentes por fuera; esta los abre por dentro: los mismos dos servicios, con sus tres capas y la regla que las une. <code>infrastructure</code> conoce a <code>application</code>, <code>application</code> conoce a <code>domain</code> y <code>domain</code> no conoce a nadie: no importa Spring ni JPA. Los puertos son interfaces que declara <code>domain</code>; los adaptadores que las implementan viven en <code>infrastructure</code>.</p>
        __FIG_AR3__
        __TBL_CAPAS__
        <div class="lit">
          <ul>
            <li><strong>Qué se gana:</strong> las reglas de negocio se prueban sin levantar Spring (fases F1 y F5 del plan) y cambiar de JPA a otra cosa, o de Kafka a otro broker, no toca el dominio.</li>
            <li><strong>Qué se paga:</strong> dos copias de los objetos de valor, una por servicio, y un mapper por agregado. Con dos servicios sale más barato que una librería compartida: cada uno despliega solo y ninguno arrastra los cambios del otro.</li>
            <li><strong>Dónde vive cada pieza:</strong> los controladores, DTO, mapeadores web, filtros y manejadores de error están en <code>infrastructure.web</code>; las entidades JPA, repositorios Spring Data y mappers, en <code>infrastructure.persistence</code>; el publicador y el listener de Kafka, en <code>infrastructure.messaging</code>; y el cliente REST con su interceptor, en <code>infrastructure.client</code> (solo ms-solicitudes).</li>
            <li><strong>Los nombres de los paquetes son los del diagrama de clases:</strong> <code>productos.domain.model</code> y <code>solicitudes.domain.model</code> aparecen en los títulos de los diagramas 1 y 2 de clases, y la especificación (§2.2) da el árbol completo con las clases de cada uno.</li>
          </ul>
        </div>
      </section>
"""

TBL_CAPAS = [
    ('<code>domain</code>', 'com.banca.tecnica.&lt;servicio&gt;.domain',
     'El agregado (<code>Producto</code>, <code>Solicitud</code>), sus objetos de valor, los enums, el validador y los puertos: <code>GestionProductosUseCase</code>, <code>ProductoRepository</code>, <code>ProductoEventoPublisher</code>, <code>GestionSolicitudesUseCase</code>, <code>SolicitudRepository</code>, <code>ProductoCatalogoPort</code>',
     'Solo Java. Nada de Spring, JPA ni Kafka'),
    ('<code>application</code>', 'com.banca.tecnica.&lt;servicio&gt;.application',
     '<code>GestionProductosServicio</code>; <code>GestionSolicitudesServicio</code> e <code>IdempotenciaStore</code>',
     '<code>domain</code> y sus puertos'),
    ('<code>infrastructure</code>', 'com.banca.tecnica.&lt;servicio&gt;.infrastructure',
     '<code>web</code> (controlador, DTO, mapper web, <code>CorrelationIdFilter</code>, <code>ManejadorErrores</code>), <code>persistence</code> (entidades, repositorios, mappers, <code>EventoProcesado</code>), <code>messaging</code> (Kafka), <code>client</code> (<code>ProductoClienteRest</code>, <code>CorrelationIdInterceptor</code>), <code>config</code> (seguridad, caché, resiliencia)',
     '<code>application</code>, <code>domain</code> y las librerías'),
]

s_despliegue = """
      <section id="despliegue">
        <h2>Despliegue y configuración (RT-06)</h2>
        <p>Siete contenedores en un <code>docker-compose.yml</code>: el frontend, el gateway, los dos servicios, las dos bases y Kafka. Solo el frontend y el gateway publican puerto al host.</p>
        __TBL_CONT__
        <div class="lit">
          <ul>
            <li><strong>Solo dos puertos se publican:</strong> 4200 (frontend) y 8080 (gateway). 8081, 8082, 5432 y 9092 viven en la red interna del compose: desde fuera no se llega ni a las bases ni a los servicios.</li>
            <li><strong>Arranque ordenado:</strong> <code>docker compose up</code> levanta primero las bases y Kafka; el gateway y los servicios esperan a que su dependencia esté <code>healthy</code> (<code>pg_isready</code>, <code>/actuator/health</code>). Flyway migra al arrancar y el topic <code>productos.eventos</code> lo crea ms-productos con su bean <code>NewTopic</code>; el broker arranca con la auto-creación desactivada. El orden completo, con condiciones y healthchecks, está en <a href="despliegue.html#arranque">despliegue</a>.</li>
            <li><strong>Secretos por entorno (VER-06):</strong> <code>JWT_SECRET</code>, <code>JWT_ISSUER</code>, <code>POSTGRES_PASSWORD</code> y las URL salen de un <code>.env</code> que no se versiona, con un <code>.env.example</code> al lado. Ninguna contraseña vive en el código.</li>
            <li><strong>Sin Docker, en desarrollo:</strong> <code>ng serve</code> en 4200 con proxy a <code>http://localhost:8080</code>, y los servicios con un perfil local que apunta a <code>localhost</code>.</li>
            <li><strong>Salud y documentación:</strong> cada servicio expone <code>/actuator/health</code> para el healthcheck y su Swagger en <code>/swagger-ui.html</code> (PA-08); el gateway publica la especificación agregada.</li>
          </ul>
        </div>
        __TBL_PROPS__
      </section>
"""

s_traz = """
      <section id="trazabilidad">
        <h2>Trazabilidad: de requisito a componente o decisión</h2>
        <p>Los requisitos que hablan de arquitectura y dónde se cumplen. Los códigos son los del PDF; los nombres de clases y contenedores son los de estas figuras y las del <a href="diagrama-de-clases.html">diagrama de clases</a>.</p>
        __TBL_TRAZ__
      </section>
"""

s_decisiones = """
      <section id="decisiones">
        <h2>Decisiones y límites de la arquitectura</h2>
        <p>Lo que hay detrás de cada caja y de cada flecha, en el orden en que lo defendería en la entrevista, y lo que dejé fuera a propósito.</p>
        <div class="steps-n">
          <div class="step-n"><span class="n">1</span><p><strong>Entrada única y dos capas de seguridad (PA-05, PA-06).</strong> El gateway valida el token y enruta; cada servicio vuelve a exigir el rol con <code>@PreAuthorize</code>. Si alguien alcanzara el puerto 8081 desde la red interna, seguiría necesitando un token con el rol correcto. En el compose esos puertos ni siquiera se publican.</p></div>
          <div class="step-n"><span class="n">2</span><p><strong>Servicios sin descubrimiento.</strong> Las rutas del gateway son estáticas: <code>http://ms-productos:8081</code> y <code>http://ms-solicitudes:8082</code>, los nombres de servicio del compose. Eureka o Consul serían complejidad sin retorno para dos servicios; si el sistema creciera, el gateway con descubrimiento es el siguiente paso, no un requisito del PDF.</p></div>
          <div class="step-n"><span class="n">3</span><p><strong>La llamada entre servicios no pasa por el gateway.</strong> <code>ProductoClienteRest</code> va directo a <code>http://ms-productos:8081</code>: un salto menos y un punto de fallo menos. El precio es que la seguridad del servicio no puede depender del gateway, y por eso existe la segunda capa.</p></div>
          <div class="step-n"><span class="n">4</span><p><strong>Token relay y correlación.</strong> <code>ProductoClienteRest</code> reenvía la cabecera <code>Authorization</code> recibida y <code>CorrelationIdInterceptor</code> añade <code>X-Correlation-Id</code>. Consecuencia práctica: <code>GET /api/productos/{codigo}</code> admite también al ASESOR, porque al aprobar revalida con su token. Es el único añadido a la matriz de actores de UC-02 y no abre ninguna escritura.</p></div>
          <div class="step-n"><span class="n">5</span><p><strong>JWT HS256 con secreto compartido para que el compose arranque solo.</strong> El gateway y los dos servicios validan firma, vigencia y emisor con <code>JWT_SECRET</code>; el rol viaja en una claim. Para producción, RS256 con JWKS: cambia el <code>JwtDecoder</code>, no el código de negocio. Los usuarios de prueba (un ADMINISTRADOR, un ASESOR y un CLIENTE) van documentados en el README (RD-04).</p></div>
          <div class="step-n"><span class="n">6</span><p><strong>Kafka obligatorio (COM-02) y un solo topic.</strong> <code>productos.eventos</code> con un productor (ms-productos, tras el commit) y un consumidor (ms-solicitudes, grupo propio). La idempotencia de <code>evento_procesado</code> hace seguro un reenvío; lo que no hay es outbox, así que un broker caído en el momento de publicar pierde el aviso. Es la deuda declarada.</p></div>
          <div class="step-n"><span class="n">7</span><p><strong>Cada base con su dueño.</strong> Un usuario de base por servicio, sin permisos cruzados. Lo que ms-solicitudes necesita del catálogo lo guarda como instantánea; lo que ms-productos necesita de las solicitudes no lo necesita: publica y se olvida.</p></div>
          <div class="step-n"><span class="n">8</span><p><strong>Compose para que <code>docker compose up</code> baste (RT-06, VER-02).</strong> Healthchecks en bases y servicios, <code>depends_on</code> con condición de sano, volúmenes nombrados para no perder datos entre reinicios y ningún secreto en el YAML versionado.</p></div>
          <div class="step-n"><span class="n">9</span><p><strong>Observabilidad mínima, sin inventar.</strong> El <code>X-Correlation-Id</code> viaja en el MDC y el patrón de log lo incluye; <code>/actuator/health</code> para compose; Swagger por servicio. No hay trazas distribuidas (Micrometer Tracing) ni métricas de negocio: no las pide el PDF y añadirlas sin consumidores sería decoración.</p></div>
          <div class="step-n"><span class="n">10</span><p><strong>Riesgos que quedan dichos.</strong> Sin outbox: un evento puede perderse tras el commit. Sin límite de tasa en el gateway. Sin mTLS dentro de la red. Sin proveedor de identidad real en el compose. Los cuatro son mejoras de producción, no huecos del diseño.</p></div>
        </div>
        <div class="note"><strong>Si tuviera que defender una sola decisión,</strong> defendería la doble capa: el gateway autentica y enruta, pero cada servicio vuelve a exigir el rol en el endpoint. Con los puertos internos cerrados y un token de verdad, el sistema no depende de que la red sea de confianza.</div>
      </section>
"""

TBL_RUTAS = [
    ('<code>POST /api/productos</code>', 'ms-productos', 'ADMINISTRADOR', '201 ficha creada · 400 reglas · 409 código repetido'),
    ('<code>GET /api/productos?tipo=&amp;estado=&amp;tasaMin=&amp;tasaMax=&amp;page=&amp;size=</code>', 'ms-productos', 'ADMINISTRADOR, CLIENTE', '200 página · el cliente solo ve los activos'),
    ('<code>GET /api/productos/{codigo}</code>', 'ms-productos', 'ADMINISTRADOR, ASESOR, CLIENTE', '200 ficha · 404'),
    ('<code>PUT /api/productos/{codigo}</code>', 'ms-productos', 'ADMINISTRADOR', '200 · 400 · 404 · 409 (inactivo o versión)'),
    ('<code>DELETE /api/productos/{codigo}</code>', 'ms-productos', 'ADMINISTRADOR', '204 · 404 (pasa a INACTIVO y publica el evento)'),
    ('<code>POST /api/solicitudes</code>', 'ms-solicitudes', 'CLIENTE', '201 PENDIENTE o RECHAZADA con motivo · 400 cuerpo inválido · 409 RN-05 · 503 catálogo'),
    ('<code>POST /api/solicitudes/{id}/aprobacion</code>', 'ms-solicitudes', 'ASESOR', '200 APROBADA · 404 · 409 estado o revalidación · 503 catálogo'),
    ('<code>GET /api/solicitudes/{id}</code>', 'ms-solicitudes', 'ASESOR, CLIENTE', '200 · 404'),
    ('<code>GET /api/solicitudes?documento=&amp;page=&amp;size=</code>', 'ms-solicitudes', 'ASESOR, CLIENTE', '200 página · el cliente solo ve las suyas'),
]

TBL_CANALES = [
    ('Entrada', 'HTTP/JSON con JWT', 'navegador → frontend → api-gateway → servicio', 'RutasGateway por prefijo; <code>Authorization: Bearer</code>; <code>X-Correlation-Id</code>', '401 sin token válido · 403 sin rol', R('PA-05', 'PA-06', 'PA-07')),
    ('Consulta', 'REST sobre HTTP', 'ms-solicitudes → ms-productos (directo, :8081)', '<code>GET /api/productos/{codigo}</code> con <code>X-Correlation-Id</code>; responde el producto o 404', '404 → motivo; 5xx, timeout de 2 s o circuito abierto → fallback: 503', R('COM-01', 'PA-03')),
    ('Aviso', 'Kafka · topic <code>productos.eventos</code>', 'ms-productos → ms-solicitudes', '<code>ProductoDesactivado</code> con id, codigoProducto, ocurridoEn y correlationId; se publica después del commit', 'Kafka caído al publicar: el evento se pierde (sin outbox)', R('COM-02', 'PA-04')),
    ('Persistencia', 'JDBC con JPA/Hibernate', 'cada servicio → su PostgreSQL', 'Tablas propias; ninguna consulta a la base del otro', 'La base es la última línea de defensa: UNIQUE, CHECK, versión', R('RT-02', 'RT-03')),
]

TBL_CONTRATOS = [
    ('Respuesta 200 de la consulta', 'id, codigo, nombre, tipo, descripcion, tasaAnual, montoMinimo, moneda, estado, creadoEn, actualizadoEn, version', 'DTO de salida de ms-productos; <code>ProductoClienteRest</code> toma lo que necesita y <code>version</code> sirve para el PUT'),
    ('Evento <code>ProductoDesactivado</code>', 'id (UUID), codigoProducto, ocurridoEn (ISO-8601), correlationId', '<code>Evento</code> en ms-productos y <code>EventoProductoDesactivado</code> en ms-solicitudes: cada servicio su copia, sin librería compartida'),
    ('Errores', 'mensaje siempre; codigo cuando el error lo tiene (RN-05, RN-04…); correlationId en el 503', 'Manejador de errores de cada servicio, con el mismo JSON en los dos'),
]

TBL_CONT = [
    ('<code>frontend</code>', 'build ./frontend (nginx)', '4200:80', 'api-gateway', '—', 'Sirve la SPA y reenvía <code>/api/**</code> al gateway'),
    ('<code>api-gateway</code>', 'build ./api-gateway', '8080:8080', 'ms-productos, ms-solicitudes', '—', 'Entrada única; rutas y validación del JWT'),
    ('<code>ms-productos</code>', 'build ./ms-productos', 'interno 8081', 'db-productos, kafka', '—', 'Catálogo; Flyway V1'),
    ('<code>ms-solicitudes</code>', 'build ./ms-solicitudes', 'interno 8082', 'db-solicitudes, kafka', '—', 'Solicitudes; Flyway V1 y V2'),
    ('<code>db-productos</code>', 'postgres:16-alpine', 'interno 5432', '—', 'pg-productos', 'Base <code>ms_productos</code>'),
    ('<code>db-solicitudes</code>', 'postgres:16-alpine', 'interno 5432', '—', 'pg-solicitudes', 'Base <code>ms_solicitudes</code>'),
    ('<code>kafka</code>', 'apache/kafka (KRaft)', 'interno 9092', '—', 'kafka-data', 'Broker; topic <code>productos.eventos</code>'),
]

TBL_PROPS = [
    ('<code>server.port</code>', '8080 api-gateway · 8081 ms-productos · 8082 ms-solicitudes', '<code>application.yml</code> de cada uno'),
    ('Rutas del gateway', '<code>/api/productos/** → http://ms-productos:8081</code><br><code>/api/solicitudes/** → http://ms-solicitudes:8082</code>', '<code>application.yml</code> de api-gateway'),
    ('<code>spring.datasource.url</code>', '<code>jdbc:postgresql://db-productos:5432/ms_productos</code><br><code>jdbc:postgresql://db-solicitudes:5432/ms_solicitudes</code>', 'cada microservicio'),
    ('<code>spring.flyway.enabled</code>', '<code>true</code>: V1 en productos; V1 y V2 en solicitudes', 'cada microservicio'),
    ('<code>spring.kafka.bootstrap-servers</code>', '<code>kafka:9092</code>', 'los dos servicios'),
    ('<code>productos.eventos.topic</code>', '<code>productos.eventos</code>', '<code>KafkaEventoPublisher</code> y el listener'),
    ('<code>productos.catalogo.url</code>', '<code>http://ms-productos:8081</code>', 'ms-solicitudes'),
    ('Caché', 'nombre <code>productos</code> · TTL 10 min · <code>CaffeineCacheManager</code>', '<code>CacheConfig</code>'),
    ('Resiliencia', 'timeout 2 s · 2 reintentos · CB: 10 llamadas, 50 %, 30 s abierto, 3 sondas', '<code>ResilienciaConfig</code>'),
    ('<code>jwt.secret</code> · <code>jwt.issuer</code>', 'desde <code>JWT_SECRET</code> y <code>JWT_ISSUER</code> del entorno', '<code>SeguridadConfig</code> · <code>JwtGlobalFilter</code>'),
    ('<code>management.endpoints.web.exposure.include</code>', '<code>health,info</code>', 'cada servicio'),
    ('<code>springdoc.swagger-ui.path</code>', '<code>/swagger-ui.html</code>', 'cada servicio'),
]

TRAZ = [
    ('DIA-01', 'Los dos microservicios, sus bases, el broker y cómo se comunican', 'Figuras 1 y 2; tablas de rutas, canales y contenedores', '1 y 2'),
    ('RT-02', 'Una base por microservicio', '<code>db-productos</code> y <code>db-solicitudes</code>; ningún acceso cruzado', '1'),
    ('RT-03', 'REST entre servicios y eventos', '<code>ProductoClienteRest</code> y <code>KafkaEventoPublisher</code> / <code>ProductoDesactivadoListener</code>', '1 y 2'),
    ('RT-06', 'docker compose levanta servicios, bases y broker', '7 contenedores, dos puertos publicados, healthchecks', 'tabla de contenedores'),
    ('PA-01', 'Arquitectura hexagonal', 'Cada servicio con su controller, caso de uso y adaptadores JPA y REST; los paquetes en tres capas y la flecha que nunca se invierte', '1 y 3'),
    ('PA-02', 'Caché que se invalida al cambiar el producto', '<code>CacheConfig</code>: <code>@Cacheable</code> y <code>@CacheEvict</code> en ms-productos', '1'),
    ('PA-03', 'Resiliencia en la llamada al catálogo', '<code>ProductoClienteRest</code>: 2 s, dos reintentos, circuit breaker y fallback 503', '1 y 2'),
    ('PA-04', 'Consumidor idempotente', '<code>IdempotenciaStore</code> y <code>evento_procesado</code> en ms-solicitudes', '2'),
    ('PA-05', 'API Gateway como entrada única', '<code>RutasGateway</code>; 8081 y 8082 no se publican al host', '1'),
    ('PA-06', 'Spring Security y JWT', '<code>JwtGlobalFilter</code> en el gateway; <code>SeguridadConfig</code>, <code>JwtAuthenticationFilter</code> y <code>@PreAuthorize</code> en los servicios', '1'),
    ('PA-07', 'Id de correlación entre servicios y logs', '<code>CorrelationIdFilter</code> (entrada), <code>CorrelationIdInterceptor</code> (salida REST) y correlationId en el evento', '1 y 2'),
    ('PA-08', 'Documentación OpenAPI', '<code>/swagger-ui.html</code> por servicio y especificación agregada en el gateway', 'tabla de propiedades'),
    ('PA-11', 'Frontend Angular', '<code>frontend</code>: catálogo, formulario y <code>AuthInterceptor</code>', '1'),
    ('COM-01', 'Comunicación REST entre servicios', 'Canal 1 de la figura 2', '2'),
    ('COM-02', 'Eventos obligatorios', 'Canal 2: topic <code>productos.eventos</code>', '2'),
    ('COM-03', 'Respuesta clara si el catálogo no responde', 'Fallback del canal 1: 503 con mensaje y correlationId', '2'),
]

sections = [
    s_como,
    s_vista.replace('__FIG_AR1__', hk.uml(ar1.build(), '<b>Diagrama 1.</b> De izquierda a derecha: navegador, frontend Angular, API Gateway, los dos microservicios con su base de datos y Kafka entre ambos. La píldora de cada caja es el puerto.', 'DIA-01 · RT-02 · PA-05')).replace('__TBL_RUTAS__', hk.table(['Método y ruta (por el gateway)', 'Servicio', 'Rol', 'Respuesta'], [[a, f'<code>{b}</code>', c, d] for a, b, c, d in TBL_RUTAS], 'compact')),
    s_com.replace('__FIG_AR2__', hk.uml(ar2.build(), '<b>Diagrama 2.</b> Dos canales: arriba, la consulta REST síncrona al catálogo con su timeout, reintentos y fallback; abajo, el evento de desactivación por Kafka con su payload y el consumo idempotente.', 'COM-01 · COM-02 · PA-03 · PA-04')).replace('__TBL_CANALES__', hk.table(['Canal', 'Protocolo', 'Quién llama → quién responde', 'Contrato', 'Si falla', 'Requisito'], [[f'<strong>{a}</strong>', b, c, d, e, f] for a, b, c, d, e, f in TBL_CANALES], 'compact')).replace('__TBL_CONTRATOS__', hk.table(['Contrato', 'Campos', 'Dónde vive'], [[a, f'<code>{b}</code>' if '<' not in b else b, c] for a, b, c in TBL_CONTRATOS], 'compact')),
    s_paquetes.replace('__FIG_AR3__', hk.uml(ar3.build(), '<b>Diagrama 3.</b> Cada columna es un microservicio; cada caja, una capa con sus paquetes. Las flechas discontinuas son dependencias y apuntan hacia dentro; la roja con la X es la que el código no debe tener nunca.', 'PA-01 · RT-01')).replace('__TBL_CAPAS__', hk.table(['Capa', 'Paquete raíz', 'Qué contiene', 'Puede importar'], [[a, b, c, d] for a, b, c, d in TBL_CAPAS], 'compact')),
    s_despliegue.replace('__TBL_CONT__', hk.table(['Contenedor', 'Imagen o build', 'Puerto', 'Depende de', 'Volumen', 'Qué hace'], [[a, b, c, d, e, f] for a, b, c, d, e, f in TBL_CONT], 'compact')).replace('__TBL_PROPS__', hk.table(['Propiedad', 'Valor por defecto', 'Dónde'], [[a, b, c] for a, b, c in TBL_PROPS], 'compact')),
    s_traz.replace('__TBL_TRAZ__', hk.table(['Requisito', 'Qué exige', 'Dónde se cumple', 'Figura'], [[f'<strong>{a}</strong>', b, c, d] for a, b, c, d in TRAZ], 'compact')),
    s_decisiones,
]

rail = [
    ('Empezar', [('#como-leer', 'Cómo leer la arquitectura')]),
    ('Arquitectura', [('#vista', '1 · Vista de componentes (DIA-01)'), ('#comunicacion', '2 · Cómo se comunican'), ('#paquetes', '3 · Paquetes y dependencia'), ('#despliegue', 'Despliegue y configuración')]),
    ('Referencia', [('#trazabilidad', 'Trazabilidad'), ('#decisiones', 'Decisiones y límites')]),
]

html = page.page(
    slug='arquitectura',
    title='Arquitectura · Prueba técnica Líder Técnico Java',
    eyebrow='Análisis y diseño · UML · Arquitectura',
    h1='Arquitectura: dos microservicios, dos bases, un broker y un gateway',
    lead='DIA-01 pide los dos microservicios, sus bases de datos, el broker de mensajería y cómo se comunican. La respuesta está en tres figuras: la vista de componentes (frontend Angular, API Gateway, ms-productos, ms-solicitudes, sus dos PostgreSQL y Kafka), los dos canales (REST síncrono para consultar el catálogo y eventos para avisar de una desactivación) y los paquetes de cada servicio con su regla de dependencia.',
    notices=['<strong>Del PDF al diagrama:</strong> DIA-01 pide la arquitectura; RT-02 una base por microservicio; RT-03 REST y eventos; RT-06 docker compose; PA-05 el gateway; PA-01 la hexagonal. Cada caja de la figura 1 sale de una de esas reglas.',
             'Los diagramas están en SVG dentro de la página: se pueden ampliar y exportar sin perder calidad.'],
    badges=['2 servicios', '2 bases PostgreSQL', 'Kafka · 1 topic', 'DIA-01 · RT-02 · RT-06'],
    rail=rail,
    sections=sections,
    foot='Arquitectura · Prueba técnica Líder Técnico Java · Dec 16, 2026. <a href="index.html">Volver al índice</a> · <a href="casos-de-uso.html">Casos de uso</a> · <a href="diagrama-de-clases.html">Diagrama de clases</a> · <a href="diagrama-de-secuencia.html">Diagrama de secuencia</a> · <a href="diagrama-de-estados.html">Diagrama de estados</a> · <a href="modelo-de-datos.html">Modelo de datos</a> · <a href="despliegue.html">Despliegue</a> · <a href="especificacion-implementacion.md">Especificación (.md)</a> · <a href="plan-implementacion.html">Plan de implementación</a>.',
    rail_foot='Análisis y diseño · Arquitectura<br>2 servicios · 2 bases · 1 broker<br>DIA-01 · RT-02 · PA-05',
    extra_links='<a class="back" href="modelo-de-datos.html">← Modelo de datos</a>',
)

io.open(OUT, 'w', encoding='utf-8').write(html)
print('written', OUT, len(html), 'chars')
