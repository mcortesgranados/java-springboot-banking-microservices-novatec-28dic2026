# -*- coding: utf-8 -*-
"""Construye doc/diagrama-de-clases.html"""
import io
import os

import cd1
import cd2
import cd3
import cd4
import cd5
import cd6
import htmlkit as hk
import page

OUT = os.path.join(page.DOC, 'diagrama-de-clases.html')


def R(*ids):
    return ' '.join(hk.rid(i) for i in ids)


def dot(color):
    return f'<span class="dot" style="background:{color}"></span>'


s_como = f"""
      <section id="como-leer">
        <h2>Cómo leer estos diagramas</h2>
        <p>Seis diagramas de clases: dos de dominio (qué sabe el negocio), dos de puertos y adaptadores (cómo entra y sale una petición) y dos de infraestructura (seguridad, caché, resiliencia, idempotencia, gateway y frontend). El color de la cabecera indica el tipo de pieza; la notación de las flechas es UML estándar.</p>
        <div class="grid-cards">
          <div class="mini"><h4>{dot('#0b3d70')}Agregado</h4><span class="big">Producto, Solicitud</span><p>Raíz de consistencia. Lo único que el repositorio guarda y devuelve.</p></div>
          <div class="mini"><h4>{dot('#0f766e')}Objeto de valor</h4><span class="big">CodigoProducto, Monto, TasaInteres</span><p>Inmutable. Valida en el constructor: no existe un valor inválido.</p></div>
          <div class="mini"><h4>{dot('#e9f9f2')}Enumeración</h4><span class="big">TipoProducto, EstadoSolicitud</span><p>Algunas con comportamiento, como <code>admite(Moneda)</code>.</p></div>
          <div class="mini"><h4>{dot('#e8f2fb')}Puerto</h4><span class="big">UseCase, Repository, Publisher</span><p>Interfaz que define el dominio o la aplicación. No sabe de HTTP, JPA ni Kafka.</p></div>
          <div class="mini"><h4>{dot('#0f4c8a')}Servicio</h4><span class="big">GestionProductosServicio</span><p>Orquesta el caso de uso; transacción, caché y coordinación.</p></div>
          <div class="mini"><h4>{dot('#3f4f63')}Adaptador</h4><span class="big">Controller, JpaAdapter, Listener</span><p>Traduce tecnología a llamadas al puerto. Reemplazable.</p></div>
          <div class="mini"><h4>{dot('#a15c07')}Transversal</h4><span class="big">Filtros, configuración, store</span><p>Seguridad, correlación, caché, resiliencia, idempotencia y gateway.</p></div>
        </div>
        <div class="lit">
          <ul>
            <li><strong>Visibilidad:</strong> <code>+</code> público, <code>-</code> privado, tal como se escribe en Java. Los tipos van después de los dos puntos.</li>
            <li><strong>Composición (rombo lleno):</strong> el agregado posee la parte y decide su vida. <code>Producto</code> posee su código, su tasa y su monto mínimo.</li>
            <li><strong>Asociación:</strong> línea con multiplicidad y nombre del rol (<code>tipo</code>, <code>moneda</code>, <code>estado</code>).</li>
            <li><strong>Realización (triángulo hueco y línea discontinua):</strong> un adaptador o un servicio implementa un puerto.</li>
            <li><strong>Dependencia (flecha discontinua):</strong> «usa». Un controlador usa un caso de uso; un servicio usa un repositorio.</li>
          </ul>
        </div>
        <div class="note">Los diagramas 1 y 2 son el lenguaje del negocio: si mañana se cambia Kafka por RabbitMQ, no se tocan. Los diagramas 3 a 6 son la fontanería que los conecta con el mundo.</div>
      </section>
"""

