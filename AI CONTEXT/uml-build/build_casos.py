# -*- coding: utf-8 -*-
"""Construye doc/casos-de-uso.html"""
import io
import os

import htmlkit as hk
import page
import uc_d1
import uc_d2
import uc_d3a
import uc_d3b
import uc_d4

OUT = os.path.join(page.DOC, 'casos-de-uso.html')


def R(*ids):
    return ' '.join(hk.rid(i) for i in ids)


# --------------------------------------------------------------------- secciones
s_como = """
      <section id="como-leer">
        <h2>Cómo leer estos diagramas</h2>
        <p>El enunciado describe el negocio en prosa; aquí se traduce a 27 casos de uso con código propio. Los once primeros son los del negocio, tal como aparecen en <strong>PRD</strong> y <strong>SOL</strong>. El resto es el detalle que exigen <strong>COM</strong>, <strong>RN</strong> y <strong>PA</strong>: validaciones que se incluyen, flujos de error que extienden al caso base y servicios transversales que acompañan a cualquier petición.</p>
        <div class="grid-cards">
          <div class="mini"><h4>Negocio</h4><span class="big">UC-01 … UC-11</span><p>Catálogo y solicitudes. Cada uno nace de un requisito PRD o SOL.</p></div>
          <div class="mini"><h4>Transversales</h4><span class="big">UC-12 … UC-17</span><p>JWT, roles, correlación, gateway, OpenAPI y frontend: PA-05 a PA-08 y PA-11.</p></div>
          <div class="mini"><h4>Detalle del catálogo</h4><span class="big">UC-18 … UC-21</span><p>Reglas RN-01 a RN-04, invalidación de caché y publicación del evento.</p></div>
          <div class="mini"><h4>Detalle de solicitudes</h4><span class="big">UC-22 … UC-27</span><p>Llamada REST, rechazo con motivo, duplicados, resiliencia e idempotencia.</p></div>
        </div>
        <div class="lit">
          <ul>
            <li><strong>Actor primario:</strong> el rol que inicia el caso de uso. Son tres: Administrador comercial, Cliente y Asesor comercial.</li>
            <li><strong>Actor secundario:</strong> sistema que el caso necesita o que lo dispara. Aparece con la etiqueta del mecanismo (Kafka, REST, caché, tabla) y no es un rol humano.</li>
            <li><strong>«include»:</strong> el caso incluido se ejecuta <em>siempre</em>, dentro del flujo del caso base. La flecha discontinua apunta al caso incluido.</li>
            <li><strong>«extend»:</strong> el caso de extensión se ejecuta <em>solo si</em> se cumple una condición (un motivo de rechazo, un producto inactivo, una caída del otro servicio). La flecha apunta al caso base, como manda UML.</li>
            <li><strong>Códigos:</strong> UC-nn es propio de este análisis. RN, PRD, SOL, COM, RT, PA, VER y DIA son los del documento original y se citan en cada tabla para que puedas ir de un caso de uso al requisito que lo exige.</li>
          </ul>
        </div>
        <div class="note">Los diagramas 2 y 3 abren los dos módulos con sus «include» y «extend». El diagrama 4 agrupa los casos transversales. La vista general queda en el diagrama 1 y la trazabilidad completa, al final de la página.</div>
      </section>
"""

