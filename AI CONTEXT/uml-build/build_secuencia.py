# -*- coding: utf-8 -*-
"""Construye docs/diagrama-de-secuencia.html"""
import io
import os

import htmlkit as hk
import page
import sd1
import sd2
import sd3
import sd4

OUT = os.path.join(page.DOC, 'diagrama-de-secuencia.html')


def R(*ids):
    return ' '.join(hk.rid(i) for i in ids)


def dot(color):
    return f'<span class="dot" style="background:{color}"></span>'


s_como = """
      <section id="como-leer">
        <h2>Cómo leer estas secuencias</h2>
        <p>Las cuatro figuras recorren el mismo sistema de arriba abajo: cada caja es un objeto que participa (una clase del <a href="diagrama-de-clases.html">diagrama de clases</a>), la línea discontinua es su línea de vida y cada flecha es un mensaje. El orden de lectura es el de los números, de arriba abajo.</p>
        <div class="grid-cards">
          <div class="mini"><h4>Diagrama 1</h4><span class="big">Crear con éxito</span><p>DIA-03: del formulario Angular al 201 con la solicitud PENDIENTE, pasando por los dos microservicios.</p></div>
          <div class="mini"><h4>Diagrama 2</h4><span class="big">Errores de la creación</span><p>409 por duplicado, 201 con RECHAZADA y motivo, y 503 si el catálogo no responde.</p></div>
          <div class="mini"><h4>Diagrama 3</h4><span class="big">Aprobación</span><p>SOL-02: exigir PENDIENTE, revalidar el catálogo, aprobar y guardar.</p></div>
          <div class="mini"><h4>Diagrama 4</h4><span class="big">Evento de desactivación</span><p>COM-02 y PA-04: publicar tras el commit y consumir el evento una sola vez.</p></div>
        </div>
        <div class="lit">
          <ul>
            <li><strong>Mensaje síncrono:</strong> flecha continua con punta llena. El emisor espera la respuesta y el número indica el orden de la llamada.</li>
            <li><strong>Respuesta:</strong> flecha discontinua con punta abierta. Devuelve el control y, cuando aplica, el dato o el código HTTP.</li>
            <li><strong>Barra de activación:</strong> franja estrecha sobre la línea de vida; el objeto está ejecutando mientras dura.</li>
            <li><strong>Marco <code>alt</code>:</strong> fragmento alternativo. Cada rama empieza con su condición entre corchetes y solo se ejecuta una. En el diagrama 3, las ramas D y E comparten marco.</li>
            <li><strong>Nota:</strong> recuadro ámbar con la decisión de diseño o el requisito que explica el paso; no es un mensaje.</li>
          </ul>
        </div>
        <div class="note"><strong>El gateway está en las tres primeras secuencias a propósito:</strong> el frontend nunca llama a un microservicio por su puerto (PA-05) y la respuesta vuelve por los mismos saltos. En la cuarta no aparece porque el evento no viaja por HTTP.</div>
      </section>
"""

