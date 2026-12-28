# -*- coding: utf-8 -*-
"""Construye docs/diagrama-de-estados.html"""
import io
import os

import htmlkit as hk
import page
import st1
import st2
import st3

OUT = os.path.join(page.DOC, 'diagrama-de-estados.html')


def R(*ids):
    return ' '.join(hk.rid(i) for i in ids)


s_como = """
      <section id="como-leer">
        <h2>Cómo leer estas máquinas de estados</h2>
        <p>Tres diagramas de estados con la misma notación. Los dos primeros son las máquinas del dominio: <code>Solicitud</code> y <code>Producto</code>, con los valores de sus enumeraciones <code>EstadoSolicitud</code> y <code>EstadoProducto</code>. La tercera no está en el PDF: es la máquina del circuit breaker que exige <strong>PA-03</strong>.</p>
        <div class="grid-cards">
          <div class="mini"><h4>Diagrama 1</h4><span class="big">Solicitud</span><p>PENDIENTE, APROBADA y RECHAZADA: cómo nace, quién la cierra y por qué una cerrada no se reabre.</p></div>
          <div class="mini"><h4>Diagrama 2</h4><span class="big">Producto</span><p>ACTIVO e INACTIVO: desactivar no borra, reactivar devuelve a ACTIVO y RN-04 bloquea la edición.</p></div>
          <div class="mini"><h4>Diagrama 3</h4><span class="big">Circuito</span><p>CERRADO, ABIERTO y SEMI_ABIERTO: cuándo se deja de llamar al catálogo y cómo se vuelve a probar.</p></div>
        </div>
        <div class="lit">
          <ul>
            <li><strong>Círculo lleno:</strong> estado inicial. Hay uno por máquina y no tiene entradas.</li>
            <li><strong>Rombo:</strong> elección. La guarda de cada salida decide el estado; es el caso del alta de una solicitud y del registro de un producto.</li>
            <li><strong>Rectángulo redondeado:</strong> estado. El nombre en negrita es el valor del enum; la línea pequeña dice qué significa estar ahí.</li>
            <li><strong>Rectángulo con diana:</strong> estado final. <code>esFinal()</code> responde por él y no tiene salidas.</li>
            <li><strong>Flecha:</strong> transición, escrita como <code>disparador [guarda] / efecto</code>. El disparador es el método o el evento que la provoca; la guarda, la condición que debe cumplirse; el efecto, lo que queda escrito en el agregado.</li>
          </ul>
        </div>
        <div class="note"><strong>Los nombres son los del <a href="diagrama-de-clases.html">diagrama de clases</a>:</strong> <code>crear</code>, <code>aprobar</code>, <code>rechazar</code>, <code>registrar</code>, <code>actualizar</code>, <code>desactivar</code>, <code>reactivar</code>, <code>validarActualizable</code>, <code>esFinal</code>. Si una operación no está en el diagrama de clases, tampoco aparece aquí.</div>
      </section>
"""