s_dom_prod = """
      <section id="dominio-productos">
        <h2>Diagrama 1 · Dominio de productos</h2>
        <p>El agregado <code>Producto</code> concentra el estado del catálogo; las reglas viven en él y en sus objetos de valor, no en el servicio. Por eso un producto no puede existir con tasa negativa: el objeto ni siquiera se construye.</p>
        __FIG_CD1__
        <div class="lit">
          <ul>
            <li><strong>¿Por qué objetos de valor y no <code>BigDecimal</code> sueltos?</strong> Porque la regla «la tasa está entre 0 y 100» se escribe una vez, en <code>TasaInteres</code>, y se cumple en todos los caminos. El servicio no repite validaciones ni puede olvidarlas.</li>
            <li><strong>¿Por qué <code>TipoProducto.admite(Moneda)</code>?</strong> La regla «USD solo en ahorros o CDT» es una propiedad del tipo de producto, no del producto concreto. El método enumera el conocimiento en un solo lugar y evita un <code>if</code> con cinco ramas repartido por el código.</li>
            <li><strong>¿Por qué <code>version</code>?</strong> Es el bloqueo optimista de JPA. Dos administradores editando el mismo producto no se pisan: el segundo recibe 409.</li>
            <li><strong>¿Dónde queda RN-04?</strong> En <code>validarActualizable()</code>, que <code>actualizar()</code> invoca primero. El servicio no necesita preguntar por el estado: el agregado se niega.</li>
          </ul>
        </div>
        __TBL_INV_PROD__
      </section>
"""

s_dom_sol = """
      <section id="dominio-solicitudes">
        <h2>Diagrama 2 · Dominio de solicitudes</h2>
        <p><code>Solicitud</code> es una máquina de estados pequeña: nace PENDIENTE o RECHAZADA, y solo desde PENDIENTE se aprueba o se rechaza. Guarda una instantánea del producto consultado, no una referencia al otro servicio.</p>
        __FIG_CD2__
        <div class="lit">
          <ul>
            <li><strong>Estados:</strong> PENDIENTE, APROBADA y RECHAZADA. <code>esFinal()</code> responde por APROBADA y RECHAZADA: una solicitud cerrada no se toca.</li>
            <li><strong>Motivo:</strong> <code>MotivoRechazo</code> es un enum, no texto libre. Los motivos posibles salen del catálogo (no existe, inactivo, moneda, monto) y del evento (producto desactivado). Un enum evita que cada programador invente su frase.</li>
            <li><strong>Instantánea:</strong> <code>ProductoConsultado</code> guarda nombre, tasa, monto mínimo y moneda tal como estaban al crear la solicitud. Si el catálogo cambia después, la solicitud conserva lo que se le prometió al cliente y se puede consultar sin llamar al otro servicio.</li>
            <li><strong>ValidadorSolicitud</strong> es un servicio de dominio: recibe la instantánea, el monto y la moneda, y devuelve el primer motivo de rechazo en un orden estable. No guarda estado y se prueba con un test de tabla.</li>
            <li><strong>RN-05</strong> se defiende en dos sitios: el validador lo detecta antes de llamar al catálogo, y un índice único parcial lo impide aunque dos peticiones lleguen a la vez.</li>
          </ul>
        </div>
        __TBL_INV_SOL__
      </section>
"""

s_hex_prod = """
      <section id="hexagonal-productos">
        <h2>Diagrama 3 · Puertos y adaptadores de productos</h2>
        <p>La misma petición vista por capas: el controlador traduce HTTP, el servicio orquesta, el agregado decide y los adaptadores hablan con Postgres y con Kafka. El servicio solo conoce interfaces; por eso el broker cambia sin tocar el dominio.</p>
        __FIG_CD3__
        <div class="lit">
          <ul>
            <li><strong>Puerto de entrada</strong> <code>GestionProductosUseCase</code>: lo que la aplicación sabe hacer. El controlador lo consume y no conoce la clase que lo implementa.</li>
            <li><strong>Servicio de aplicación</strong> <code>GestionProductosServicio</code>: abre transacción, invoca al agregado, guarda, publica y vacía la caché. No contiene reglas de negocio, solo el orden de los pasos.</li>
            <li><strong>Puertos de salida</strong> <code>ProductoRepository</code> y <code>ProductoEventoPublisher</code>: lo que la aplicación necesita del exterior. La firma habla de <code>Producto</code>, nunca de <code>ProductoEntity</code>.</li>
            <li><strong>Adaptador JPA</strong>: traduce <code>Producto</code> a <code>ProductoEntity</code> con un mapper y usa <code>ProductoJpaRepository</code>. Es el único lugar con anotaciones de persistencia.</li>
            <li><strong>Caché en las lecturas (PA-02).</strong> <code>@Cacheable("productos")</code> en la consulta por código y en el listado; <code>@CacheEvict(allEntries = true)</code> en las cuatro escrituras. Vaciar todo es aceptable con un catálogo pequeño y evita invalidaciones finas mal hechas.</li>
            <li><strong>Evento después del commit (COM-02).</strong> El adaptador publica cuando la transacción ya confirmó; si el envío falla, se reintenta y el consumidor es idempotente, así que un duplicado no hace daño.</li>
          </ul>
        </div>
        __TBL_CAPAS__
      </section>
"""

