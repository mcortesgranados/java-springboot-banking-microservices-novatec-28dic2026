# -*- coding: utf-8 -*-
"""Construye docs/modelo-de-datos.html"""
import io
import os

import er1
import er2
import er3
import htmlkit as hk
import page

OUT = os.path.join(page.DOC, 'modelo-de-datos.html')


def R(*ids):
    return ' '.join(hk.rid(i) for i in ids)


s_como = """
      <section id="como-leer">
        <h2>Cómo leer este modelo de datos</h2>
        <p>Cada microservicio es dueño de su base (RT-02): MS Productos guarda el catálogo y MS Solicitudes guarda las solicitudes y la bitácora de eventos consumidos. El modelo entero cabe en tres figuras.</p>
        <div class="grid-cards">
          <div class="mini"><h4>Figura 1</h4><span class="big">producto</span><p>La tabla del catálogo: 12 columnas, código único e inmutable y las reglas de tasa, monto y moneda como CHECK.</p></div>
          <div class="mini"><h4>Figura 2</h4><span class="big">solicitud y evento_procesado</span><p>La solicitud con la instantánea del producto, el índice único parcial de RN-05 y la bitácora de idempotencia.</p></div>
          <div class="mini"><h4>Figura 3</h4><span class="big">La relación</span><p>Las dos bases frente a frente: qué apunta a qué sin clave foránea y por qué.</p></div>
        </div>
        <div class="lit">
          <ul>
            <li><strong>Cabecera oscura:</strong> el nombre de la tabla y, a la derecha, el microservicio dueño. La figura 3 añade el contenedor de la base de datos.</li>
            <li><strong>Cada fila es una columna:</strong> la marca a la izquierda, el nombre en la base y el tipo PostgreSQL a la derecha. Si el tipo no lleva <code>NULL</code>, la columna es NOT NULL. Solo seis columnas admiten NULL: <code>motivo_rechazo</code> y las cinco <code>producto_*</code>; cuándo se permite lo dicen <code>ck_solicitud_sin_producto</code> y <code>ck_solicitud_instantanea</code>.</li>
            <li><strong>Marcas:</strong> <span class="mark">PK</span> clave primaria, <span class="mark">UQ</span> valor único, <span class="mark">UX</span> índice único parcial, <span class="mark">LOG</span> referencia lógica a la otra base (no hay FK), <span class="mark">IX</span> índice y <span class="mark">CK</span> restricción CHECK.</li>
            <li><strong>El compartimento inferior</strong> lista índices y restricciones con su nombre real: es lo que se escribe en la migración Flyway.</li>
            <li><strong>Los nombres de columna son los de la base</strong> (snake_case). En las tablas de cada sección está, al lado, el atributo del <a href="diagrama-de-clases.html">diagrama de clases</a> al que corresponden.</li>
          </ul>
        </div>
        <div class="note"><strong>Motor y migraciones (RT-02):</strong> PostgreSQL en las dos bases; el esquema lo versiona Flyway con una carpeta <code>db/migration</code> por microservicio. <code>V1</code> crea las tablas y <code>V2</code> añade el índice único parcial de RN-05 en MS Solicitudes. Los tipos son los de PostgreSQL: <code>uuid</code>, <code>varchar</code>, <code>numeric</code>, <code>boolean</code>, <code>timestamptz</code> y <code>bigint</code>.</div>
      </section>
"""

s_productos = """
      <section id="productos">
        <h2>Figura 1 · La tabla <code>producto</code> (MS Productos)</h2>
        <p>El catálogo entero vive en una tabla. Las doce columnas salen de los atributos de <code>Producto</code> en el <a href="diagrama-de-clases.html#dominio-productos">diagrama 1 de clases</a>: la identidad, los datos que se registran en PRD-01, el estado y las tres columnas de control.</p>
        __FIG_ER1__
        <div class="lit">
          <ul>
            <li><strong>Dos identidades.</strong> <code>id</code> (uuid) es la clave técnica que usan las claves y el evento; <code>codigo</code> (varchar(20)) es la clave de negocio: los endpoints y la relación con solicitudes van por el código (RN-01).</li>
            <li><strong>El código no se toca.</strong> <code>actualizar(datos)</code> cambia nombre, tipo, descripción, tasa, monto, moneda y estado, nunca <code>codigo</code>. El UNIQUE es lo que impide que existan dos productos con el mismo.</li>
            <li><strong>Los tres CHECK de negocio.</strong> Tasa entre 0 y 100 y monto no negativo (RN-02); USD solo en cuentas de ahorros o CDT (RN-03). Los CHECK de tipo, moneda y estado limitan los valores de las enumeraciones.</li>
            <li><strong>Desactivar es un UPDATE, no un DELETE</strong> (PRD-05). La fila sigue con estado INACTIVO: por eso una solicitud vieja puede seguir nombrando el producto y la validación responde <code>PRODUCTO_INACTIVO</code>.</li>
            <li><strong>Control.</strong> Las fechas son <code>timestamptz</code> y <code>version</code> es el <code>@Version</code> de JPA: el bloqueo optimista que convierte dos ediciones simultáneas en un 409 (PRD-04).</li>
          </ul>
        </div>
        __TBL_PROD__
      </section>
"""