s_solicitud = """
      <section id="solicitud">
        <h2>Diagrama 1 · La máquina de estados de <code>Solicitud</code></h2>
        <p>Una solicitud tiene tres estados y una regla que los ordena: nace PENDIENTE o RECHAZADA y solo desde PENDIENTE se puede aprobar o rechazar. APROBADA y RECHAZADA son finales; <code>EstadoSolicitud.esFinal()</code> lo responde y no existe ninguna transición que salga de ellas (SOL-02).</p>
        __FIG_ST1__
        <div class="lit">
          <ul>
            <li><strong>Alta (SOL-01).</strong> <code>Solicitud.crear(datos, producto)</code> guarda la instantánea <code>ProductoConsultado</code> y llama a <code>ValidadorSolicitud.validar</code>: con la validación vacía nace PENDIENTE; con un motivo nace RECHAZADA y el motivo queda en <code>motivoRechazo</code>. En los dos casos se guarda y se responde 201 (diagrama 2 de secuencia, rama B).</li>
            <li><strong>Aprobar (SOL-02).</strong> <code>aprobar(asesor)</code> empieza por <code>exigirEstadoPendiente()</code>, revalida el catálogo y, si la revalidación no devuelve motivo, deja la solicitud APROBADA y actualiza <code>actualizadoEn</code>.</li>
            <li><strong>Si al revalidar ya no cumple.</strong> La aprobación no se ejecuta: <code>rechazar(motivo)</code> la pasa a RECHAZADA con el motivo que dio el catálogo. Es la rama de error del diagrama 3 de secuencia, vista como transición.</li>
            <li><strong>El evento (COM-02).</strong> <code>rechazarPendientes(codigo)</code> toma las solicitudes del producto (<code>esDelProducto(codigo)</code>) que estén PENDIENTE y las cierra con <code>PRODUCTO_DESACTIVADO</code>. Una APROBADA o RECHAZADA no se toca: el evento no reabre ni reescribe nada.</li>
            <li><strong>Dos escrituras a la vez.</strong> Si el asesor aprueba mientras llega el evento, o dos asesores aprueban la misma solicitud, el bloqueo optimista (<code>version</code>) impide que la segunda transacción pise a la primera: la que llega tarde no cambia el estado y el handler la traduce a 409.</li>
          </ul>
        </div>
        __TBL_ST1__
      </section>
"""

s_producto = """
      <section id="producto">
        <h2>Diagrama 2 · La máquina de estados de <code>Producto</code></h2>
        <p>Un producto solo tiene dos estados y una regla que los une: mientras está INACTIVO no se puede actualizar hasta que se reactive (RN-04). No hay estado final: desactivar no borra la fila (PRD-05), así que el producto sigue en la tabla con su código y puede volver a ACTIVO.</p>
        __FIG_ST2__
        <div class="lit">
          <ul>
            <li><strong>Alta (PRD-01).</strong> <code>Producto.registrar(datos)</code> valida RN-01, RN-02 y RN-03 (código único, tasa entre 0 y 100, monto no negativo, USD solo en ahorros o CDT) y nace con el estado que trae el alta: ACTIVO o INACTIVO. Un código repetido responde 409 y no crea producto.</li>
            <li><strong>Actualizar (PRD-04).</strong> <code>actualizar(datos)</code> llama primero a <code>validarActualizable()</code>: en ACTIVO pasa y renueva <code>actualizadoEn</code>; en INACTIVO lanza y el handler responde 409 (RN-04). Por eso no hay flecha de actualización que salga de INACTIVO.</li>
            <li><strong>Desactivar (PRD-05).</strong> <code>desactivar()</code> pasa a INACTIVO sin borrar la fila, vacía la caché y publica <code>ProductoDesactivado</code> tras el commit. El producto deja de aparecer en la app de clientes, pero se sigue consultando por código y vuelve con estado INACTIVO: así la validación de la solicitud puede responder <code>PRODUCTO_INACTIVO</code>.</li>
            <li><strong>Reactivar (UC-06).</strong> <code>reactivar()</code> devuelve ACTIVO y con eso la edición. No publica evento: las solicitudes que ya se rechazaron no vuelven, y las que siguen PENDIENTE de un producto reactivado no se tocan. UC-06 no está en la lista numerada del PDF; se deduce de RN-04, que habla de reactivar.</li>
            <li><strong>Caché (PA-02).</strong> Las cuatro escrituras —registrar, actualizar, desactivar y reactivar— vacían la caché con <code>@CacheEvict(allEntries = true)</code>; la consulta por código y el listado leen de <code>@Cacheable("productos")</code> con TTL de 10 minutos.</li>
          </ul>
        </div>
        __TBL_ST2__
      </section>
"""