s_creacion = """
      <section id="creacion">
        <h2>Diagrama 1 · Crear una solicitud con éxito</h2>
        <p>Es el flujo que pide <strong>DIA-03</strong> y el que más se pregunta en una entrevista: qué pasa, en qué orden, cuando el cliente crea una solicitud y todo sale bien. La petición entra por el gateway, el controlador la convierte en un comando, el caso de uso comprueba que no haya una pendiente igual, valida el producto contra el catálogo por REST y guarda la solicitud en estado PENDIENTE.</p>
        __FIG_SD1__
        <div class="lit">
          <ul>
            <li><strong>Pasos 1 y 2 · Entrada única.</strong> <code>AuthInterceptor</code> añade <code>Authorization: Bearer</code> y <code>X-Correlation-Id</code>; el gateway valida el token con <code>JwtGlobalFilter</code> y enruta por prefijo. El frontend no sabe en qué puerto vive cada servicio.</li>
            <li><strong>Paso 3 · El controlador no decide.</strong> <code>SolicitudController</code> traduce HTTP a un comando y llama a <code>crear(cmd)</code> en el puerto <code>GestionSolicitudesUseCase</code>. No conoce el repositorio ni el catálogo.</li>
            <li><strong>Paso 4 · RN-05 antes de gastar una llamada.</strong> <code>existePendiente(doc, codigo)</code> se resuelve en la base de solicitudes. Si hay una pendiente igual no se llega al catálogo: es la rama A del diagrama 2.</li>
            <li><strong>Pasos 5 a 7 · La llamada REST.</strong> <code>ProductoClienteRest</code> pide <code>GET /api/productos/{codigo}</code> a MS Productos. En MS Productos, <code>@Cacheable("productos")</code> evita ir a la base cuando la consulta ya está en caché.</li>
            <li><strong>Paso 8 · Validación en orden.</strong> <code>ValidadorSolicitud.validar(producto, monto, moneda)</code> devuelve vacío si todo pasa; si no, el primer motivo.</li>
            <li><strong>Paso 9 · Nace PENDIENTE.</strong> <code>Solicitud.crear(datos, producto)</code> guarda la instantánea <code>ProductoConsultado</code>, así que la solicitud no depende del catálogo para leerse después.</li>
            <li><strong>Paso 10 y respuesta · 201.</strong> <code>guardar(solicitud)</code> y <code>201 Created</code> con el id y el estado. La respuesta vuelve por el gateway y el frontend.</li>
          </ul>
        </div>
        __TBL_SD1__
      </section>
"""

s_errores = """
      <section id="errores">
        <h2>Diagrama 2 · Los tres errores de la creación</h2>
        <p>Las tres ramas son alternativas al paso 3 y excluyentes. El orden en que se comprueban importa: primero el duplicado, que no necesita al catálogo; después la validación con el producto ya consultado; y si el catálogo no contesta, no hay nada que validar.</p>
        __FIG_SD2__
        <div class="lit">
          <ul>
            <li><strong>Rama A · 409 por duplicado (RN-05).</strong> <code>existePendiente</code> devuelve <code>true</code>: el servicio no crea registro y responde 409. Si dos peticiones iguales llegan a la vez, el índice único parcial de la tabla es el que decide; la comprobación en el servicio es la que da el mensaje claro.</li>
            <li><strong>Rama B · 201 con RECHAZADA y motivo (SOL-01).</strong> Si <code>validar</code> devuelve un motivo (<code>PRODUCTO_INACTIVO</code>, <code>MONEDA_NO_COINCIDE</code>, <code>MONTO_INSUFICIENTE</code>), la solicitud se guarda igualmente con estado RECHAZADA y el motivo viaja en la respuesta. No se descarta: el requisito pide motivo y trazabilidad.</li>
            <li><strong>El 404 del catálogo también es una rechazada.</strong> Si el producto no existe, el <code>GET</code> responde 404; <code>obtenerProducto</code> lo traduce a producto inexistente y <code>validar</code> devuelve <code>PRODUCTO_NO_EXISTE</code>. El resto del camino es el de la rama B.</li>
            <li><strong>Rama C · 503 con mensaje claro (COM-03, PA-03).</strong> <code>ProductoClienteRest</code> espera 2 s, reintenta dos veces con espera y, si el circuito está abierto, ni siquiera intenta: el <code>fallback</code> responde 503. El fallback no escribe nada, así que no hay solicitud a medias.</li>
            <li><strong>Reintento sin duplicar.</strong> El cliente recibe el <code>X-Correlation-Id</code> en la respuesta y lo reenvía al reintentar; como no se creó nada, el reintento no puede chocar con RN-05.</li>
          </ul>
        </div>
        __TBL_SD2__
      </section>
"""