s_hex_sol = """
      <section id="hexagonal-solicitudes">
        <h2>Diagrama 4 · Puertos y adaptadores de solicitudes</h2>
        <p>Aquí hay dos entradas (HTTP y mensajería) y dos salidas (base de datos y catálogo). La llamada al catálogo es la única que puede fallar por red, y por eso es la única que lleva resiliencia.</p>
        __FIG_CD4__
        <div class="lit">
          <ul>
            <li><strong>Dos adaptadores de entrada.</strong> <code>SolicitudController</code> atiende al asesor y al cliente; <code>ProductoDesactivadoListener</code> atiende al broker. Los dos entran por el mismo puerto: el caso de uso no distingue de dónde viene la intención.</li>
            <li><strong>Adaptador REST con resiliencia (PA-03).</strong> <code>ProductoClienteRest</code> envuelve la llamada con timeout, reintentos y circuit breaker; si algo falla, el <code>fallback</code> traduce la excepción a un error de dominio que el servicio convierte en 503 con mensaje claro (COM-03).</li>
            <li><strong>El fallback no escribe nada.</strong> Si el catálogo no responde, no se guarda la solicitud ni se aprueba: el cliente reintenta con el mismo id de correlación. Nada se pierde y nada queda aprobado por error.</li>
            <li><strong>Idempotencia pegada al caso de uso (PA-04).</strong> <code>IdempotenciaStore</code> registra el <code>eventoId</code> en la misma transacción que el rechazo; si el broker reenvía, el segundo intento termina en la primera línea.</li>
            <li><strong>Repositorio con consulta de negocio.</strong> <code>existePendiente(doc, codigo)</code> y <code>rechazarPendientes(codigo)</code> son operaciones del puerto, no de un <code>@Query</code> suelto en el servicio: el lenguaje del dominio incluye «rechazar las pendientes de este producto».</li>
          </ul>
        </div>
      </section>
"""

s_transv = """
      <section id="transversales">
        <h2>Diagramas 5 y 6 · Componentes transversales y frontend</h2>
        <p>Lo que rodea a los casos de uso: quién valida el token, quién genera y propaga el id de correlación, dónde se configura la caché y la resiliencia, cómo se garantiza que un evento no se procese dos veces y por dónde entra el frontend.</p>
        __FIG_CD5__
        <div class="lit">
          <ul>
            <li><strong>Seguridad (PA-06).</strong> <code>SeguridadConfig</code> arma la cadena sin estado y registra el filtro; <code>JwtAuthenticationFilter</code> valida el token y convierte la claim de rol en <code>RolUsuario</code>. El controlador solo declara <code>@PreAuthorize</code>.</li>
            <li><strong>Correlación (PA-07).</strong> <code>CorrelationIdFilter</code> toma la cabecera o genera un UUID, lo pone en el MDC y lo devuelve en la respuesta. <code>CorrelationIdInterceptor</code> lo añade a cada llamada saliente; el publicador lo mete en las cabeceras del mensaje.</li>
            <li><strong>Resiliencia (PA-03).</strong> <code>ResilienciaConfig</code> define el circuit breaker y el retry; el adaptador REST los aplica con anotaciones y expone el <code>fallback</code>.</li>
            <li><strong>Idempotencia (PA-04).</strong> <code>EventoProcesado</code> tiene el <code>eventoId</code> como clave primaria: la base de datos es la que garantiza la unicidad, no una consulta previa.</li>
            <li><strong>Gateway (PA-05).</strong> <code>RutasGateway</code> declara los dos prefijos y el filtro global que valida el token antes de enrutar.</li>
          </ul>
        </div>
        __FIG_CD6__
        <div class="lit">
          <ul>
            <li><strong>Frontend (PA-11).</strong> <code>CatalogoComponent</code> lista con filtros y abre el formulario; <code>SolicitudFormComponent</code> arma el <code>FormGroup</code> y muestra el motivo cuando el backend rechaza.</li>
            <li><strong>Servicios Angular.</strong> <code>ProductoService</code> y <code>SolicitudService</code> solo hacen HTTP contra el gateway; no conocen los puertos internos.</li>
            <li><strong>AuthInterceptor.</strong> Añade <code>Authorization</code> y <code>X-Correlation-Id</code>. Cuando el backend responde 503, el formulario muestra «reintente más tarde» y conserva lo escrito.</li>
          </ul>
        </div>
      </section>
"""

