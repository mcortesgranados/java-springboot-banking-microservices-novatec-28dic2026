package com.banca.tecnica.solicitudes.infrastructure.client;

import com.banca.tecnica.solicitudes.domain.exception.CatalogoNoDisponibleException;
import com.banca.tecnica.solicitudes.domain.model.ProductoConsultado;
import com.banca.tecnica.solicitudes.domain.port.out.ProductoCatalogoPort;
import com.banca.tecnica.solicitudes.infrastructure.config.CircuitBreakerFactory;
import com.banca.tecnica.solicitudes.infrastructure.config.ResilienciaConfig;
import io.github.resilience4j.circuitbreaker.CircuitBreaker;
import io.github.resilience4j.retry.Retry;
import io.github.resilience4j.retry.RetryRegistry;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.HttpClientErrorException;
import org.springframework.web.client.RestClient;

import java.time.Duration;
import java.util.function.Supplier;

/**
 * Adaptador de salida del catálogo por REST (COM-01, COM-03; §10.2; F7-T1).
 *
 * <p>{@code obtenerProducto(codigo)} llama a {@code GET /api/productos/{codigo}} con un
 * {@link RestClient} de 2 s de conexión y 2 s de lectura, con dos reintentos y un circuit
 * breaker por fuera ({@code catalogo}). Traducciones:</p>
 * <ul>
 *   <li>200 → {@link ProductoConsultado} con la instantánea del producto.</li>
 *   <li>404 → {@code null} ({@code PRODUCTO_NO_EXISTE}); no es un fallo para el circuito.</li>
 *   <li>5xx, error de conexión o timeout → se reintentan (3 intentos) y, agotados, cuentan
 *       como un fallo del circuito y el fallback lanza {@link CatalogoNoDisponibleException}.</li>
 *   <li>4xx distinto de 404 → {@link CatalogoNoDisponibleException} sin contar como fallo
 *       (hubo respuesta; el circuito no se abre por eso).</li>
 *   <li>circuito abierto → no sale ninguna petición; el fallback lanza
 *       {@link CatalogoNoDisponibleException} (503 CATALOGO_NO_DISPONIBLE).</li>
 * </ul>
 *
 * <p>El fallback no devuelve un producto por defecto: la solicitud no se guarda ni se
 * aprueba cuando el catálogo no responde.</p>
 */
@Component
public class ProductoClienteRest implements ProductoCatalogoPort {

    private static final Logger log = LoggerFactory.getLogger(ProductoClienteRest.class);
    private static final Duration TIEMPO_DE_ESPERA = Duration.ofSeconds(2);
    private static final String RUTA_PRODUCTO = "/api/productos/{codigo}";
    private static final String ESTADO_ACTIVO = "ACTIVO";

    private final RestClient restClient;
    private final CircuitBreakerFactory cbFactory;
    private final RetryRegistry retry;

    /**
     * Constructor que usa Spring. Lleva {@code @Autowired} porque la clase tiene un segundo
     * constructor para las pruebas: sin la anotación Spring no sabe cuál elegir y falla el
     * arranque del contexto («No default constructor found»).
     */
    @Autowired
    public ProductoClienteRest(RestClient.Builder builder,
                               @Value("${productos.catalogo.url}") String urlBase,
                               CorrelationIdInterceptor correlationIdInterceptor,
                               CircuitBreakerFactory cbFactory,
                               RetryRegistry retry) {
        this(builder.clone()
                        .baseUrl(urlBase)
                        .requestFactory(tiempoDeEspera())
                        .requestInterceptor(correlationIdInterceptor)
                        .build(),
                cbFactory, retry);
    }

    /** Constructor de las pruebas: el {@link RestClient} ya viene armado (MockRestServiceServer). */
    ProductoClienteRest(RestClient restClient, CircuitBreakerFactory cbFactory, RetryRegistry retry) {
        this.restClient = restClient;
        this.cbFactory = cbFactory;
        this.retry = retry;
    }

    @Override
    public ProductoConsultado obtenerProducto(String codigo) {
        CircuitBreaker circuitBreaker = cbFactory.create(ResilienciaConfig.INSTANCIA);
        Retry reintentos = retry.retry(ResilienciaConfig.INSTANCIA);
        Supplier<ProductoConsultado> llamada = Retry.decorateSupplier(reintentos, () -> llamar(codigo));
        try {
            return circuitBreaker.executeSupplier(llamada);
        } catch (Exception ex) {
            // CircuitNotPermittedException (circuito abierto) o el fallo agotado tras los
            // reintentos: el fallback de COM-03 convierte cualquier salida en 503.
            return fallback(codigo, ex);
        }
    }

    /** Una llamada lógica: los reintentos van dentro, de modo que la ventana cuenta llamadas. */
    private ProductoConsultado llamar(String codigo) {
        try {
            ProductoResponse respuesta = restClient.get()
                    .uri(RUTA_PRODUCTO, codigo)
                    .retrieve()
                    .body(ProductoResponse.class);
            if (respuesta == null) {
                return null;
            }
            return new ProductoConsultado(
                    codigo,
                    respuesta.nombre(),
                    respuesta.moneda(),
                    respuesta.montoMinimo(),
                    respuesta.tasaAnual(),
                    ESTADO_ACTIVO.equals(respuesta.estado()));
        } catch (HttpClientErrorException.NotFound noExiste) {
            return null;
        } catch (HttpClientErrorException otro4xx) {
            log.warn("El catálogo respondió {} al consultar el producto {}: se trata como no disponible",
                    otro4xx.getStatusCode().value(), codigo);
            throw new CatalogoNoDisponibleException();
        }
    }

    /** COM-03: el catálogo no respondió; se responde 503 y no se toca nada. */
    private ProductoConsultado fallback(String codigo, Throwable ex) {
        log.warn("Catálogo no disponible al consultar el producto {}: {}", codigo, ex.toString());
        throw new CatalogoNoDisponibleException();
    }

    private static SimpleClientHttpRequestFactory tiempoDeEspera() {
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(TIEMPO_DE_ESPERA);
        factory.setReadTimeout(TIEMPO_DE_ESPERA);
        return factory;
    }
}