s_aprobacion = """
      <section id="aprobacion">
        <h2>Diagrama 3 · Aprobar una solicitud pendiente</h2>
        <p>Aprobar no es un cambio de estado a ciegas. Antes de aprobar hay dos comprobaciones: que la solicitud siga PENDIENTE (SOL-02) y que el producto siga siendo válido en el catálogo, porque entre la creación y la aprobación pudo desactivarse. Revalidar cuesta una llamada REST y evita aprobar lo que el evento aún no alcanzó a rechazar.</p>
        __FIG_SD3__
        <div class="lit">
          <ul>
            <li><strong>Pasos 1 y 2 · El rol cambia.</strong> La llamada sale del frontend con el token del asesor; el gateway y <code>@PreAuthorize("hasRole('ASESOR')")</code> exigen ese rol. Un cliente autenticado recibe 403, no 401.</li>
            <li><strong>Paso 4 · Si el id no existe, 404.</strong> <code>buscarPorId(id)</code> devuelve vacío y el caso de uso responde no encontrado; el camino no sigue.</li>
            <li><strong>Paso 5 · SOL-02.</strong> <code>exigirEstadoPendiente()</code> es lo primero que hace <code>aprobar</code>. Si la solicitud ya está APROBADA o RECHAZADA, la rama D responde 409 sin escribir nada.</li>
            <li><strong>Pasos 6 a 8 · Revalidación.</strong> Se repiten <code>obtenerProducto</code> y <code>validar</code> con el catálogo actual. Si el catálogo no responde, la rama E responde 503 y la solicitud sigue PENDIENTE: no se aprueba ni se pierde (COM-03).</li>
            <li><strong>Paso 9 · El agregado decide.</strong> <code>aprobar(asesor)</code> pasa el estado a APROBADA y actualiza <code>actualizadoEn</code>; después <code>guardar</code> y <code>200</code> con la solicitud.</li>
            <li><strong>Si al revalidar ya no cumple.</strong> Cuando <code>validar</code> devuelve un motivo (por ejemplo <code>PRODUCTO_INACTIVO</code>), la aprobación no se ejecuta: la solicitud pasa a RECHAZADA con ese motivo. Es el mismo desenlace que la rama B del diagrama 2, visto desde la aprobación.</li>
          </ul>
        </div>
        __TBL_SD3__
      </section>
"""

s_evento = """
      <section id="evento">
        <h2>Diagrama 4 · El evento de desactivación y su consumo idempotente</h2>
        <p>La parte A es MS Productos: desactivar no borra la fila, cambia el estado, vacía la caché y publica un evento cuando la transacción ya confirmó. La parte B es MS Solicitudes: el listener recibe el evento y rechaza las solicitudes pendientes de ese producto una sola vez, aunque el broker reenvíe el mensaje.</p>
        __FIG_SD4__
        <div class="lit">
          <ul>
            <li><strong>Pasos 1 a 3 · Desactivar sin borrar.</strong> <code>Producto.desactivar()</code> pasa a INACTIVO; <code>guardar()</code> y <code>@CacheEvict(allEntries = true)</code> van en la misma transacción. El catálogo deja de servir el producto desde caché.</li>
            <li><strong>Paso 4 · El evento sale tras el commit.</strong> <code>KafkaEventoPublisher.publicar(evento)</code> escribe en <code>productos.eventos</code> cuando la transacción ya confirmó. El evento lleva id (UUID), código del producto, <code>ocurridoEn</code> y el <code>correlationId</code>; no lleva el agregado.</li>
            <li><strong>Paso 6 · El comando del evento.</strong> <code>ProductoDesactivadoListener.onProductoDesactivado(evento)</code> llama a <code>rechazarPendientes(codigo, eventoId)</code> en el caso de uso. El listener no contiene reglas: traduce el mensaje a intención.</li>
            <li><strong>Pasos 7 y 8 · Idempotencia (PA-04).</strong> <code>IdempotenciaStore.procesarUnaVez(eventoId, accion)</code> inserta el <code>eventoId</code> en <code>evento_procesado</code>, cuya clave primaria es ese id. Si el insert choca, la acción no se ejecuta.</li>
            <li><strong>Paso 9 · Rechazo masivo.</strong> La acción es <code>SolicitudRepository.rechazarPendientes(codigo)</code>: un <code>UPDATE</code> sobre las solicitudes de ese producto que estén PENDIENTE. Cada una pasa a RECHAZADA con motivo <code>PRODUCTO_DESACTIVADO</code>; las cerradas no se tocan (SOL-02).</li>
            <li><strong>Reenvío del broker.</strong> La segunda entrega termina en la primera línea: <code>false</code>, cero solicitudes y ack. El resultado no cambia, que es lo que pide PA-04.</li>
          </ul>
        </div>
        __TBL_SD4__
      </section>
"""