s_general = """
      <section id="general">
        <h2>Diagrama 1 · Vista general</h2>
        <p>Los once casos de uso del negocio, agrupados en los dos módulos del sistema. El límite discontinuo separa lo que construyes (los dos microservicios) de los actores que quedan fuera.</p>
        __FIG_D1__
        <div class="lit">
          <ul>
            <li><strong>Módulo 1 — catálogo (MS Productos).</strong> El administrador registra, consulta, lista, actualiza, desactiva y reactiva productos. Desactivar no borra: cambia el estado y publica un evento.</li>
            <li><strong>Módulo 2 — solicitudes (MS Solicitudes).</strong> El cliente crea la solicitud, el asesor aprueba y ambos consultan. El broker dispara el rechazo masivo cuando un producto se desactiva.</li>
            <li><strong>UC-06 Reactivar producto</strong> no está en la lista numerada del PDF, pero se deduce de RN-04: si un producto inactivo no se puede actualizar «hasta que se reactive», tiene que existir la operación que lo reactiva.</li>
            <li><strong>El broker</strong> es actor secundario en UC-05 (recibe el evento) y actor que dispara UC-11 (lo entrega). Es el mismo evento visto desde los dos lados.</li>
          </ul>
        </div>
        <div class="note">Para no cruzar el diagrama, el Cliente solo se asocia a UC-03 y UC-07, y el Administrador no se asocia a UC-02 y UC-03. En la práctica el Cliente consulta UC-02, UC-09 y UC-10 sobre sus propios datos, y el Administrador también consulta el catálogo; la tabla de actores y el catálogo lo detallan.</div>
      </section>
"""

s_actores = """
      <section id="actores">
        <h2>Actores y qué puede hacer cada uno</h2>
        <p>Los tres roles humanos coinciden con las credenciales que pide PA-06. Los sistemas actúan como secundarios: no deciden, pero sin ellos el caso no se completa.</p>
        __TBL_ACTORES__
        <div class="note">La autorización se aplica en dos capas: el gateway valida el token y el microservicio comprueba el rol del endpoint (<code>@PreAuthorize("hasRole('ADMINISTRADOR')")</code> en productos, <code>ASESOR</code> en la aprobación). Un cliente autenticado que llame a <code>POST /api/productos</code> recibe 403, no 401.</div>
      </section>
"""

s_productos = """
      <section id="productos">
        <h2>Diagrama 2 · MS Productos en detalle</h2>
        <p>El caso base más sus reglas. Registrar y actualizar comparten la validación de las tres primeras reglas de negocio; actualizar además se rompe cuando el producto está inactivo.</p>
        __FIG_D2__
        <div class="lit">
          <ul>
            <li><strong>UC-18 Validar reglas (RN-01, RN-02, RN-03)</strong> es un «include» de UC-01 y UC-04: no existe alta ni cambio sin pasar por la validación. El detalle de qué se valida y en qué orden está en el diagrama de clases, en los objetos de valor <code>CodigoProducto</code>, <code>TasaInteres</code> y <code>Monto</code>.</li>
            <li><strong>UC-21 Rechaza la actualización de un producto inactivo (RN-04)</strong> es un «extend» de UC-04: solo ocurre cuando el estado es INACTIVO, y responde 409 con el mensaje que invita a reactivar primero.</li>
            <li><strong>UC-19 Invalidar caché (PA-02)</strong> es un «include» de las cuatro escrituras. Da igual qué cambie: si se escribe, la caché del catálogo se vacía para que UC-02 y UC-03 no sirvan datos viejos.</li>
            <li><strong>UC-20 Publicar evento (COM-02)</strong> es un «include» de UC-05. El evento sale después del commit, con id, código del producto, marca de tiempo y el id de correlación.</li>
            <li><strong>UC-02 y UC-03</strong> son las únicas lecturas y las únicas que se cachean, porque RN-06 pide que la consulta por código sea rápida.</li>
          </ul>
        </div>
      </section>
"""