s_circuito = """
      <section id="circuito">
        <h2>Diagrama 3 · La máquina del circuit breaker (PA-03)</h2>
        <p>PA-03 pide tiempo máximo de espera, reintentos y circuit breaker en la llamada entre microservicios. El timeout y los reintentos están en el <a href="diagrama-de-secuencia.html#errores">diagrama 2 de secuencia</a> (2 s y dos reintentos); esta máquina es la tercera pieza: <code>ProductoClienteRest</code> envuelve la llamada con un <code>CircuitBreaker</code> que crea <code>ResilienciaConfig</code>, y cuando el catálogo falla de forma sostenida deja de intentarlo y va directo al <code>fallback</code>, que responde 503 (COM-03).</p>
        __FIG_ST3__
        <div class="lit">
          <ul>
            <li><strong>CERRADO.</strong> Estado normal: la llamada sale hacia MS Productos y cada resultado suma en una ventana deslizante. Si el catálogo contesta 404, el circuito lo cuenta como éxito: hubo respuesta y no hay nada roto.</li>
            <li><strong>ABIERTO.</strong> Se alcanzó el umbral de fallos. Ninguna llamada sale: el <code>fallback</code> responde 503 al instante con mensaje claro y el id de correlación, sin gastar el timeout. La solicitud no se guarda ni se aprueba (COM-03).</li>
            <li><strong>SEMI_ABIERTO.</strong> Pasada la espera, el circuito deja pasar unas llamadas de prueba. Si responden, vuelve a CERRADO; si una falla, vuelve a ABIERTO y espera otra vez. Las llamadas que no son de prueba van al fallback.</li>
            <li><strong>Qué es un fallo.</strong> Timeout agotado (2 s por intento, tres intentos con sus esperas), error de conexión o 5xx del catálogo. Un 4xx no abre el circuito: es una respuesta del catálogo, no una caída.</li>
            <li><strong>Dónde se ve en la secuencia.</strong> Es la rama C del <a href="diagrama-de-secuencia.html#errores">diagrama 2 de secuencia</a> y la rama E del <a href="diagrama-de-secuencia.html#aprobacion">diagrama 3</a>: el mismo circuito protege la creación y la aprobación porque las dos llaman a <code>obtenerProducto(codigo)</code>.</li>
          </ul>
        </div>
        __TBL_ST3__
      </section>
"""

s_traz = """
      <section id="trazabilidad">
        <h2>Trazabilidad: de requisito a máquina de estados</h2>
        <p>Qué requisito del documento original queda demostrado en cada figura. Los códigos PRD, SOL, COM, RN y PA son los del PDF; los nombres de estados y métodos son los del diagrama de clases y de sus enumeraciones.</p>
        __TBL_TRAZ__
      </section>
"""

s_estados = """
      <section id="estados">
        <h2>Estados, dónde viven y quién los asigna</h2>
        <p>Los estados de <code>Solicitud</code> y <code>Producto</code> son valores de enumeraciones del dominio y se guardan en la columna <code>estado</code> de su tabla. Los del circuito son otra cosa: viven en memoria dentro de Resilience4j y no se guardan en ninguna base.</p>
        __TBL_EST__
        <div class="note"><strong>Los nombres del circuito son los de Resilience4j traducidos:</strong> <em>closed</em>, <em>open</em> y <em>half-open</em>. Al reiniciar el servicio la máquina arranca otra vez en CERRADO; no hay estado compartido entre instancias porque cada instancia abre su propio circuito.</div>
      </section>
"""