s_decisiones = """
      <section id="decisiones">
        <h2>Decisiones de diseño y patrones (PA-01)</h2>
        <p>Lo que hay detrás de los diagramas, en el orden en que lo explicaría en la entrevista. Cada decisión dice qué se gana y qué se paga.</p>
        <div class="steps-n">
          <div class="step-n"><span class="n">1</span><p><strong>Un modelo por microservicio.</strong> Productos y solicitudes tienen su propio <code>Monto</code> y su propio <code>Moneda</code>. Duplicar tres clases es más barato que acoplar dos despliegues; el contrato entre ambos es REST y el evento, no una librería compartida.</p></div>
          <div class="step-n"><span class="n">2</span><p><strong>Agregado rico, servicio delgado.</strong> Las reglas RN-01 a RN-04 viven en <code>Producto</code> y sus objetos de valor. El servicio solo ordena: valida, guarda, publica, invalida.</p></div>
          <div class="step-n"><span class="n">3</span><p><strong>Puertos y adaptadores.</strong> El servicio depende de interfaces; JPA, Kafka y HTTP quedan en los bordes. Cambiar de broker o de base de datos es escribir un adaptador nuevo.</p></div>
          <div class="step-n"><span class="n">4</span><p><strong>Instantánea en vez de referencia.</strong> <code>Solicitud</code> guarda <code>ProductoConsultado</code>. Leer una solicitud no llama a productos, y lo que se le prometió al cliente no cambia si el catálogo cambia.</p></div>
          <div class="step-n"><span class="n">5</span><p><strong>Revalidar al aprobar.</strong> Aprobar vuelve a consultar el catálogo. Evita aprobar una solicitud cuyo producto se desactivó y cuyo evento llegó tarde; cuesta una llamada REST y vale la pena.</p></div>
          <div class="step-n"><span class="n">6</span><p><strong>Idempotencia por clave primaria.</strong> El <code>eventoId</code> es la PK de <code>evento_procesado</code>. Una sola sentencia decide; no hay ventana de carrera entre «consultar» e «insertar».</p></div>
          <div class="step-n"><span class="n">7</span><p><strong>Invalidación gruesa de caché.</strong> Las escrituras vacían la caché completa. Con un catálogo pequeño es correcto y elimina el riesgo de servir un producto viejo; si el catálogo creciera a decenas de miles, se pasaría a invalidar por código.</p></div>
          <div class="step-n"><span class="n">8</span><p><strong>Enumeraciones con comportamiento.</strong> <code>TipoProducto.admite(Moneda)</code> y <code>EstadoSolicitud.esFinal()</code> evitan cadenas de <code>if</code> repartidas y hacen que la regla se lea donde se decide.</p></div>
          <div class="step-n"><span class="n">9</span><p><strong>Evento con puerto propio.</strong> <code>ProductoEventoPublisher</code> es una interfaz del dominio; el adaptador de Kafka es un detalle. El evento lleva id, código, ocurridoEn y correlationId, sin el agregado entero.</p></div>
          <div class="step-n"><span class="n">10</span><p><strong>Fallback que no escribe.</strong> Ante una caída del catálogo, el sistema prefiere decir «reintente» antes que guardar una solicitud que no pudo validar. Es la lectura literal de COM-03.</p></div>
        </div>
        <div class="note"><strong>Qué dejaría fuera con más tiempo:</strong> un <em>outbox</em> transaccional para el evento (hoy se publica tras el commit y se confía en el reintento y en la idempotencia del consumidor), separar lecturas y escrituras en el catálogo si creciera, y pruebas de contrato entre los dos servicios.</div>
      </section>
"""

