package com.banca.tecnica.solicitudes.infrastructure.web;

import com.banca.tecnica.solicitudes.domain.exception.ErrorDeNegocio;
import com.banca.tecnica.solicitudes.domain.exception.SolicitudPendienteDuplicadaException;
import com.banca.tecnica.solicitudes.domain.exception.VersionDesactualizadaException;
import com.banca.tecnica.solicitudes.infrastructure.web.dto.ErrorRespuesta;
import org.slf4j.MDC;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.orm.ObjectOptimisticLockingFailureException;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;

/**
 * Traduce las excepciones a {@link ErrorRespuesta} (§3.2): mismo JSON de tres campos que
 * ms-productos, con el estado HTTP y el código estable de la tabla. El 401 y el 403 no pasan
 * por aquí: los produce la cadena de seguridad.
 */
@RestControllerAdvice
public class ManejadorErrores {

    private static final String UX_PENDIENTE = "ux_solicitud_pendiente";

    /** Cualquier hija de {@link ErrorDeNegocio} responde con su código, su mensaje y su estado. */
    @ExceptionHandler(ErrorDeNegocio.class)
    public ResponseEntity<ErrorRespuesta> negocio(ErrorDeNegocio ex) {
        return respuesta(ex.httpStatus(), ex.codigo(), ex.mensaje());
    }

    /** Cuerpo que no cumple las anotaciones de Jakarta: 400 DATOS_INVALIDOS con el primer campo. */
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ErrorRespuesta> validacion(MethodArgumentNotValidException ex) {
        String detalle = ex.getBindingResult().getFieldErrors().stream()
                .findFirst()
                .map(ManejadorErrores::describir)
                .orElse("La petición no es válida.");
        return respuesta(HttpStatus.BAD_REQUEST, "DATOS_INVALIDOS", detalle);
    }

    /**
     * JSON ilegible, enum desconocido, parámetro ausente, con el tipo equivocado (un id que no
     * es UUID) o un parámetro obligatorio que falta: 400 DATOS_INVALIDOS.
     */
    @ExceptionHandler({HttpMessageNotReadableException.class, MethodArgumentTypeMismatchException.class,
            MissingServletRequestParameterException.class})
    public ResponseEntity<ErrorRespuesta> peticionIlegible(Exception ex) {
        return respuesta(HttpStatus.BAD_REQUEST, "DATOS_INVALIDOS",
                "El cuerpo o los parámetros de la petición no son válidos.");
    }

    /**
     * La base es la última línea de defensa: si el índice único parcial se adelanta a la
     * comprobación previa (dos altas a la vez del mismo cliente y producto), el 409 es el mismo
     * SOLICITUD_PENDIENTE_DUPLICADA y no un 500.
     */
    @ExceptionHandler(DataIntegrityViolationException.class)
    public ResponseEntity<ErrorRespuesta> integridad(DataIntegrityViolationException ex) {
        if (menciona(ex, UX_PENDIENTE)) {
            SolicitudPendienteDuplicadaException conflicto = new SolicitudPendienteDuplicadaException();
            return respuesta(conflicto.httpStatus(), conflicto.codigo(), conflicto.mensaje());
        }
        return respuesta(HttpStatus.CONFLICT, "DATOS_INVALIDOS",
                "Los datos no respetan una restricción de la base de datos.");
    }

    /** Respaldo del bloqueo optimista: dos asesores aprueban a la vez la misma solicitud. */
    @ExceptionHandler(ObjectOptimisticLockingFailureException.class)
    public ResponseEntity<ErrorRespuesta> version(ObjectOptimisticLockingFailureException ex) {
        VersionDesactualizadaException conflicto = new VersionDesactualizadaException();
        return respuesta(conflicto.httpStatus(), conflicto.codigo(), conflicto.mensaje());
    }

    private static ResponseEntity<ErrorRespuesta> respuesta(HttpStatus estado, String codigo, String mensaje) {
        return ResponseEntity.status(estado).body(new ErrorRespuesta(codigo, mensaje, MDC.get(CorrelationIdFilter.MDC_KEY)));
    }

    private static String describir(FieldError error) {
        return "El campo " + error.getField() + " " + error.getDefaultMessage() + ".";
    }

    private static boolean menciona(Throwable error, String texto) {
        for (Throwable actual = error; actual != null; actual = actual.getCause()) {
            if (actual.getMessage() != null && actual.getMessage().contains(texto)) {
                return true;
            }
        }
        return false;
    }
}