s_solicitudes = """
      <section id="solicitudes">
        <h2>Figura 2 · Las tablas <code>solicitud</code> y <code>evento_procesado</code> (MS Solicitudes)</h2>
        <p>La base de solicitudes tiene dos tablas que no se hablan entre sí por clave foránea. <code>solicitud</code> guarda el agregado completo, incluida la instantánea de lo que el catálogo respondió, y <code>evento_procesado</code> guarda un id por evento consumido: es lo que hace idempotente al consumidor (PA-04).</p>
        __FIG_ER2__
        <div class="lit">
          <ul>
            <li><strong>Quince columnas.</strong> Las siete primeras son la solicitud (SOL-01): documento del cliente, código del producto, monto inicial, moneda, estado y motivo. Las cinco <code>producto_*</code> son la instantánea; las tres últimas, control.</li>
            <li><strong>Las seis columnas que admiten NULL van atadas a reglas.</strong> <code>motivo_rechazo</code> es nulo salvo en RECHAZADA (<code>ck_solicitud_motivo</code>), y la instantánea solo falta cuando el motivo es <code>PRODUCTO_NO_EXISTE</code>: SOL-01 pide guardar la solicitud rechazada aunque el producto no exista, y en ese caso no hubo nada que copiar. <code>ck_solicitud_instantanea</code> obliga a que las cinco columnas vayan juntas y <code>ck_solicitud_sin_producto</code> a que solo falten en ese motivo.</li>
            <li><strong>La instantánea es un objeto de valor incrustado</strong> (<code>@Embedded</code>), no una relación. Copia nombre, moneda, monto mínimo, tasa y activo; el código no se duplica: <code>codigo_producto</code> es a la vez la referencia lógica y el código de <code>ProductoConsultado</code>.</li>
            <li><strong>Tres columnas en <code>evento_procesado</code>:</strong> <code>evento_id</code> es la PK (el <code>eventoId</code> del diagrama de clases), <code>producto_id</code> el id que traía el mensaje y <code>procesado_en</code> el instante. El INSERT choca si el evento se repite.</li>
            <li><strong>Dos índices además del único parcial:</strong> <code>ix_solicitud_documento</code> para listar por cliente (SOL-03) e <code>ix_solicitud_producto</code> para que el evento encuentre las pendientes de un producto (COM-02).</li>
          </ul>
        </div>
        __TBL_SOL__
        <p>La bitácora de idempotencia es más corta: tres columnas y una sola clave.</p>
        __TBL_EV__
      </section>
"""

s_relaciones = """
      <section id="relaciones">
        <h2>Figura 3 · La relación entre las dos bases</h2>
        <p>DIA-02 pide «las tablas de cada microservicio y sus relaciones», y RT-02 prohíbe compartir base. Con esas dos condiciones la relación no puede ser una clave foránea: es un contrato entre servicios. La figura pone las dos bases frente a frente.</p>
        __FIG_ER3__
        <div class="lit">
          <ul>
            <li><strong>Un producto, muchas solicitudes.</strong> <code>solicitud.codigo_producto</code> apunta a <code>producto.codigo</code>; el lado «muchos» está en la solicitud. Como no hay FK, la integridad la mantienen la validación al crear o revalidar y la instantánea.</li>
            <li><strong>La instantánea hace la solicitud autónoma.</strong> Aprobar revalida contra el catálogo, pero leer una solicitud o listarla no necesita llamar a MS Productos: lo que se mostró al cliente está en la fila (COM-03).</li>
            <li><strong>Si el producto cambia, la solicitud no.</strong> El nombre, la moneda, la tasa o el monto mínimo que se copiaron al crear siguen ahí aunque el catálogo se actualice o desactive el producto.</li>
            <li><strong><code>evento_procesado.producto_id</code> es otra referencia lógica:</strong> el id (UUID) del producto que traía el evento. Ninguna consulta lo une con <code>producto.id</code>; viaja para trazabilidad.</li>
            <li><strong>El evento no es una relación de datos, es un mensaje.</strong> Sale del topic <code>productos.eventos</code> con id, codigoProducto, ocurridoEn y correlationId (<a href="diagrama-de-secuencia.html#evento">diagrama 4 de secuencia</a>). MS Solicitudes lo usa para cerrar las pendientes y anota el id en <code>evento_procesado</code>.</li>
          </ul>
        </div>
      </section>
"""