s_solicitudes = """
      <section id="solicitudes">
        <h2>Diagramas 3 y 4 · MS Solicitudes en detalle</h2>
        <p>Crear una solicitud es el caso con más aristas: valida contra el catálogo por REST, puede terminar rechazada y puede encontrarse con que el otro servicio no responde. Aprobar y consumir el evento comparten la validación de estado.</p>
        __FIG_D3A__
        <div class="lit">
          <ul>
            <li><strong>UC-22 Validar producto vía REST (COM-01)</strong> es el «include» central: comprueba que el producto exista, esté activo, que la moneda coincida y que el monto inicial cubra el mínimo. Cada comprobación fallida es un motivo distinto.</li>
            <li><strong>UC-23 Registrar el rechazo con su motivo (SOL-01)</strong> extiende a UC-07: si alguna validación falla la solicitud no se descarta, se guarda en estado RECHAZADA con el motivo, porque el requisito pide respuesta y trazabilidad.</li>
            <li><strong>UC-24 Verificar duplicidad (RN-05)</strong> extiende el camino feliz hacia un 409: un cliente no puede acumular dos pendientes del mismo producto. Se comprueba antes de gastar una llamada al catálogo.</li>
            <li><strong>UC-25 Responder para reintentar (COM-03, PA-03)</strong> extiende a UC-22: si el catálogo no contesta a tiempo o el circuito está abierto, la solicitud no se guarda ni se aprueba, y el cliente recibe un 503 con el id de correlación.</li>
          </ul>
        </div>
        __FIG_D3B__
        <div class="lit">
          <ul>
            <li><strong>UC-27 Validar estado pendiente (SOL-02)</strong> lo comparten UC-08 y UC-11: solo se aprueba o se rechaza lo que está PENDIENTE. Si ya está APROBADA o RECHAZADA, la operación responde 409 sin tocar nada.</li>
            <li><strong>UC-26 Verificar idempotencia (PA-04)</strong> es un «include» de UC-11: el <code>eventoId</code> se registra en la misma transacción que el rechazo, así que un reenvío del broker no cambia el resultado.</li>
            <li><strong>La aprobación revalida el catálogo.</strong> UC-08 vuelve a ejecutar UC-22 antes de aprobar: si el producto se desactivó y el evento llegó tarde, la aprobación no puede pasar. Ese camino no se dibuja otra vez en el diagrama 4 para no repetir aristas; en el diagrama 3 está el flujo completo.</li>
            <li><strong>El paso a paso.</strong> La secuencia de estos casos, con sus tiempos y respuestas HTTP, está en el <a href="diagrama-de-secuencia.html">diagrama de secuencia</a>.</li>
            <li><strong>Los estados por los que pasa cada caso.</strong> El diagrama de estados reúne en tres máquinas lo que estos casos cambian: <code>Solicitud</code> (PENDIENTE, APROBADA, RECHAZADA), <code>Producto</code> (ACTIVO, INACTIVO) y el circuito de PA-03. Está en el <a href="diagrama-de-estados.html">diagrama de estados</a>.</li>
          </ul>
        </div>
      </section>
"""

s_transv = """
      <section id="transversales">
        <h2>Diagrama 5 · Casos transversales</h2>
        <p>Ninguno de estos casos nace del PDF: nacen de los puntos adicionales y de la decisión de tener una sola entrada al sistema. Los puse aparte porque no son funcionalidades de negocio, son condiciones que acompañan a todas.</p>
        __FIG_D4__
        <div class="lit">
          <ul>
            <li><strong>UC-15 Enrutar en el API Gateway (PA-05).</strong> El frontend llama a un solo host; el gateway enruta por prefijo hacia productos o solicitudes y no expone los puertos internos.</li>
            <li><strong>UC-12 y UC-13 Autenticar y autorizar (PA-06).</strong> El filtro valida firma, expiración y emisor; el rol sale de una claim y se convierte en autoridad de Spring Security. La autenticación falla con 401 y la autorización con 403.</li>
            <li><strong>UC-14 Propagar el id de correlación (PA-07).</strong> Se genera si no viene, se guarda en el MDC para los logs y se añade a toda llamada saliente. El id viaja también como propiedad del evento de Kafka, de modo que un incidente se sigue de punta a punta.</li>
            <li><strong>UC-16 OpenAPI (PA-08).</strong> Cada servicio publica su especificación y el gateway las agrupa; el desarrollador no necesita el código para probar la API.</li>
            <li><strong>UC-17 Angular (PA-11).</strong> Catálogo con filtros y formulario de solicitud, ambos contra el gateway y con el interceptor que añade el token.</li>
          </ul>
        </div>
      </section>
"""