s_traz = """
      <section id="trazabilidad">
        <h2>Trazabilidad: de requisito a secuencia</h2>
        <p>Qué requisito del documento original queda demostrado en cada figura y en qué paso. Los códigos PRD, SOL, COM, RN, PA y DIA son los del PDF; los nombres de clases y métodos son los del diagrama de clases.</p>
        __TBL_TRAZ__
      </section>
"""

s_part = """
      <section id="participantes">
        <h2>Participantes y su clase en el diagrama de clases</h2>
        <p>Cada línea de vida de las figuras existe en el diagrama de clases con ese nombre. La tabla sirve para saltar de la secuencia a la clase cuando el entrevistador pregunta por una responsabilidad concreta.</p>
        __TBL_PART__
      </section>
"""

s_decisiones = """
      <section id="decisiones">
        <h2>Decisiones y límites de estas secuencias</h2>
        <p>Lo que hay detrás de cada dibujo, en el orden en que lo explicaría en la entrevista, y lo que dejé fuera para no repetir información.</p>
        <div class="steps-n">
          <div class="step-n"><span class="n">1</span><p><strong>El gateway en todas las secuencias del frontend.</strong> Es la entrada única de PA-05: si el frontend llamara directo a un microservicio, el diagrama estaría describiendo un sistema que no construí.</p></div>
          <div class="step-n"><span class="n">2</span><p><strong>La respuesta vuelve salto a salto.</strong> Dibujarla de un tirón desde el servicio hasta Angular ahorraría filas, pero taparía que el gateway está en medio. Cada respuesta se dibuja desde el objeto que atendió hasta el que llamó.</p></div>
          <div class="step-n"><span class="n">3</span><p><strong>RN-05 se comprueba antes de llamar al catálogo.</strong> Además de ser más barato, deja el duplicado como una decisión local de MS Solicitudes. El índice único parcial cubre la carrera que la comprobación no puede cubrir.</p></div>
          <div class="step-n"><span class="n">4</span><p><strong>La aprobación revalida el catálogo.</strong> Entre crear y aprobar puede pasar cualquier cosa; si el producto se desactivó y el evento viene en camino, la revalidación lo detecta antes de aprobar. Cuesta una llamada REST por aprobación.</p></div>
          <div class="step-n"><span class="n">5</span><p><strong>El fallback no escribe.</strong> Ante una caída del catálogo, la solicitud no se guarda ni se aprueba: es la lectura literal de COM-03, «ni aprobarse por error ni perderse en silencio».</p></div>
          <div class="step-n"><span class="n">6</span><p><strong>El evento se publica tras el commit y sin outbox.</strong> Se acepta una ventana pequeña en la que el commit ya ocurrió y el evento aún no salió; se cubre con el reintento del publicador y con un consumidor idempotente. Un outbox transaccional sería el siguiente paso si el sistema tuviera que garantizar entrega exacta.</p></div>
          <div class="step-n"><span class="n">7</span><p><strong>Idempotencia y rechazo en la misma transacción.</strong> El <code>INSERT</code> del <code>eventoId</code> y el <code>UPDATE</code> de las pendientes se confirman juntos; si el proceso cae a mitad, no queda marcado como procesado y el broker puede reenviar.</p></div>
          <div class="step-n"><span class="n">8</span><p><strong>Qué queda fuera de estas figuras.</strong> Las consultas (<code>GET /api/solicitudes/{id}</code>, el listado paginado y el catálogo con filtros) no tienen secuencia propia: son lecturas sin reglas de escritura y se leen en el <a href="diagrama-de-clases.html#hexagonal-solicitudes">diagrama 4 de clases</a>. Tampoco dibujé el 401, el 403 y el 404 en detalle (van en las ramas de error de los controladores), ni la máquina de estados del circuit breaker, que se dibuja en el <a href="diagrama-de-estados.html#circuito">diagrama 3 de estados</a>.</p></div>
        </div>
        <div class="note"><strong>Si tuviera que defender una sola figura:</strong> el diagrama 1. En él están la entrada única, la comprobación de duplicidad, la llamada REST al otro microservicio, la validación en orden estable, la instantánea del producto y la respuesta 201. Los otros tres son ese mismo dibujo con algo que falla.</div>
      </section>
"""