s_indices = """
      <section id="indices">
        <h2>Índices y restricciones, uno por uno</h2>
        <p>Todo lo que el motor hace cumplir está en el compartimento inferior de las figuras 1 y 2. Aquí está reunido con la operación que usa cada índice y el requisito que lo pide. Un índice que ninguna consulta usa es peso muerto: por eso son tan pocos.</p>
        __TBL_IDX__
        <div class="note"><strong>Lo que no está y por qué:</strong> no hay índice suelto sobre <code>estado</code> ni sobre <code>codigo_producto</code>. La consulta del evento ya la cubre <code>ix_solicitud_producto</code> con su WHERE, la de RN-05 la cubre <code>ux_solicitud_pendiente</code>, y no hay claves foráneas que indexar porque no hay claves foráneas.</div>
      </section>
"""

s_rn05 = """
      <section id="rn-05">
        <h2>RN-05 en la práctica: el índice único parcial</h2>
        <p>RN-05 no dice «un cliente no puede repetir producto»: dice que no puede tener dos solicitudes <em>pendientes</em> del mismo producto. Un UNIQUE a secas sería más fácil de escribir y estaría mal: impediría volver a solicitar un producto después de un rechazo o de una aprobación. El WHERE del índice es la regla escrita en SQL.</p>
        <p>Un CHECK no sirve aquí: mira una fila y no puede ver si existe otra del mismo cliente. El índice único parcial sí: solo indexa las filas que cumplen el WHERE y, entre esas, exige que el par <code>(documento, codigo_producto)</code> no se repita.</p>
        __TBL_RN05__
        <div class="lit">
          <ul>
            <li><strong>El paso 3 es el que importa.</strong> <code>existePendiente(doc, codigo)</code> ya respondió <code>true</code> antes de llamar al catálogo y el servicio devuelve 409 con el mensaje claro (diagrama 2 de secuencia, rama A).</li>
            <li><strong>Si dos peticiones idénticas pasan ese control a la vez,</strong> la que inserta segunda choca contra el índice: PostgreSQL responde <code>23505</code>, el repositorio lo traduce a <code>DataIntegrityViolationException</code> y el handler devuelve el mismo 409 sin crear fila. La base es la última línea de defensa; el servicio es el que explica.</li>
            <li><strong>Las cerradas nunca ocuparon el cupo.</strong> APROBADA y RECHAZADA no están en el índice: aprobar una solicitud o rechazarla la libera sin tocar el índice.</li>
          </ul>
        </div>
        __SQL__
      </section>
"""

s_traz = """
      <section id="trazabilidad">
        <h2>Trazabilidad: de requisito a tabla, índice o restricción</h2>
        <p>Los requisitos que tocan la persistencia y dónde se cumplen. Los códigos son los del PDF; los nombres de tablas, columnas y restricciones son los de estas figuras.</p>
        __TBL_TRAZ__
      </section>
"""