s_decisiones = """
      <section id="decisiones">
        <h2>Decisiones y límites de estas máquinas</h2>
        <p>Lo que hay detrás de cada dibujo, en el orden en que lo explicaría en la entrevista, y lo que dejé fuera a propósito.</p>
        <div class="steps-n">
          <div class="step-n"><span class="n">1</span><p><strong>La máquina vive en el agregado, no en el servicio.</strong> <code>crear</code>, <code>aprobar</code>, <code>rechazar</code>, <code>desactivar</code> y <code>reactivar</code> cambian el estado dentro de <code>Solicitud</code> y <code>Producto</code>; el servicio solo ordena y guarda. Por eso no hay un <code>if (estado == PENDIENTE)</code> suelto en el controlador.</p></div>
          <div class="step-n"><span class="n">2</span><p><strong>La guarda se escribe una vez.</strong> <code>exigirEstadoPendiente()</code> y <code>validarActualizable()</code> lanzan; el handler traduce a 409 y el controlador no repite la condición. La flecha de 409 no es una transición: es un intento rechazado que deja el estado igual.</p></div>
          <div class="step-n"><span class="n">3</span><p><strong>RECHAZADA no es un error, es un estado con motivo.</strong> <code>MotivoRechazo</code> es un enum de cinco valores y la solicitud rechazada se guarda y se puede consultar. Un rechazo sin motivo no existe en el modelo (SOL-01).</p></div>
          <div class="step-n"><span class="n">4</span><p><strong>Estados finales sin salidas.</strong> APROBADA y RECHAZADA son finales (<code>esFinal()</code>). Reabrir una cerrada exigiría una regla nueva y el PDF no la pide; si el negocio la pidiera, sería una transición nueva, no un cambio de estado por SQL.</p></div>
          <div class="step-n"><span class="n">5</span><p><strong>El alta puede nacer en dos estados.</strong> <code>crear</code> puede terminar en PENDIENTE o en RECHAZADA (SOL-01) y <code>registrar</code> acepta el estado que trae el alta (PRD-01). Por eso las dos máquinas empiezan con un rombo de elección y no con una flecha fija.</p></div>
          <div class="step-n"><span class="n">6</span><p><strong>El evento entra por la misma puerta que el asesor.</strong> <code>rechazarPendientes(codigo)</code> no es un atajo por SQL: cada solicitud se cierra con <code>rechazar(motivo)</code>, así que la regla «solo lo PENDIENTE se rechaza» se cumple también en el camino asíncrono. En la base, el <code>UPDATE</code> filtra por <code>estado = PENDIENTE</code>.</p></div>
          <div class="step-n"><span class="n">7</span><p><strong>La máquina del circuito es configuración, no un requisito cerrado.</strong> PA-03 pide timeout, reintentos y circuit breaker; cuántas llamadas forman la ventana, qué umbral abre y cuánto se espera son parámetros de <code>ResilienciaConfig</code>: propuse 10 llamadas, 50 %, 30 s y 3 sondas. Lo que sí es del requisito es que el circuito abierto convierta la caída en un 503 claro (COM-03).</p></div>
          <div class="step-n"><span class="n">8</span><p><strong>Límites que dejo dichos.</strong> La reactivación de UC-06 existe en el dominio y en el caso de uso (<code>reactivar()</code>), pero el <code>ProductoController</code> del diagrama de clases publica cinco operaciones (POST, GET por código, GET con filtros, PUT y DELETE): la ruta HTTP de reactivación es la deuda que declararía antes de la entrevista. Tampoco dibujo estados que el PDF no pide —BLOQUEADA, EN_REVISION, CADUCADA— ni los modos de mantenimiento del circuito (<em>disabled</em>, <em>forced open</em>), que no son parte del flujo.</p></div>
        </div>
        <div class="note"><strong>Si tuviera que defender una sola máquina:</strong> la de <code>Solicitud</code>. En tres estados y cinco transiciones están SOL-01, SOL-02, COM-02 y la razón por la que la aprobación revalida el catálogo.</div>
      </section>
"""

TBL_ST1 = [
    ('inicio → PENDIENTE', '<code>crear(datos, producto)</code>', '<code>validar()</code> vacío · guarda la solicitud con la instantánea del producto', R('SOL-01')),
    ('inicio → RECHAZADA', '<code>crear(datos, producto)</code>', '<code>validar()</code> devuelve motivo · <code>motivoRechazo</code> = ese motivo; también 201', R('SOL-01', 'COM-01')),
    ('PENDIENTE → APROBADA', '<code>aprobar(asesor)</code>', '<code>exigirEstadoPendiente()</code> y revalidación sin motivo · estado APROBADA, <code>actualizadoEn</code>', R('SOL-02', 'COM-01')),
    ('PENDIENTE → RECHAZADA', '<code>aprobar(asesor)</code>', 'la revalidación devuelve motivo · <code>rechazar(motivo)</code>', R('SOL-02', 'COM-01')),
    ('PENDIENTE → RECHAZADA', 'evento <code>ProductoDesactivado</code><br><code>rechazarPendientes(codigo)</code>', '<code>esDelProducto(codigo)</code> y estado PENDIENTE · motivo <code>PRODUCTO_DESACTIVADO</code>', R('COM-02', 'SOL-02')),
    ('APROBADA o RECHAZADA', '<code>aprobar</code> o <code>rechazar</code>', '<code>exigirEstadoPendiente()</code> lanza · 409 sin cambiar el estado', R('SOL-02')),
]