UC_ROWS = [
    ('UC-01', 'Registrar producto', 'Administrador', 'Alta con código único, nombre, tipo, descripción, tasa, monto mínimo, moneda y estado. Responde 201 con la ficha creada; 409 si el código ya existe.', ('PRD-01', 'RN-01', 'RN-02', 'RN-03')),
    ('UC-02', 'Consultar producto por código', 'Administrador, Cliente, MS Solicitudes', 'Ficha del producto; 404 si no existe. Es la consulta caliente de RN-06 y la que usa UC-22 por REST.', ('PRD-02', 'RN-06', 'PA-02')),
    ('UC-03', 'Listar productos con filtros', 'Administrador, Cliente', 'Página de productos por tipo, estado y rango de tasa. La app de clientes solo ve los activos (PRD-05).', ('PRD-03', 'PRD-05')),
    ('UC-04', 'Actualizar producto', 'Administrador', 'Cambia nombre, descripción, tasa, monto y moneda. El código no se toca. 409 si el producto está inactivo.', ('PRD-04', 'RN-01', 'RN-04')),
    ('UC-05', 'Desactivar producto', 'Administrador', 'Pasa a INACTIVO sin borrar la fila; deja de aparecer en la app y publica el evento de COM-02.', ('PRD-05', 'COM-02')),
    ('UC-06', 'Reactivar producto', 'Administrador', 'Vuelve a ACTIVO y habilita otra vez la edición. Derivado de RN-04.', ('RN-04',)),
    ('UC-07', 'Crear solicitud de apertura', 'Cliente', 'Valida el producto, el monto y la moneda; guarda PENDIENTE o RECHAZADA con motivo. 201 en ambos casos.', ('SOL-01', 'COM-01', 'RN-05')),
    ('UC-08', 'Aprobar solicitud pendiente', 'Asesor', 'Revalida el catálogo y pasa a APROBADA. 409 si no está PENDIENTE; 503 si el catálogo no responde.', ('SOL-02', 'COM-03')),
    ('UC-09', 'Consultar solicitud por identificador', 'Asesor, Cliente', 'Estado, motivo, monto y producto consultado; 404 si el id no existe.', ('SOL-03',)),
    ('UC-10', 'Listar solicitudes de un cliente', 'Asesor, Cliente', 'Página filtrada por documento. Un cliente solo ve las suyas.', ('SOL-03',)),
    ('UC-11', 'Rechazar solicitudes pendientes', 'Broker de eventos', 'Toda solicitud PENDIENTE del producto desactivado pasa a RECHAZADA con motivo PRODUCTO_DESACTIVADO.', ('COM-02', 'PA-04')),
    ('UC-12', 'Autenticar la petición con JWT', 'Servicio de identidad', 'Valida firma, vigencia y emisor; 401 si el token falta o no sirve.', ('PA-06',)),
    ('UC-13', 'Autorizar según el rol', 'Autenticación previa', 'ADMINISTRADOR gestiona productos, ASESOR aprueba, CLIENTE crea y consulta lo suyo; 403 en cualquier otro caso.', ('PA-06',)),
    ('UC-14', 'Propagar el id de correlación', 'Gateway, filtros', 'Se genera si no viene, se escribe en el MDC y se reenvía en REST y en el evento.', ('PA-07',)),
    ('UC-15', 'Enrutar en el API Gateway', 'Cliente', 'Entrada única: <code>/api/productos/**</code> y <code>/api/solicitudes/**</code> a cada servicio.', ('PA-05',)),
    ('UC-16', 'Consultar la documentación OpenAPI', 'Desarrollador / QA', 'Swagger UI por servicio y especificación agregada en el gateway.', ('PA-08',)),
    ('UC-17', 'Mostrar catálogo y formulario', 'Cliente', 'SPA Angular: catálogo con filtros, detalle y formulario de solicitud.', ('PA-11',)),
    ('UC-18', 'Validar reglas del producto', 'Incluido', 'Código inmutable, tasa entre 0 y 100, monto no negativo, USD solo en ahorros o CDT. 400 con el detalle.', ('RN-01', 'RN-02', 'RN-03')),
    ('UC-19', 'Invalidar la caché del catálogo', 'Incluido', 'Vacía la caché de productos después de cada escritura.', ('PA-02',)),
    ('UC-20', 'Publicar ProductoDesactivado', 'Broker', 'Evento con id, código, ocurridoEn y correlationId, tras el commit.', ('COM-02',)),
    ('UC-21', 'Rechazar actualización de inactivo', 'Extensión de UC-04', '409 con el mensaje que pide reactivar antes de editar.', ('RN-04',)),
    ('UC-22', 'Validar producto vía REST', 'MS Productos', 'GET por código: existe, activo, moneda y monto. Un fallo se traduce en un motivo.', ('COM-01',)),
    ('UC-23', 'Registrar el rechazo con motivo', 'Extensión de UC-07', 'Persiste RECHAZADA con el motivo y lo devuelve en la respuesta.', ('SOL-01',)),
    ('UC-24', 'Verificar duplicidad pendiente', 'Incluido', '409 si el documento ya tiene una PENDIENTE del mismo producto.', ('RN-05',)),
    ('UC-25', 'Responder para reintentar', 'Extensión de UC-22', '503 con mensaje claro y el id de correlación; no se guarda ni se aprueba nada.', ('COM-03', 'PA-03')),
    ('UC-26', 'Verificar idempotencia del evento', 'BD de solicitudes', 'Si el eventoId ya está registrado, el consumo termina sin efectos.', ('PA-04',)),
    ('UC-27', 'Validar estado pendiente', 'Incluido', 'Solo se aprueba o rechaza una solicitud PENDIENTE; 409 si ya está cerrada.', ('SOL-02',)),
]