s_decisiones = """
      <section id="decisiones">
        <h2>Decisiones y límites del modelo</h2>
        <p>Lo que hay detrás de cada tabla, en el orden en que lo explicaría en la entrevista, y lo que dejé fuera a propósito.</p>
        <div class="steps-n">
          <div class="step-n"><span class="n">1</span><p><strong>Una base por servicio, sin claves foráneas (RT-02).</strong> MS Productos es dueño de <code>producto</code>; MS Solicitudes, de <code>solicitud</code> y <code>evento_procesado</code>. Ninguna tabla apunta a la otra base: sería una FK entre servidores distintos. La relación se mantiene por contrato: el código del producto y la instantánea.</p></div>
          <div class="step-n"><span class="n">2</span><p><strong>UUID como clave técnica y el código como clave de negocio.</strong> El <code>id</code> (uuid) es estable, no depende del negocio y es lo que viaja en el evento; el <code>codigo</code> es lo que usan el negocio y los endpoints (RN-01) y lleva el UNIQUE. La relación entre servicios viaja por el código, no por el id.</p></div>
          <div class="step-n"><span class="n">3</span><p><strong>La instantánea es un <code>@Embedded</code>, no una relación (COM-03).</strong> <code>solicitud</code> guarda cinco columnas <code>producto_*</code> con lo que el catálogo respondió. Así leer o listar una solicitud no depende de MS Productos, y la aprobación puede revalidar contra el catálogo sin perder lo que vio el cliente. El <code>codigo</code> de <code>ProductoConsultado</code> es <code>codigo_producto</code>: no se duplica. Y si el producto no existía, la fila se guarda igual —SOL-01 pide la solicitud rechazada— pero sin instantánea: <code>ck_solicitud_instantanea</code> y <code>ck_solicitud_sin_producto</code> obligan a que las cinco columnas vayan juntas y a que solo falten con motivo <code>PRODUCTO_NO_EXISTE</code>.</p></div>
          <div class="step-n"><span class="n">4</span><p><strong>RN-05 vive en un índice único parcial.</strong> <code>UNIQUE (documento, codigo_producto) WHERE estado = 'PENDIENTE'</code> es la regla escrita en SQL. No sustituye a <code>existePendiente</code>: la comprobación del servicio da el 409 con mensaje claro; el índice cierra la carrera entre dos peticiones. Un CHECK no podía hacerlo: no ve otras filas.</p></div>
          <div class="step-n"><span class="n">5</span><p><strong>El motivo es parte del estado, no un texto suelto.</strong> <code>ck_solicitud_motivo</code> obliga a que haya motivo si y solo si el estado es RECHAZADA. Una solicitud rechazada sin motivo no entra en la tabla (SOL-01).</p></div>
          <div class="step-n"><span class="n">6</span><p><strong>Los enums se guardan como texto.</strong> <code>@Enumerated(EnumType.STRING)</code> en JPA y varchar con CHECK en la base: se lee en cualquier consulta y añadir un valor es cambiar el enum y la restricción, no renumerar. Los importes y la tasa van en <code>numeric</code> y <code>BigDecimal</code>, nunca en <code>double</code>; las fechas, en <code>timestamptz</code>, que es lo que mapea <code>Instant</code>.</p></div>
          <div class="step-n"><span class="n">7</span><p><strong>Concurrencia: <code>version</code> en las dos tablas.</strong> <code>solicitud</code> también lleva <code>version</code>: dos asesores aprobando a la vez, o el asesor y el evento de desactivación, compiten por la misma fila. El UPDATE compara la versión y la incrementa; el que llega tarde no pisa nada y recibe 409.</p></div>
          <div class="step-n"><span class="n">8</span><p><strong>Lo que no añadí a propósito.</strong> No hay tabla de usuarios ni de asesores: la identidad y el rol llegan en el JWT (PA-06), y la solicitud no guarda quién aprobó; si se pidiera, sería una columna <code>aprobado_por</code>. No hay borrado lógico con <code>deleted_at</code>: desactivar es <code>estado = INACTIVO</code>. No hay outbox: la secuencia publica tras el commit, con el riesgo que allí se declara. Y <code>evento_procesado</code> no se purga: crece un registro por evento; si el volumen lo pidiera, se le añadiría retención por <code>procesado_en</code>.</p></div>
          <div class="step-n"><span class="n">9</span><p><strong>Los límites numéricos son decisiones, no requisitos.</strong> <code>varchar(20)</code> para el código y el documento, <code>varchar(120)</code> para el nombre o <code>varchar(500)</code> para la descripción son tamaños de diseño: se cambian en la migración sin tocar el dominio. <code>numeric(19,2)</code> aguanta un saldo bancario en COP; <code>numeric(5,2)</code> cubre la tasa de 0.00 a 100.00.</p></div>
          <div class="step-n"><span class="n">10</span><p><strong>Un límite que dejo dicho: el documento se guarda tal cual llega.</strong> Si un cliente escribe <code>1032456789</code> y otro día <code>10.324.5678</code>, para la base son dos documentos distintos y RN-05 no los relaciona. Normalizar en la frontera (quitar puntos y espacios) sería la mejora; hoy la validación de formato decide qué se acepta.</p></div>
        </div>
        <div class="note"><strong>Si tuviera que defender una sola pieza del modelo,</strong> defendería el índice único parcial de RN-05: una regla de negocio escrita como restricción, con el WHERE justo para no castigar los casos legítimos. La segunda sería la instantánea: es lo que permite que las dos bases no se necesiten en caliente.</div>
      </section>
"""

TBL_PROD = [
    ('id', 'id', 'UUID', 'Clave primaria técnica (<code>producto_pkey</code>). La genera el servicio al registrar.'),
    ('codigo', 'codigo', 'CodigoProducto', 'RN-01: único (<code>uq_producto_codigo</code>) e inmutable.'),
    ('nombre', 'nombre', 'String', 'PRD-01; hasta 120 caracteres.'),
    ('tipo', 'tipo', 'TipoProducto', 'PRD-01: cuenta de ahorros, cuenta corriente, CDT, tarjeta de crédito o crédito de consumo.'),
    ('descripcion', 'descripcion', 'String', 'PRD-01: texto libre; hasta 500 caracteres.'),
    ('tasa_anual', 'tasaAnual', 'TasaInteres', 'RN-02: entre 0 % y 100 %, con dos decimales.'),
    ('monto_minimo', 'montoMinimo', 'Monto', 'RN-02: no negativo; <code>numeric(19,2)</code>.'),
    ('moneda', 'moneda', 'Moneda', 'COP o USD. Si es USD, el tipo solo puede ser cuenta de ahorros o CDT (RN-03).'),
    ('estado', 'estado', 'EstadoProducto', 'ACTIVO o INACTIVO; desactivar no borra la fila (PRD-05).'),
    ('creado_en', 'creadoEn', 'Instant', 'Se fija al registrar (PRD-01).'),
    ('actualizado_en', 'actualizadoEn', 'Instant', 'Se renueva en cada actualización (PRD-01, PRD-04).'),
    ('version', 'version', 'long', '<code>@Version</code>: bloqueo optimista (PRD-04).'),
]