TBL_ST2 = [
    ('inicio → ACTIVO', '<code>registrar(datos)</code>', 'el alta trae estado ACTIVO · <code>@CacheEvict</code>', R('PRD-01', 'PA-02')),
    ('inicio → INACTIVO', '<code>registrar(datos)</code>', 'el alta trae estado INACTIVO · nace sin poder actualizarse', R('PRD-01', 'RN-04')),
    ('ACTIVO → ACTIVO', '<code>actualizar(datos)</code>', '<code>validarActualizable()</code> pasa · actualiza datos y <code>actualizadoEn</code>', R('PRD-04', 'RN-04')),
    ('ACTIVO → INACTIVO', '<code>desactivar()</code>', 'no borra la fila · publica <code>ProductoDesactivado</code> tras el commit', R('PRD-05', 'COM-02')),
    ('INACTIVO → ACTIVO', '<code>reactivar()</code>', 'vuelve a admitir <code>actualizar()</code> · <code>@CacheEvict</code>', R('RN-04')),
    ('INACTIVO (bloqueado)', '<code>actualizar(datos)</code>', '<code>validarActualizable()</code> lanza · 409 sin cambiar el estado', R('RN-04')),
]

TBL_ST3 = [
    ('inicio → CERRADO', 'arranque del servicio', 'sin llamadas todavía · ventana vacía', R('PA-03')),
    ('CERRADO → CERRADO', 'llamada terminada', 'se registra éxito o fallo · si el umbral no se cruza, sigue CERRADO', R('PA-03')),
    ('CERRADO → ABIERTO', 'fallo registrado', 'tasa de fallos ≥ 50 % en la ventana de 10 · deja de llamar', R('PA-03')),
    ('ABIERTO → ABIERTO', 'llamada recibida', 'no se intenta · el <code>fallback</code> responde 503', R('PA-03', 'COM-03')),
    ('ABIERTO → SEMI_ABIERTO', '<code>after(30 s)</code>', 'la espera termina · deja pasar llamadas de prueba', R('PA-03')),
    ('SEMI_ABIERTO → CERRADO', '3 sondas OK', 'vuelve el tráfico normal: las sondas confirman que el catálogo responde', R('PA-03')),
    ('SEMI_ABIERTO → ABIERTO', '1 sonda falla', 'reabre · nueva espera de 30 s', R('PA-03')),
]

TRAZ = [
    ('SOL-01', 'Crear: pendiente o rechazada con motivo', 'Alta con elección: PENDIENTE si <code>validar()</code> está vacío, RECHAZADA con <code>motivoRechazo</code> si no', '1'),
    ('SOL-02', 'Aprobar una solicitud pendiente', '<code>exigirEstadoPendiente</code>, <code>aprobar</code> y 409 sobre los estados finales', '1'),
    ('SOL-03', 'Consultar por id y listar por cliente', 'No cambia estado: los <code>GET</code> están en el <a href="diagrama-de-clases.html#hexagonal-solicitudes">diagrama 4 de clases</a>', '—'),
    ('PRD-01', 'Registrar producto con su estado', 'Alta con elección: ACTIVO o INACTIVO según los datos', '2'),
    ('PRD-04', 'Actualizar un producto', 'Autotransición <code>actualizar(datos)</code> con <code>validarActualizable()</code>', '2'),
    ('PRD-05', 'Desactivar sin borrar', 'ACTIVO → INACTIVO; la máquina no tiene estado final', '2'),
    ('RN-04', 'Inactivo no se actualiza hasta reactivarse', 'INACTIVO → ACTIVO con <code>reactivar()</code>; <code>actualizar</code> desde INACTIVO da 409', '2'),
    ('RN-05', 'Un cliente, una pendiente por producto', 'La solicitud RECHAZADA no ocupa el cupo: el índice único parcial filtra <code>WHERE estado = PENDIENTE</code>', '1'),
    ('COM-02', 'Evento al desactivar', '<code>desactivar()</code> publica <code>ProductoDesactivado</code>; <code>rechazarPendientes</code> lo consume y cierra las PENDIENTE', '1 y 2'),
    ('COM-03', 'Si el catálogo no responde, respuesta clara', 'ABIERTO y SEMI_ABIERTO terminan en el <code>fallback</code> 503, sin escribir', '3'),
    ('PA-02', 'Caché que se actualiza al cambiar el producto', 'Las cuatro escrituras —registrar, actualizar, desactivar y reactivar— pasan por <code>@CacheEvict</code>', '2'),
    ('PA-03', 'Timeout, reintentos y circuit breaker', 'CERRADO, ABIERTO y SEMI_ABIERTO: umbral, espera y sondas', '3'),
    ('PA-04', 'Consumidor idempotente', 'El reenvío no produce transición: <code>evento_procesado</code> lo corta y, si no, no quedan PENDIENTE que cerrar', '1'),
]