rows = [[f'<strong>{u}</strong>', n, a, d, R(*refs)] for u, n, a, d, refs in UC_ROWS]
s_catalogo = ("<section id=\"catalogo\">\n"
              "        <h2>Catálogo de los 27 casos de uso</h2>\n"
              "        <p>La misma información de los diagramas, en formato de tabla y con la columna de requisitos que cada caso satisface. Es la que usaría para escribir las pruebas: un caso, un resultado esperado, un código de respuesta.</p>\n"
              "        __TBL_UC__\n"
              "      </section>")

ACT_ROWS = [
    ('Administrador comercial', 'Primario · rol', 'JWT, rol <code>ADMINISTRADOR</code>', 'UC-01 … UC-06', R('PRD-01', 'RN-01', 'PA-06')),
    ('Cliente (app / portal)', 'Primario · rol', 'JWT, rol <code>CLIENTE</code>', 'UC-02, UC-03, UC-07, UC-09, UC-10', R('SOL-01', 'SOL-03', 'PA-11')),
    ('Asesor comercial', 'Primario · rol', 'JWT, rol <code>ASESOR</code>', 'UC-08, UC-09, UC-10', R('SOL-02', 'PA-06')),
    ('Broker de eventos', 'Secundario · sistema', 'Kafka o RabbitMQ', 'UC-05 (publica), UC-11 (dispara)', R('COM-02')),
    ('MS Productos', 'Secundario · sistema', 'REST <code>/api/productos</code>', 'UC-22', R('COM-01', 'PA-03')),
    ('Caché', 'Secundario · sistema', 'Caffeine o Redis', 'UC-19', R('PA-02', 'RN-06')),
    ('BD de solicitudes', 'Secundario · sistema', 'tabla <code>evento_procesado</code>', 'UC-26', R('PA-04')),
    ('Servicio de identidad', 'Secundario · sistema', 'emite y firma el JWT', 'UC-12, UC-13', R('PA-06')),
    ('API Gateway', 'Secundario · sistema', 'Spring Cloud Gateway', 'UC-15', R('PA-05')),
    ('Desarrollador / QA', 'Primario · rol técnico', 'acceso a Swagger UI', 'UC-16', R('PA-08')),
]