s_pa = """
      <section id="pa">
        <h2>Cobertura de los puntos adicionales</h2>
        <p>Qué diagrama y qué clase resuelven cada punto adicional. Los tres últimos no son estructura de código: son pruebas y automatización, y por eso se cubren en la entrega y no en una clase.</p>
        __TBL_PA__
      </section>
"""

s_rn = """
      <section id="rn">
        <h2>Cobertura de las reglas de negocio</h2>
        <p>Dónde queda escrita cada regla y con qué prueba se demuestra. Si una regla no tiene prueba, no está implementada: solo está escrita.</p>
        __TBL_RN__
      </section>
"""

INV_PROD = [
    ('El código es único y no cambia', '<code>CodigoProducto</code> es inmutable (sin setter) y la tabla tiene <code>UNIQUE (codigo)</code>', R('RN-01')),
    ('La tasa está entre 0 y 100', '<code>TasaInteres</code> valida en el constructor', R('RN-02')),
    ('El monto mínimo no es negativo', '<code>Monto</code> valida en el constructor', R('RN-02')),
    ('USD solo en ahorros o CDT', '<code>TipoProducto.admite(Moneda)</code>, invocado por <code>Producto.validarMonedaPermitida()</code>', R('RN-03')),
    ('Un producto inactivo no se actualiza', '<code>Producto.validarActualizable()</code>, primero en <code>actualizar()</code>', R('RN-04')),
]

INV_SOL = [
    ('Solo se aprueba o rechaza lo pendiente', '<code>Solicitud.exigirEstadoPendiente()</code>', R('SOL-02')),
    ('Una rechazada siempre tiene motivo', '<code>rechazar(motivo)</code> es la única vía a RECHAZADA y exige el enum', R('SOL-01')),
    ('Una solicitud cerrada no se reabre', '<code>EstadoSolicitud.esFinal()</code>; los estados finales no tienen salida', R('SOL-02')),
    ('Un cliente, una pendiente por producto', '<code>ValidadorSolicitud</code> + índice único parcial en base de datos', R('RN-05')),
    ('El monto inicial no es negativo', '<code>Monto</code> del dominio de solicitudes', R('RN-02')),
]

CAPAS = [
    ('Entrada', '<code>ProductoController</code>', 'Traduce HTTP a la llamada del caso de uso; aplica <code>@Valid</code> y devuelve 201, 200 o 204.'),
    ('Aplicación', '<code>GestionProductosUseCase</code><br><code>GestionProductosServicio</code>', 'Ordena el caso: abre transacción, invoca al agregado, guarda, publica e invalida caché.'),
    ('Dominio', '<code>Producto</code>, <code>CodigoProducto</code>, <code>TasaInteres</code>, <code>Monto</code>, <code>TipoProducto</code>, <code>Moneda</code>, <code>EstadoProducto</code>', 'Invariantes y reglas RN-01 a RN-04. Sin anotaciones de infraestructura.'),
    ('Salida', '<code>ProductoRepository</code><br><code>ProductoEventoPublisher</code>', 'Lo que la aplicación necesita del exterior, expresado en tipos de dominio.'),
    ('Infraestructura', '<code>ProductoJpaAdapter</code>, <code>ProductoJpaRepository</code>, <code>ProductoMapper</code>, <code>KafkaEventoPublisher</code>', 'Detalles reemplazables: SQL, mapeo y publicación.'),
]

