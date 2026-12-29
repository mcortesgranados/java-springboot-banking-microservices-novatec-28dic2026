package com.banca.tecnica.productos.domain.exception;

import org.springframework.http.HttpStatus;

/** 409 PRODUCTO_INACTIVO: se intenta actualizar un producto que no está ACTIVO (RN-04). */
public class ProductoInactivoException extends ErrorDeNegocio {

    public ProductoInactivoException() {
        super("PRODUCTO_INACTIVO", "El producto está inactivo: reactívelo antes de editarlo.", HttpStatus.CONFLICT);
    }
}