TBL_SOL = [
    ('id', 'id', 'UUID', 'Clave primaria técnica (<code>solicitud_pkey</code>).'),
    ('documento', 'documentoCliente.numero', 'DocumentoCliente', 'SOL-01: número de documento del cliente.'),
    ('codigo_producto', 'codigoProducto', 'CodigoProducto', 'Referencia lógica a <code>producto.codigo</code> (sin FK). Es también el <code>codigo</code> de la instantánea.'),
    ('monto_inicial', 'montoInicial', 'Monto', 'SOL-01: el monto que pidió el cliente.'),
    ('moneda', 'moneda', 'Moneda', 'SOL-01: COP o USD.'),
    ('estado', 'estado', 'EstadoSolicitud', 'PENDIENTE, APROBADA o RECHAZADA.'),
    ('motivo_rechazo', 'motivoRechazo', 'MotivoRechazo', 'NULL salvo en RECHAZADA (<code>ck_solicitud_motivo</code>); cinco valores posibles.'),
    ('producto_nombre', 'producto.nombre', 'String', 'Instantánea: nombre que tenía el producto al consultarlo. NULL solo con motivo PRODUCTO_NO_EXISTE.'),
    ('producto_moneda', 'producto.moneda', 'String', 'Instantánea: moneda del producto. NULL con PRODUCTO_NO_EXISTE.'),
    ('producto_monto_minimo', 'producto.montoMinimo', 'BigDecimal', 'Instantánea: monto mínimo del producto. NULL con PRODUCTO_NO_EXISTE.'),
    ('producto_tasa_anual', 'producto.tasaAnual', 'BigDecimal', 'Instantánea: tasa anual del producto. NULL con PRODUCTO_NO_EXISTE.'),
    ('producto_activo', 'producto.activo', 'boolean', 'Instantánea: si estaba activo cuando se consultó. NULL con PRODUCTO_NO_EXISTE.'),
    ('creado_en', 'creadoEn', 'Instant', 'Se fija al crear la solicitud.'),
    ('actualizado_en', 'actualizadoEn', 'Instant', 'Se renueva al aprobar o al rechazar.'),
    ('version', 'version', 'long', '<code>@Version</code>: bloqueo optimista (aprobación y evento).'),
]

TBL_EV = [
    ('evento_id', 'eventoId', 'UUID', 'Clave primaria. El id del evento; si el INSERT choca, el mensaje ya se procesó (PA-04).'),
    ('producto_id', 'productoId', 'UUID', 'Id del producto que traía el evento; referencia lógica, sin FK.'),
    ('procesado_en', 'procesadoEn', 'Instant', 'Instante en que se procesó, en la misma transacción del rechazo.'),
]