TBL_SD1 = [
    ('1 – 3', 'Entrada única, autenticación y correlación', '<code>AuthInterceptor</code><br><code>RutasGateway</code> · <code>JwtGlobalFilter</code><br><code>SolicitudController</code>', R('PA-05', 'PA-06', 'PA-07')),
    ('4', 'Un cliente no puede tener dos pendientes del mismo producto', '<code>SolicitudRepository.existePendiente(doc, codigo)</code>', R('RN-05')),
    ('5 – 7', 'Validación del producto por REST, con caché en el catálogo', '<code>ProductoCatalogoPort.obtenerProducto(codigo)</code><br><code>ProductoClienteRest</code> · <code>GET /api/productos/{codigo}</code>', R('COM-01', 'PA-02')),
    ('8', 'Orden estable: existe, activo, moneda y monto mínimo', '<code>ValidadorSolicitud.validar(producto, monto, moneda)</code>', R('SOL-01', 'RN-02', 'RN-03')),
    ('9', 'La solicitud nace PENDIENTE con la instantánea del producto', '<code>Solicitud.crear(datos, producto)</code> · <code>ProductoConsultado</code>', R('SOL-01')),
    ('10 y respuesta', 'Persistencia y respuesta 201', '<code>SolicitudJpaAdapter.guardar(solicitud)</code>', R('SOL-01', 'DIA-03')),
]

TBL_SD2 = [
    ('A', '<code>existePendiente = true</code>', '409 Conflict <code>{codigo, mensaje}</code>', 'ninguno: no se inserta nada', R('RN-05')),
    ('B', '<code>validar()</code> devuelve un motivo', '201 Created <code>{estado: RECHAZADA, motivoRechazo}</code>', 'INSERT con estado RECHAZADA y el motivo', R('SOL-01')),
    ('B · 404', '<code>GET /api/productos/{codigo}</code> responde 404', '201 Created · motivo <code>PRODUCTO_NO_EXISTE</code>', 'INSERT con estado RECHAZADA', R('SOL-01', 'COM-01')),
    ('C', 'timeout, reintentos agotados o circuito abierto', '503 Service Unavailable <code>{mensaje, correlationId}</code>', 'ninguno', R('COM-03', 'PA-03')),
]

TBL_SD3 = [
    ('1 – 3', 'Otro endpoint y otro rol: el asesor aprueba una solicitud que ya existe', '<code>POST /api/solicitudes/{id}/aprobacion</code><br><code>aprobar(id, asesor)</code>', R('SOL-02', 'PA-06')),
    ('4 – 5', 'No aplica RN-05: se busca por id y se exige PENDIENTE', '<code>buscarPorId(id)</code><br><code>Solicitud.exigirEstadoPendiente()</code>', R('SOL-02')),
    ('6 – 9', 'Se revalida el catálogo antes de aprobar', '<code>ProductoCatalogoPort.obtenerProducto(codigo)</code><br><code>ValidadorSolicitud.validar</code> · <code>Solicitud.aprobar(asesor)</code>', R('COM-01', 'SOL-02')),
    ('D', 'Ya está APROBADA o RECHAZADA: 409 sin tocar nada', '<code>EstadoSolicitud.esFinal()</code>', R('SOL-02')),
    ('E', 'El catálogo no responde o el circuito está abierto: 503', '<code>ProductoClienteRest.fallback(codigo, ex)</code>', R('COM-03', 'PA-03')),
]

