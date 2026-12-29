package com.banca.tecnica.productos.domain.exception;

import org.springframework.http.HttpStatus;

/** 404 PRODUCTO_NO_ENCONTRADO: no existe producto con ese código. */
public class ProductoNoEncontradoException extends ErrorDeNegocio {

    public ProductoNoEncontradoException(String codigo) {
        super("PRODUCTO_NO_ENCONTRADO", "No existe el producto con código " + codigo + ".", HttpStatus.NOT_FOUND);
    }
}