TBL_IDX = [
    ('<code>producto_pkey</code>', 'producto', '<code>PRIMARY KEY (id)</code>', 'Buscar un producto por id', '—'),
    ('<code>uq_producto_codigo</code>', 'producto', '<code>UNIQUE (codigo)</code>', 'Buscar por código, alta y actualización (PRD-02)', R('RN-01', 'RN-06')),
    ('<code>ck_producto_tasa</code>', 'producto', '<code>CHECK (tasa_anual BETWEEN 0 AND 100)</code>', 'INSERT y UPDATE de producto', R('RN-02')),
    ('<code>ck_producto_monto</code>', 'producto', '<code>CHECK (monto_minimo &gt;= 0)</code>', 'INSERT y UPDATE de producto', R('RN-02')),
    ('<code>ck_producto_usd</code>', 'producto', "<code>CHECK (moneda &lt;&gt; 'USD' OR tipo IN ('CUENTA_AHORROS','CDT'))</code>", 'INSERT y UPDATE de producto', R('RN-03')),
    ('<code>ck_producto_tipo</code>', 'producto', "<code>CHECK (tipo IN ('CUENTA_AHORROS','CUENTA_CORRIENTE',<br>'CDT','TARJETA_CREDITO','CREDITO_CONSUMO'))</code>", 'Dominio de <code>TipoProducto</code>', R('PRD-01')),
    ('<code>ck_producto_moneda</code>', 'producto', "<code>CHECK (moneda IN ('COP','USD'))</code>", 'Dominio de <code>Moneda</code>', R('PRD-01')),
    ('<code>ck_producto_estado</code>', 'producto', "<code>CHECK (estado IN ('ACTIVO','INACTIVO'))</code>", 'Dominio de <code>EstadoProducto</code>', R('PRD-01', 'PRD-05')),
    ('<code>solicitud_pkey</code>', 'solicitud', '<code>PRIMARY KEY (id)</code>', 'Aprobar, rechazar o consultar por id (SOL-02, SOL-03)', '—'),
    ('<code>ux_solicitud_pendiente</code>', 'solicitud', "<code>UNIQUE (documento, codigo_producto) WHERE estado = 'PENDIENTE'</code>", 'Crear: la segunda pendiente del mismo cliente y producto choca', R('RN-05')),
    ('<code>ix_solicitud_documento</code>', 'solicitud', '<code>(documento, creado_en DESC)</code>', 'Listar las solicitudes de un cliente (SOL-03)', R('SOL-03')),
    ('<code>ix_solicitud_producto</code>', 'solicitud', "<code>(codigo_producto) WHERE estado = 'PENDIENTE'</code>", 'El UPDATE de <code>rechazarPendientes</code> al consumir el evento', R('COM-02')),
    ('<code>ck_solicitud_motivo</code>', 'solicitud', "<code>CHECK ((estado = 'RECHAZADA') = (motivo_rechazo IS NOT NULL))</code>", 'INSERT y UPDATE de solicitud', R('SOL-01')),
    ('<code>ck_solicitud_instantanea</code>', 'solicitud', '<code>CHECK (num_nonnulls(producto_nombre, producto_moneda, producto_monto_minimo, producto_tasa_anual, producto_activo) IN (0, 5))</code>', 'Las cinco columnas de la instantánea van juntas o no van', R('SOL-01')),
    ('<code>ck_solicitud_sin_producto</code>', 'solicitud', "<code>CHECK ((producto_nombre IS NULL) = (motivo_rechazo IS NOT DISTINCT FROM 'PRODUCTO_NO_EXISTE'))</code>", 'Una solicitud solo puede quedarse sin instantánea si el producto no existía', R('SOL-01')),
    ('<code>ck_solicitud_estado</code>', 'solicitud', "<code>CHECK (estado IN ('PENDIENTE','APROBADA','RECHAZADA'))</code>", 'Dominio de <code>EstadoSolicitud</code>', R('SOL-01')),
    ('<code>ck_solicitud_moneda</code>', 'solicitud', "<code>CHECK (moneda IN ('COP','USD'))</code>", 'Dominio de <code>Moneda</code>', R('SOL-01')),
    ('<code>evento_procesado_pkey</code>', 'evento_procesado', '<code>PRIMARY KEY (evento_id)</code>', '<code>procesarUnaVez</code>: el INSERT repetido choca', R('PA-04')),
]

TBL_RN05 = [
    ('1', 'POST /api/solicitudes con un monto por debajo del mínimo', 'S1 = RECHAZADA (<code>MONTO_INSUFICIENTE</code>)', 'No entra: el WHERE solo indexa PENDIENTE', '201 Created'),
    ('2', 'POST /api/solicitudes con un monto válido', 'S1 RECHAZADA · S2 = PENDIENTE', 'S2 ocupa (1032456789, AHO-01); la rechazada no estorba', '201 Created'),
    ('3', 'POST /api/solicitudes otra vez', 'S1 RECHAZADA · S2 PENDIENTE · se intenta S3', 'S3 choca con S2 → <code>23505</code>', '409 Conflict, sin crear fila'),
    ('4', 'POST /api/solicitudes/{S2}/aprobacion', 'S1 RECHAZADA · S2 = APROBADA', 'S2 sale del índice: su estado ya no es PENDIENTE', '200 OK'),
    ('5', 'POST /api/solicitudes', 'S1 RECHAZADA · S2 APROBADA · S4 = PENDIENTE', 'S4 ocupa el cupo sin chocar', '201 Created'),
]