EST = [
    ('PENDIENTE', '<code>EstadoSolicitud</code> · <a href="diagrama-de-clases.html#dominio-solicitudes">diagrama 2 de clases</a>', 'No', '<code>crear(datos, producto)</code> con <code>validar()</code> vacío', R('SOL-01')),
    ('APROBADA', 'EstadoSolicitud', 'Sí · <code>esFinal()</code>', '<code>aprobar(asesor)</code> tras revalidar el catálogo', R('SOL-02')),
    ('RECHAZADA', 'EstadoSolicitud', 'Sí · <code>esFinal()</code>', '<code>crear</code> con motivo, <code>rechazar(motivo)</code> o <code>rechazarPendientes(codigo)</code>', R('SOL-01', 'SOL-02')),
    ('ACTIVO', '<code>EstadoProducto</code> · <a href="diagrama-de-clases.html#dominio-productos">diagrama 1 de clases</a>', 'No', '<code>registrar(datos)</code> o <code>reactivar()</code>', R('PRD-01', 'RN-04')),
    ('INACTIVO', 'EstadoProducto', 'No', '<code>registrar(datos)</code> con estado INACTIVO o <code>desactivar()</code>', R('PRD-01', 'PRD-05')),
    ('CERRADO', 'circuit breaker · <code>ResilienciaConfig</code>', 'No', 'arranque del servicio o 3 sondas OK en SEMI_ABIERTO', R('PA-03')),
    ('ABIERTO', 'circuit breaker · <code>ResilienciaConfig</code>', 'No', 'umbral de fallos superado o una sonda fallida', R('PA-03')),
    ('SEMI_ABIERTO', 'circuit breaker · <code>ResilienciaConfig</code>', 'No', '<code>after(30 s)</code> con una llamada esperando', R('PA-03')),
]