TRACE = [
    ('PRD-01', 'Registrar producto con todos sus datos', 'UC-01, UC-18', '1 y 2'),
    ('PRD-02', 'Consultar por código', 'UC-02', '1 y 2'),
    ('PRD-03', 'Listar con paginación y filtros', 'UC-03', '1 y 2'),
    ('PRD-04', 'Actualizar producto', 'UC-04, UC-21', '2'),
    ('PRD-05', 'Desactivar sin borrar y ocultar de la app', 'UC-05, UC-20', '1 y 2'),
    ('SOL-01', 'Crear solicitud: pendiente o rechazada con motivo', 'UC-07, UC-22, UC-23', '3'),
    ('SOL-02', 'Aprobar una solicitud pendiente', 'UC-08, UC-27', '4'),
    ('SOL-03', 'Consultar por id y listar por cliente', 'UC-09, UC-10', '1 y 4'),
    ('COM-01', 'Validación REST al crear la solicitud', 'UC-22 (incluido en UC-07 y UC-08)', '3'),
    ('COM-02', 'Evento al desactivar y rechazo de pendientes', 'UC-20, UC-11', '1, 2 y 4'),
    ('COM-03', 'Caída del catálogo: respuesta clara, nada se pierde', 'UC-25', '3'),
    ('RN-01', 'Código único e inmutable', 'UC-18, UC-04', '2'),
    ('RN-02', 'Tasa entre 0 y 100; monto no negativo', 'UC-18', '2'),
    ('RN-03', 'USD solo en ahorros o CDT', 'UC-18', '2'),
    ('RN-04', 'Inactivo no se actualiza hasta reactivarse', 'UC-21, UC-06', '2'),
    ('RN-05', 'Un cliente, una sola pendiente por producto', 'UC-24', '3'),
    ('RN-06', 'Consulta por código rápida', 'UC-19, UC-02 (caché)', '2'),
    ('PA-01', 'Hexagonal y patrones', 'No es un caso de uso: se ve en el <a href="diagrama-de-clases.html#hexagonal-productos">diagrama de clases</a>', '—'),
    ('PA-02', 'Caché que se actualiza al cambiar el producto', 'UC-19, UC-02, UC-03', '2'),
    ('PA-03', 'Timeout, reintentos y circuit breaker', 'UC-25', '3'),
    ('PA-04', 'Consumidor idempotente', 'UC-26', '4'),
    ('PA-05', 'API Gateway como entrada única', 'UC-15', '5'),
    ('PA-06', 'JWT: administrador gestiona, asesor aprueba', 'UC-12, UC-13', '5'),
    ('PA-07', 'Id de correlación entre servicios y en los logs', 'UC-14', '5'),
    ('PA-08', 'OpenAPI / Swagger', 'UC-16', '5'),
    ('PA-09', 'Testcontainers y JaCoCo', 'No es un caso de uso: ver <a href="diagrama-de-clases.html#decisiones">decisiones de diseño</a>', '—'),
    ('PA-10', 'Pipeline de integración continua', 'No es un caso de uso: ver <a href="diagrama-de-clases.html#decisiones">decisiones de diseño</a>', '—'),
    ('PA-11', 'Frontend Angular', 'UC-17', '5'),
]

TRACE_ROWS = [[f'<strong>{a}</strong>', b, c, d] for a, b, c, d in TRACE]
s_traz = ("<section id=\"trazabilidad\">\n"
          "        <h2>Trazabilidad: de requisito a caso de uso</h2>\n"
          "        <p>La tabla inversa. Sirve para dos cosas: comprobar que no quede ningún requisito obligatorio sin caso de uso, y saber qué caso tocar si cambia una regla. Los puntos PA-01, PA-09 y PA-10 no son funcionales y por eso no tienen caso de uso propio; se cubren en el diagrama de clases y en la entrega.</p>\n"
          "        __TBL_TRAZ__\n"
          "      </section>")