TRAZ = [
    ('DIA-02', 'Las tablas de cada microservicio y sus relaciones', '<code>producto</code>, <code>solicitud</code> y <code>evento_procesado</code>; relación lógica por código', '1, 2 y 3'),
    ('RT-02', 'Una base por microservicio, con scripts versionados', 'Dos bases PostgreSQL (<code>ms_productos</code>, <code>ms_solicitudes</code>) y migraciones Flyway', '3'),
    ('RN-01', 'Código único e inmutable', '<code>uq_producto_codigo</code>; <code>actualizar()</code> no escribe <code>codigo</code>', '1'),
    ('RN-02', 'Tasa entre 0 y 100; monto no negativo', '<code>ck_producto_tasa</code> y <code>ck_producto_monto</code>, además del validador del dominio', '1'),
    ('RN-03', 'USD solo en cuentas de ahorros o CDT', '<code>ck_producto_usd</code>', '1'),
    ('RN-04', 'Un producto inactivo no se actualiza hasta reactivarse', 'No es una restricción de tabla: lo impide <code>validarActualizable()</code>; la base guarda <code>estado</code> y <code>version</code>', '1'),
    ('RN-05', 'Un cliente, una sola pendiente por producto', '<code>ux_solicitud_pendiente</code>, más <code>existePendiente</code> en el servicio', '2'),
    ('RN-06', 'La consulta por código debe responder rápido', '<code>uq_producto_codigo</code> para la búsqueda y la caché de PA-02 delante', '1'),
    ('PRD-01', 'Registrar producto con todos sus datos y fechas', 'Las columnas de <code>producto</code> y sus CHECK de dominio', '1'),
    ('PRD-02', 'Consultar un producto por su código', 'Búsqueda por <code>codigo</code> sobre <code>uq_producto_codigo</code>', '1'),
    ('PRD-03', 'Listar con filtros y paginación', 'Sin índice propio: el listado sale de la caché; el candidato futuro sería (estado, tipo, tasa_anual)', '1'),
    ('PRD-04', 'Actualizar un producto', '<code>actualizado_en</code> y <code>version</code>: el bloqueo optimista evita pisar cambios', '1'),
    ('PRD-05', 'Desactivar sin borrar', '<code>estado</code> pasa a INACTIVO; la fila no se elimina', '1'),
    ('SOL-01', 'Solicitud con documento, código, monto y moneda; pendiente o rechazada con motivo', 'Columnas de <code>solicitud</code>, <code>ck_solicitud_motivo</code> y los CHECK de la instantánea', '2'),
    ('SOL-02', 'Aprobar una solicitud pendiente', "El UPDATE filtra <code>estado = 'PENDIENTE'</code> y compara <code>version</code>; el índice parcial usa ese mismo filtro", '2'),
    ('SOL-03', 'Consultar por id y listar las de un cliente', '<code>solicitud_pkey</code> e <code>ix_solicitud_documento</code>', '2'),
    ('COM-02', 'Evento al desactivar un producto', '<code>ix_solicitud_producto</code> sirve al UPDATE de <code>rechazarPendientes</code>', '2'),
    ('COM-03', 'Respuesta clara si el catálogo no responde', 'La instantánea permite leer y listar solicitudes sin llamar al catálogo', '2 y 3'),
    ('PA-04', 'Consumidor idempotente', '<code>evento_procesado</code> con <code>evento_id</code> como PK', '2'),
    ('RT-07', 'Errores claros y códigos HTTP correctos', 'La violación de <code>uq_producto_codigo</code> o <code>ux_solicitud_pendiente</code> termina en un 409 con mensaje', '1 y 2'),
]

SQL = """<pre class="sql"><span class="c">-- ms-solicitudes · V1__crear_solicitud.sql (fragmento: la tabla ya existe)</span>
<span class="k">ALTER TABLE</span> solicitud <span class="k">ADD CONSTRAINT</span> ck_solicitud_motivo
    <span class="k">CHECK</span> ((estado = 'RECHAZADA') = (motivo_rechazo <span class="k">IS NOT NULL</span>));

<span class="c">-- ms-solicitudes · V2__indice_pendiente.sql</span>
<span class="k">CREATE UNIQUE INDEX</span> ux_solicitud_pendiente
    <span class="k">ON</span> solicitud (documento, codigo_producto)
    <span class="k">WHERE</span> estado = 'PENDIENTE';</pre>"""