PA = [
    ('PA-01', 'Arquitectura hexagonal y patrones', 'Diagramas 1 a 5', 'Puertos y adaptadores, agregado, objeto de valor, servicio de dominio, repositorio y decorador de resiliencia.'),
    ('PA-02', 'Caché que se actualiza al cambiar el producto', 'Diagrama 3', '<code>GestionProductosServicio</code> con <code>@Cacheable</code> / <code>@CacheEvict</code> y <code>CacheConfig</code> (TTL 10 min).'),
    ('PA-03', 'Timeout, reintentos y circuit breaker', 'Diagrama 4', '<code>ProductoClienteRest</code> + <code>ResilienciaConfig</code>; el <code>fallback</code> responde 503.'),
    ('PA-04', 'Consumidor idempotente', 'Diagramas 4 y 5', '<code>IdempotenciaStore</code> + <code>EventoProcesado</code> con <code>eventoId</code> como clave primaria.'),
    ('PA-05', 'API Gateway como entrada única', 'Diagrama 5', '<code>RutasGateway</code> + filtro global de JWT; los servicios no exponen sus puertos.'),
    ('PA-06', 'Spring Security y JWT', 'Diagrama 5', '<code>SeguridadConfig</code>, <code>JwtAuthenticationFilter</code> y <code>RolUsuario</code> (ADMINISTRADOR, ASESOR, CLIENTE).'),
    ('PA-07', 'Id de correlación entre servicios y en los logs', 'Diagrama 5', '<code>CorrelationIdFilter</code> (MDC) y <code>CorrelationIdInterceptor</code> (cabecera saliente y del evento).'),
    ('PA-08', 'OpenAPI / Swagger', 'No es una clase', 'Anotaciones de springdoc en los controladores y especificación agregada en el gateway.'),
    ('PA-09', 'Testcontainers y JaCoCo', 'No es una clase', 'Pruebas de integración de los adaptadores JPA y del listener contra Postgres y Kafka reales; umbral de cobertura en el build.'),
    ('PA-10', 'Pipeline de integración continua', 'No es una clase', 'El mismo <code>mvn verify</code> en cada push, con JUnit, JaCoCo y construcción de imágenes.'),
    ('PA-11', 'Frontend Angular', 'Diagrama 6', '<code>CatalogoComponent</code>, <code>SolicitudFormComponent</code>, <code>ProductoService</code>, <code>SolicitudService</code> y <code>AuthInterceptor</code>.'),
]

RN = [
    ('RN-01', 'Código único e inmutable', '<code>CodigoProducto</code> + <code>UNIQUE</code> en la tabla', 'El código no cambia tras un <code>actualizar()</code>; dos altas con el mismo código dan 409.'),
    ('RN-02', 'Tasa 0–100 y monto no negativo', '<code>TasaInteres</code> y <code>Monto</code>', 'Valores límite: -0.01 y 100.01 lanzan <code>IllegalArgumentException</code>.'),
    ('RN-03', 'USD solo en ahorros o CDT', '<code>TipoProducto.admite(Moneda)</code>', 'USD con <code>CUENTA_CORRIENTE</code> o <code>TARJETA_CREDITO</code> devuelve 400 con el detalle.'),
    ('RN-04', 'Inactivo no se actualiza hasta reactivarse', '<code>Producto.validarActualizable()</code>', 'Actualizar un INACTIVO lanza y el handler responde 409; tras <code>reactivar()</code> vuelve a permitirse.'),
    ('RN-05', 'Un cliente, una pendiente por producto', '<code>ValidadorSolicitud</code> + índice único parcial', 'Dos creaciones seguidas del mismo documento y producto: la segunda da 409.'),
    ('RN-06', 'Consulta por código rápida', '<code>GestionProductosServicio</code> con caché', 'La segunda consulta no llama al repositorio; una escritura invalida la entrada.'),
]