TBL_SD4 = [
    ('1 – 3', 'Desactivar sin borrar y refrescar la caché', '<code>Producto.desactivar()</code><br><code>@CacheEvict(allEntries = true)</code>', R('PRD-05', 'PA-02')),
    ('4', 'El evento se publica después del commit, con id y correlación', '<code>ProductoEventoPublisher.publicar(evento)</code><br><code>KafkaEventoPublisher</code> · topic <code>productos.eventos</code>', R('COM-02')),
    ('5 y 6', 'Entrega al consumidor y traducción a caso de uso', '<code>ProductoDesactivadoListener.onProductoDesactivado(evento)</code>', R('COM-02')),
    ('7 y 8', 'Un mensaje se procesa una sola vez', '<code>IdempotenciaStore.procesarUnaVez(eventoId, accion)</code><br><code>EventoProcesado</code>', R('PA-04')),
    ('9', 'Rechazo masivo y atómico de las pendientes', '<code>SolicitudRepository.rechazarPendientes(codigo)</code><br><code>Solicitud.rechazar(motivo)</code>', R('COM-02', 'SOL-01')),
    ('Reenvío', 'Sin efectos y sin error', 'PK duplicada en <code>evento_procesado</code> → <code>false</code>', R('PA-04')),
    ('Cierre', 'Solo se tocan las PENDIENTE', "<code>WHERE estado = 'PENDIENTE'</code>", R('SOL-02')),
]

TRAZ = [
    ('DIA-03', 'Secuencia de creación que pasa por los dos microservicios', 'Crear con éxito y sus tres errores', '1 y 2'),
    ('SOL-01', 'Crear: pendiente o rechazada con motivo', '201 en los dos casos; la rechazada lleva el motivo en el cuerpo', '1 y 2'),
    ('SOL-02', 'Aprobar una solicitud pendiente', 'Exigir PENDIENTE, revalidar, aprobar; 409 si está cerrada', '3 y 4'),
    ('SOL-03', 'Consultar por id y listar por cliente', 'No es una secuencia de escritura: los <code>GET</code> están en el <a href="diagrama-de-clases.html#hexagonal-solicitudes">diagrama 4 de clases</a>', '—'),
    ('COM-01', 'Validación REST al crear y al aprobar', '<code>obtenerProducto</code> → <code>GET /api/productos/{codigo}</code>', '1, 2 y 3'),
    ('COM-02', 'Evento al desactivar y rechazo de pendientes', 'Publicar tras el commit y consumir en MS Solicitudes', '4'),
    ('COM-03', 'Caída del catálogo: respuesta clara, nada se pierde', 'Rama C en creación y rama E en aprobación; el fallback no escribe', '2 y 3'),
    ('RN-05', 'Un cliente, una sola pendiente por producto', '<code>existePendiente</code> antes del catálogo; índice único parcial', '1 y 2'),
    ('PA-02', 'Caché que se actualiza al cambiar el producto', 'Consulta de productos desde caché; <code>@CacheEvict</code> al desactivar', '1 y 4'),
    ('PA-03', 'Timeout, reintentos y circuit breaker', 'Timeout de 2 s, dos reintentos y fallback con 503', '2 y 3'),
    ('PA-04', 'Consumidor idempotente', '<code>evento_procesado</code> con el <code>eventoId</code> como clave primaria', '4'),
    ('PA-05', 'API Gateway como entrada única', 'Todas las llamadas del frontend entran por <code>RutasGateway</code>', '1, 2 y 3'),
    ('PA-06', 'Spring Security y JWT', '<code>JwtGlobalFilter</code> y <code>@PreAuthorize(ASESOR)</code> en la aprobación', '1, 2 y 3'),
    ('PA-07', 'Id de correlación entre servicios y en los logs', 'Cabecera, MDC, llamada saliente y evento', '1, 2, 3 y 4'),
]