sections = [
    s_como,
    s_solicitud.replace('__FIG_ST1__', hk.uml(st1.build(), '<b>Diagrama 1.</b> Estados de <code>Solicitud</code>: el alta elige entre PENDIENTE y RECHAZADA; desde PENDIENTE se aprueba, se rechaza al revalidar o se cierra por el evento de desactivación. APROBADA y RECHAZADA son finales.', 'SOL-01 · SOL-02 · COM-02')).replace('__TBL_ST1__', hk.table(['Desde → hasta', 'Disparador', 'Guarda y efecto', 'Requisito'], TBL_ST1, 'compact')),
    s_producto.replace('__FIG_ST2__', hk.uml(st2.build(), '<b>Diagrama 2.</b> Estados de <code>Producto</code>: el alta elige ACTIVO o INACTIVO; <code>desactivar()</code> baja a INACTIVO sin borrar, <code>reactivar()</code> devuelve a ACTIVO y <code>actualizar()</code> solo pasa en ACTIVO (RN-04).', 'PRD-01 · PRD-04 · PRD-05 · RN-04')).replace('__TBL_ST2__', hk.table(['Desde → hasta', 'Disparador', 'Guarda y efecto', 'Requisito'], TBL_ST2, 'compact')),
    s_circuito.replace('__FIG_ST3__', hk.uml(st3.build(), '<b>Diagrama 3.</b> Circuit breaker de <code>ProductoClienteRest</code>: CERRADO cuenta resultados, al superar el umbral pasa a ABIERTO (fallback 503 directo), tras 30 s prueba en SEMI_ABIERTO y vuelve a CERRADO o a ABIERTO según las sondas.', 'PA-03 · COM-03')).replace('__TBL_ST3__', hk.table(['Desde → hasta', 'Disparador', 'Guarda y efecto', 'Requisito'], TBL_ST3, 'compact')),
    s_traz.replace('__TBL_TRAZ__', hk.table(['Requisito', 'Qué exige', 'Dónde se ve en estas máquinas', 'Diagrama'], [[f'<strong>{a}</strong>', b, c, d] for a, b, c, d in TRAZ], 'compact')),
    s_estados.replace('__TBL_EST__', hk.table(['Estado', 'Dónde vive', '¿Es final?', 'Quién lo asigna', 'Requisito'], EST, 'compact')),
    s_decisiones,
]

rail = [
    ('Empezar', [('#como-leer', 'Cómo leer las máquinas')]),
    ('Máquinas', [('#solicitud', '1 · Solicitud'), ('#producto', '2 · Producto'), ('#circuito', '3 · Circuito (PA-03)')]),
    ('Referencia', [('#trazabilidad', 'Trazabilidad'), ('#estados', 'Estados y enumeraciones'), ('#decisiones', 'Decisiones y límites')]),
]

html = page.page(
    slug='diagrama-de-estados',
    title='Diagrama de estados · Prueba técnica Líder Técnico Java',
    eyebrow='Análisis y diseño · UML · Diagrama de estados',
    h1='Diagrama de estados: la vida de una solicitud y un producto',
    lead='Tres máquinas de estados: la de <code>Solicitud</code> (PENDIENTE, APROBADA y RECHAZADA), la de <code>Producto</code> (ACTIVO e INACTIVO) y la del circuit breaker que protege la llamada al catálogo (PA-03). Cada flecha dice qué método o evento la dispara, con qué guarda y qué deja escrito.',
    notices=['<strong>Del PDF al diagrama:</strong> las máquinas de Solicitud y Producto salen de SOL-01, SOL-02, PRD-05, RN-04 y COM-02. La del circuito no está en el PDF: es la forma de cumplir PA-03 con Resilience4j.',
             'Los diagramas están en SVG dentro de la página: se pueden ampliar y exportar sin perder calidad.'],
    badges=['3 máquinas de estados', 'SOL-01 · SOL-02', 'PRD-05 · RN-04', 'PA-03'],
    rail=rail,
    sections=sections,
    foot='Diagrama de estados · Prueba técnica Líder Técnico Java · Dec 16, 2026. <a href="index.html">Volver al índice</a> · <a href="casos-de-uso.html">Casos de uso</a> · <a href="diagrama-de-clases.html">Diagrama de clases</a> · <a href="diagrama-de-secuencia.html">Diagrama de secuencia</a> · <a href="modelo-de-datos.html">Modelo de datos</a> · <a href="arquitectura.html">Arquitectura</a> · <a href="despliegue.html">Despliegue</a> · <a href="especificacion-implementacion.md">Especificación (.md)</a> · <a href="plan-implementacion.html">Plan de implementación</a>.',
    rail_foot='Análisis y diseño · UML<br>3 máquinas de estados en SVG<br>SOL-01 · RN-04 · PA-03',
    extra_links='<a class="back" href="diagrama-de-secuencia.html">← Diagrama de secuencia</a> <a class="back" href="modelo-de-datos.html">Modelo de datos →</a>',
)

io.open(OUT, 'w', encoding='utf-8').write(html)
print('written', OUT, len(html), 'chars')