sections = [
    s_como,
    s_dom_prod.replace('__FIG_CD1__', hk.uml(cd1.build(), '<b>Diagrama 1.</b> Producto como agregado: sus doce atributos, siete operaciones y los tres objetos de valor que lo componen; a la derecha, los enums que tipan su estado.', 'Dominio · productos')).replace('__TBL_INV_PROD__', hk.table(['Invariante', 'Dónde vive en el modelo', 'Regla'], INV_PROD, 'compact')),
    s_dom_sol.replace('__FIG_CD2__', hk.uml(cd2.build(), '<b>Diagrama 2.</b> Solicitud como agregado: estado y motivo, la instantánea del producto consultado y el servicio de dominio que decide el rechazo.', 'Dominio · solicitudes')).replace('__TBL_INV_SOL__', hk.table(['Invariante', 'Dónde vive en el modelo', 'Regla'], INV_SOL, 'compact')),
    s_hex_prod.replace('__FIG_CD3__', hk.uml(cd3.build(), '<b>Diagrama 3.</b> De arriba abajo: adaptador de entrada, puerto, servicio, agregado y puertos de salida con sus adaptadores JPA y Kafka.', 'Hexagonal · MS Productos')).replace('__TBL_CAPAS__', hk.table(['Capa', 'Clases', 'Responsabilidad'], CAPAS, 'compact')),
    s_hex_sol.replace('__FIG_CD4__', hk.uml(cd4.build(), '<b>Diagrama 4.</b> Dos adaptadores de entrada (HTTP y mensajería), un servicio, dos puertos de salida y el adaptador REST con circuit breaker y fallback.', 'Hexagonal · MS Solicitudes')),
    s_transv.replace('__FIG_CD5__', hk.uml(cd5.build(), '<b>Diagrama 5.</b> Transversales: seguridad, correlación, caché, resiliencia, rutas del gateway e idempotencia del consumidor.', 'PA-02 … PA-07')).replace('__FIG_CD6__', hk.uml(cd6.build(), '<b>Diagrama 6.</b> Frontend Angular: dos componentes, dos servicios y el interceptor que añade token y correlación.', 'PA-11')),
    s_decisiones,
    s_pa.replace('__TBL_PA__', hk.table(['Punto', 'Qué pide', 'Dónde se ve', 'Clase o mecanismo'], PA, 'compact')),
    s_rn.replace('__TBL_RN__', hk.table(['Regla', 'Qué exige', 'Clase o método', 'Prueba que la demuestra'], RN, 'compact')),
]

rail = [
    ('Empezar', [('#como-leer', 'Cómo leer los diagramas')]),
    ('Dominio', [('#dominio-productos', 'MS Productos'), ('#dominio-solicitudes', 'MS Solicitudes')]),
    ('Arquitectura', [('#hexagonal-productos', 'Hexagonal · productos'), ('#hexagonal-solicitudes', 'Hexagonal · solicitudes'), ('#transversales', 'Transversales y frontend')]),
    ('Decisiones', [('#decisiones', 'Patrones y decisiones'), ('#pa', 'Cobertura de los PA'), ('#rn', 'Cobertura de las RN')]),
]

html = page.page(
    slug='diagrama-de-clases',
    title='Diagrama de clases · Prueba técnica Líder Técnico Java',
    eyebrow='Análisis y diseño · UML · Diagrama de clases',
    h1='Diagrama de clases: dominio, puertos y adaptadores',
    lead='Seis diagramas: el modelo de cada microservicio, la arquitectura hexagonal que lo conecta con el exterior y los componentes que resuelven los puntos adicionales (caché, resiliencia, idempotencia, JWT, gateway y frontend).',
    notices=['<strong>Dominio primero:</strong> las reglas de negocio viven en el agregado y en sus objetos de valor; los servicios solo ordenan los pasos.',
             'Los diagramas están en SVG dentro de la página: se pueden ampliar y también exportar sin perder calidad.'],
    badges=['6 diagramas', 'Agregados y objetos de valor', 'Puertos y adaptadores', 'PA-01 … PA-11'],
    rail=rail,
    sections=sections,
    foot='Diagrama de clases · Prueba técnica Líder Técnico Java · Dec 16, 2026. <a href="index.html">Volver al índice</a> · <a href="casos-de-uso.html">Casos de uso</a> · <a href="diagrama-de-secuencia.html">Diagrama de secuencia</a> · <a href="diagrama-de-estados.html">Diagrama de estados</a> · <a href="modelo-de-datos.html">Modelo de datos</a> · <a href="arquitectura.html">Arquitectura</a> · <a href="despliegue.html">Despliegue</a> · <a href="especificacion-implementacion.md">Especificación (.md)</a> · <a href="plan-implementacion.html">Plan de implementación</a>.',
    rail_foot='Análisis y diseño · UML<br>6 diagramas de clases<br>PA-01 … PA-11 cubiertos',
    extra_links='<a class="back" href="casos-de-uso.html">← Casos de uso</a> <a class="back" href="diagrama-de-secuencia.html">Diagrama de secuencia →</a>',
)

io.open(OUT, 'w', encoding='utf-8').write(html)
print('written', OUT, len(html), 'chars')
