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