PART = [
    ('SolicitudFormComponent · SolicitudService', '<a href="diagrama-de-clases.html#transversales">Diagrama 6</a> · Angular', 'Inicia la petición; <code>AuthInterceptor</code> añade token y correlación'),
    ('RutasGateway', '<a href="diagrama-de-clases.html#transversales">Diagrama 5</a> · transversal', 'Entrada única; <code>JwtGlobalFilter</code> valida el token y el rol'),
    ('SolicitudController', '<a href="diagrama-de-clases.html#hexagonal-solicitudes">Diagrama 4</a> · MS Solicitudes', 'Adaptador de entrada REST; traduce HTTP a comandos'),
    ('GestionSolicitudesServicio', '<a href="diagrama-de-clases.html#hexagonal-solicitudes">Diagrama 4</a> · MS Solicitudes', 'Caso de uso: crear, aprobar, buscar y <code>rechazarPendientes</code>'),
    ('SolicitudJpaAdapter', '<a href="diagrama-de-clases.html#hexagonal-solicitudes">Diagrama 4</a> · MS Solicitudes', 'Adaptador de salida JPA; guarda y consulta solicitudes'),
    ('ProductoClienteRest', '<a href="diagrama-de-clases.html#hexagonal-solicitudes">Diagramas 4 y 5</a>', 'Adaptador REST con timeout, reintentos, circuit breaker y fallback'),
    ('ProductoController', '<a href="diagrama-de-clases.html#hexagonal-productos">Diagrama 3</a> · MS Productos', 'Adaptador de entrada REST del catálogo'),
    ('ProductoJpaAdapter', '<a href="diagrama-de-clases.html#hexagonal-productos">Diagrama 3</a> · MS Productos', 'Adaptador de salida JPA del catálogo'),
    ('ProductoDesactivadoListener', '<a href="diagrama-de-clases.html#hexagonal-solicitudes">Diagrama 4</a> · MS Solicitudes', 'Adaptador de entrada de mensajería'),
    ('IdempotenciaStore · EventoProcesado', '<a href="diagrama-de-clases.html#transversales">Diagrama 5</a> · transversal', 'Registra el <code>eventoId</code> en la misma transacción que el rechazo'),
    ('KafkaEventoPublisher', '<a href="diagrama-de-clases.html#hexagonal-productos">Diagrama 3</a> · MS Productos', 'Publica en <code>productos.eventos</code> después del commit'),
]

sections = [
    s_como,
    s_creacion.replace('__FIG_SD1__', hk.uml(sd1.build(), '<b>Diagrama 1.</b> Crear una solicitud con éxito: el cliente llama al gateway, el caso de uso comprueba RN-05, valida el producto por REST en MS Productos y guarda la solicitud en estado PENDIENTE.', 'DIA-03 · SOL-01 · COM-01')).replace('__TBL_SD1__', hk.table(['Paso', 'Qué resuelve', 'Clase o método', 'Requisito'], TBL_SD1, 'compact')),
    s_errores.replace('__FIG_SD2__', hk.uml(sd2.build(), '<b>Diagrama 2.</b> Los tres errores de la creación en un marco <code>alt</code>: 409 por duplicado (A), 201 con RECHAZADA y motivo (B) y 503 con mensaje claro cuando el catálogo no responde (C).', 'RN-05 · SOL-01 · COM-03 · PA-03')).replace('__TBL_SD2__', hk.table(['Rama', 'Condición', 'Respuesta', 'Efecto en la base de datos', 'Requisito'], TBL_SD2, 'compact')),
    s_aprobacion.replace('__FIG_SD3__', hk.uml(sd3.build(), '<b>Diagrama 3.</b> Aprobar: se exige el estado PENDIENTE, se revalida el catálogo y se guarda APROBADA; 409 si ya estaba cerrada (D) y 503 si el catálogo no responde (E).', 'SOL-02 · COM-01 · COM-03')).replace('__TBL_SD3__', hk.table(['Paso', 'Qué cambia respecto a la creación', 'Clase o método', 'Requisito'], TBL_SD3, 'compact')),
    s_evento.replace('__FIG_SD4__', hk.uml(sd4.build(), '<b>Diagrama 4.</b> El evento de desactivación: MS Productos publica tras el commit y MS Solicitudes lo consume una sola vez, con el <code>eventoId</code> como clave primaria y el rechazo de pendientes en la misma transacción.', 'COM-02 · PA-04 · SOL-02')).replace('__TBL_SD4__', hk.table(['Paso', 'Qué garantiza', 'Clase o método', 'Requisito'], TBL_SD4, 'compact')),
    s_traz.replace('__TBL_TRAZ__', hk.table(['Requisito', 'Qué exige', 'Dónde se ve en estas páginas', 'Diagrama'], [[f'<strong>{a}</strong>', b, c, d] for a, b, c, d in TRAZ], 'compact')),
    s_part.replace('__TBL_PART__', hk.table(['Línea de vida', 'Clase en el diagrama de clases', 'Papel en la secuencia'], PART, 'compact')),
    s_decisiones,
]

