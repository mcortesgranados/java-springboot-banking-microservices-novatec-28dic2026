CREATE UNIQUE INDEX ux_solicitud_pendiente
    ON solicitud (documento, codigo_producto)
    WHERE estado = 'PENDIENTE';

CREATE INDEX ix_solicitud_documento ON solicitud (documento, creado_en DESC);
CREATE INDEX ix_solicitud_producto  ON solicitud (codigo_producto) WHERE estado = 'PENDIENTE';