# --------------------------------------------------------------------- montaje
sections = [
    s_como,
    s_general.replace('__FIG_D1__', hk.uml(uc_d1.build(), '<b>Diagrama 1.</b> Vista general: actores primarios, 11 casos de uso de negocio en dos módulos y el broker como actor secundario.', 'UC-01 … UC-11')),
    s_actores.replace('__TBL_ACTORES__', hk.table(['Actor', 'Tipo', 'Credencial o mecanismo', 'Casos de uso', 'Requisitos'], ACT_ROWS)),
    s_productos.replace('__FIG_D2__', hk.uml(uc_d2.build(), '<b>Diagrama 2.</b> MS Productos: UC-18 y UC-19 son «include»; UC-21 extiende UC-04 cuando el producto está inactivo; UC-20 publica el evento.', 'UC-01 … UC-06, UC-18 … UC-21')),
    s_solicitudes.replace('__FIG_D3A__', hk.uml(uc_d3a.build(), '<b>Diagrama 3.</b> Crear solicitud: UC-22 y UC-24 se incluyen siempre; UC-23 y UC-25 extienden el flujo cuando algo falla.', 'UC-07, UC-22 … UC-25')).replace('__FIG_D3B__', hk.uml(uc_d3b.build(), '<b>Diagrama 4.</b> Aprobar, consultar y consumir el evento: UC-27 se comparte entre aprobar y rechazar; UC-26 protege al consumidor.', 'UC-08 … UC-11, UC-26, UC-27')),
    s_transv.replace('__FIG_D4__', hk.uml(uc_d4.build(), '<b>Diagrama 5.</b> Transversales: el frontend entra por el gateway, que autentica, autoriza y propaga la correlación en cada petición.', 'UC-12 … UC-17')),
    s_catalogo.replace('__TBL_UC__', hk.table(['Código', 'Caso de uso', 'Actores', 'Qué hace y qué devuelve', 'Requisitos'], rows, 'compact')),
    s_traz.replace('__TBL_TRAZ__', hk.table(['Requisito', 'Qué exige', 'Casos de uso', 'Diagrama'], TRACE_ROWS, 'compact')),
]

rail = [
    ('Empezar', [('#como-leer', 'Cómo leer los diagramas'), ('#general', 'Diagrama 1 · vista general'), ('#actores', 'Actores')]),
    ('Detalle', [('#productos', 'MS Productos'), ('#solicitudes', 'MS Solicitudes'), ('#transversales', 'Transversales (PA)')]),
    ('Referencia', [('#catalogo', 'Catálogo de casos de uso'), ('#trazabilidad', 'Trazabilidad')]),
]

html = page.page(
    slug='casos-de-uso',
    title='Casos de uso · Prueba técnica Líder Técnico Java',
    eyebrow='Análisis y diseño · UML · Casos de uso',
    h1='Casos de uso: actores, alcance y trazabilidad',
    lead='Cinco diagramas que cubren los once casos de uso del negocio (UC-01 … UC-11), seis transversales (UC-12 … UC-17) y diez de detalle (UC-18 … UC-27) derivados de las reglas, la comunicación entre servicios y los puntos adicionales. Cada caso lleva código para trazarlo contra los requisitos del documento original.',
    notices=['<strong>Cómo se lee:</strong> los casos UC-nn son de este análisis; los códigos PRD, SOL, COM, RN y PA son los del PDF y aparecen citados en cada tabla.',
             'Los casos UC-18 … UC-27 son el detalle de validación, error y servicios transversales que el PDF pide en las secciones de comunicación, reglas y puntos adicionales.'],
    badges=['UC-01 … UC-27', '5 diagramas', '3 actores primarios', 'Trazabilidad completa'],
    rail=rail,
    sections=sections,
    foot='Casos de uso · Prueba técnica Líder Técnico Java · Dec 16, 2026. <a href="index.html">Volver al índice</a> · <a href="diagrama-de-clases.html">Diagrama de clases</a> · <a href="diagrama-de-secuencia.html">Diagrama de secuencia</a> · <a href="diagrama-de-estados.html">Diagrama de estados</a> · <a href="modelo-de-datos.html">Modelo de datos</a> · <a href="arquitectura.html">Arquitectura</a> · <a href="despliegue.html">Despliegue</a> · <a href="especificacion-implementacion.md">Especificación (.md)</a> · <a href="plan-implementacion.html">Plan de implementación</a>.',
    rail_foot='Análisis y diseño · UML<br>27 casos de uso<br>5 diagramas en SVG',
    extra_links='<a class="back" href="diagrama-de-clases.html">Diagrama de clases →</a>',
)

io.open(OUT, 'w', encoding='utf-8').write(html)
print('written', OUT, len(html), 'chars')