sections = [
    s_como,
    s_productos.replace('__FIG_ER1__', hk.uml(er1.build(), '<b>Diagrama 1.</b> La tabla <code>producto</code> del MS Productos: identidad, datos, estado y control, con sus índices y restricciones en el compartimento inferior.', 'DIA-02 · RT-02 · RN-01 … RN-03')).replace('__TBL_PROD__', hk.table(['Columna', 'Atributo en el diagrama de clases', 'Tipo en Java', 'Regla o requisito'], [[f'<code>{a}</code>', f'<code>{b}</code>', f'<code>{c}</code>', d] for a, b, c, d in TBL_PROD], 'compact')),
    s_solicitudes.replace('__FIG_ER2__', hk.uml(er2.build(), '<b>Diagrama 2.</b> Las tablas <code>solicitud</code> y <code>evento_procesado</code> del MS Solicitudes: la instantánea <code>ProductoConsultado</code> como columnas <code>producto_*</code> y el índice único parcial de RN-05.', 'DIA-02 · RN-05 · PA-04')).replace('__TBL_SOL__', hk.table(['Columna', 'Atributo en el diagrama de clases', 'Tipo en Java', 'Regla o requisito'], [[f'<code>{a}</code>', f'<code>{b}</code>', f'<code>{c}</code>', d] for a, b, c, d in TBL_SOL], 'compact')).replace('__TBL_EV__', hk.table(['Columna', 'Atributo en el diagrama de clases', 'Tipo en Java', 'Regla o requisito'], [[f'<code>{a}</code>', f'<code>{b}</code>', f'<code>{c}</code>', d] for a, b, c, d in TBL_EV], 'compact')),
    s_relaciones.replace('__FIG_ER3__', hk.uml(er3.build(), '<b>Diagrama 3.</b> Las dos bases frente a frente: un producto tiene muchas solicitudes y la relación entre las dos tablas se dibuja discontinua porque ninguna clave foránea cruza de una base a la otra.', 'RT-02 · DIA-02')),
    s_indices.replace('__TBL_IDX__', hk.table(['Nombre', 'Tabla', 'Definición en PostgreSQL', 'Qué operación lo usa', 'Requisito'], [[a, f'<code>{b}</code>', c, d, e] for a, b, c, d, e in TBL_IDX], 'compact')),
    s_rn05.replace('__TBL_RN05__', hk.table(['Paso', 'Operación', 'Filas de ese cliente y ese producto', 'Índice único parcial', 'Respuesta'], [[f'<strong>{a}</strong>', f'<code>{b}</code>' if '/api/' in b else b, c, d, '<strong>' + e.split(' ')[0] + '</strong> ' + ' '.join(e.split(' ')[1:])] for a, b, c, d, e in TBL_RN05], 'compact')).replace('__SQL__', SQL),
    s_traz.replace('__TBL_TRAZ__', hk.table(['Requisito', 'Qué exige', 'Dónde se cumple', 'Figura'], [[f'<strong>{a}</strong>', b, c, d] for a, b, c, d in TRAZ], 'compact')),
    s_decisiones,
]

rail = [
    ('Empezar', [('#como-leer', 'Cómo leer el modelo')]),
    ('Tablas', [('#productos', '1 · producto'), ('#solicitudes', '2 · solicitud y evento_procesado'), ('#relaciones', '3 · La relación entre bases')]),
    ('Referencia', [('#indices', 'Índices y restricciones'), ('#rn-05', 'RN-05 en la práctica'), ('#trazabilidad', 'Trazabilidad'), ('#decisiones', 'Decisiones y límites')]),
]

html = page.page(
    slug='modelo-de-datos',
    title='Modelo de datos · Prueba técnica Líder Técnico Java',
    eyebrow='Análisis y diseño · UML · Modelo de datos',
    h1='Modelo de datos: tres tablas, dos bases y una relación lógica',
    lead='Tres tablas repartidas en dos bases PostgreSQL: <code>producto</code> en MS Productos, y <code>solicitud</code> y <code>evento_procesado</code> en MS Solicitudes. Cada tabla con sus columnas, tipos, clave primaria, índices y restricciones. Entre las dos bases no hay claves foráneas: la relación es lógica y la sostienen el código del producto y la instantánea que guarda la solicitud.',
    notices=['<strong>Del PDF al diagrama:</strong> DIA-02 pide «las tablas de cada microservicio y sus relaciones» y RT-02 una base por microservicio con scripts versionados; de ahí salen las tres figuras. RN-01, RN-05, SOL-01, PRD-01 y PA-04 son las reglas que se ven en el esquema.',
             'Los diagramas están en SVG dentro de la página: se pueden ampliar y exportar sin perder calidad.'],
    badges=['3 tablas', '2 bases PostgreSQL', 'DIA-02 · RT-02', 'RN-05 · índice parcial'],
    rail=rail,
    sections=sections,
    foot='Modelo de datos · Prueba técnica Líder Técnico Java · Dec 16, 2026. <a href="index.html">Volver al índice</a> · <a href="casos-de-uso.html">Casos de uso</a> · <a href="diagrama-de-clases.html">Diagrama de clases</a> · <a href="diagrama-de-secuencia.html">Diagrama de secuencia</a> · <a href="diagrama-de-estados.html">Diagrama de estados</a> · <a href="arquitectura.html">Arquitectura</a> · <a href="despliegue.html">Despliegue</a> · <a href="especificacion-implementacion.md">Especificación (.md)</a> · <a href="plan-implementacion.html">Plan de implementación</a>.',
    rail_foot='Análisis y diseño · Modelo de datos<br>3 tablas · 2 bases PostgreSQL<br>DIA-02 · RT-02 · RN-05',
    extra_links='<a class="back" href="diagrama-de-estados.html">← Diagrama de estados</a> <a class="back" href="arquitectura.html">Arquitectura →</a>',
)

io.open(OUT, 'w', encoding='utf-8').write(html)
print('written', OUT, len(html), 'chars')