rail = [
    ('Empezar', [('#como-leer', 'Cómo leer las secuencias')]),
    ('Secuencias', [('#creacion', '1 · Creación con éxito'), ('#errores', '2 · Errores de la creación'), ('#aprobacion', '3 · Aprobación'), ('#evento', '4 · Evento e idempotencia')]),
    ('Referencia', [('#trazabilidad', 'Trazabilidad'), ('#participantes', 'Participantes y clases'), ('#decisiones', 'Decisiones y límites')]),
]

html = page.page(
    slug='diagrama-de-secuencia',
    title='Diagrama de secuencia · Prueba técnica Líder Técnico Java',
    eyebrow='Análisis y diseño · UML · Diagrama de secuencia',
    h1='Diagrama de secuencia: crear, aprobar y consumir el evento',
    lead='Cuatro secuencias sobre las mismas líneas de vida: la creación de una solicitud que pasa por los dos microservicios (DIA-03), sus tres desenlaces de error, la aprobación con revalidación del catálogo y el consumo idempotente del evento de desactivación. Los nombres de clases, métodos y endpoints son los del diagrama de clases.',
    notices=['<strong>DIA-03:</strong> el diagrama 1 es el flujo de creación que pide el PDF. Los otros tres muestran lo que se pregunta en la entrevista: qué pasa cuando algo falla y por qué no se pierde ni se aprueba nada por error.',
             'Cada figura es un SVG dentro de la página: se puede ampliar y exportar sin perder calidad.'],
    badges=['4 secuencias', 'DIA-03', 'COM-01 · COM-02 · COM-03', 'PA-03 · PA-04 · PA-07'],
    rail=rail,
    sections=sections,
    foot='Diagramas de secuencia · Prueba técnica Líder Técnico Java · Dec 16, 2026. <a href="index.html">Volver al índice</a> · <a href="casos-de-uso.html">Casos de uso</a> · <a href="diagrama-de-clases.html">Diagrama de clases</a> · <a href="diagrama-de-estados.html">Diagrama de estados</a> · <a href="modelo-de-datos.html">Modelo de datos</a> · <a href="arquitectura.html">Arquitectura</a> · <a href="despliegue.html">Despliegue</a> · <a href="especificacion-implementacion.md">Especificación (.md)</a> · <a href="plan-implementacion.html">Plan de implementación</a>.',
    rail_foot='Análisis y diseño · UML<br>4 secuencias en SVG<br>DIA-03 · COM-01 … COM-03',
    extra_links='<a class="back" href="diagrama-de-clases.html">← Diagrama de clases</a> <a class="back" href="diagrama-de-estados.html">Diagrama de estados →</a>',
)

io.open(OUT, 'w', encoding='utf-8').write(html)
print('written', OUT, len(html), 'chars')
