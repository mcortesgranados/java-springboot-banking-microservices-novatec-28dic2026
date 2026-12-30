package com.banca.tecnica.solicitudes.infrastructure.config;

import io.swagger.v3.oas.models.Components;
import io.swagger.v3.oas.models.OpenAPI;
import io.swagger.v3.oas.models.info.Info;
import io.swagger.v3.oas.models.security.SecurityRequirement;
import io.swagger.v3.oas.models.security.SecurityScheme;
import io.swagger.v3.oas.models.servers.Server;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.util.List;

/**
 * Documento OpenAPI del servicio (PA-08). Además de lo que springdoc deduce de los
 * controladores (anotaciones {@code @Tag}, {@code @Operation} y {@code @ApiResponse}),
 * declara el esquema {@code bearerAuth} (HTTP Bearer, JWT HS256) como requisito global,
 * para que Swagger UI muestre el botón Authorize y permita probar las rutas con el token.
 * El servidor es relativo ("/") para que "Try it out" llame al mismo origen que sirve
 * la página: el 8080 del gateway en la especificación agregada o el puerto del servicio.
 * El gateway agrega este documento en su {@code /swagger-ui.html} (F10-T4) sin quitárselo
 * al servicio, que conserva el suyo en {@code /swagger-ui.html} del 8082.
 */
@Configuration
public class OpenApiConfig {

    /** Nombre del esquema en el documento; el gateway lo hereda al agregar la especificación. */
    public static final String ESQUEMA = "bearerAuth";

    @Bean
    public OpenAPI documentoOpenApi() {
        return new OpenAPI()
                .info(new Info()
                        .title("ms-solicitudes")
                        .description("Solicitudes de crédito: creación, consulta y aprobación (PA-08)")
                        .version("1.0.0"))
                .components(new Components().addSecuritySchemes(ESQUEMA, new SecurityScheme()
                        .type(SecurityScheme.Type.HTTP)
                        .scheme("bearer")
                        .bearerFormat("JWT")))
                .addSecurityItem(new SecurityRequirement().addList(ESQUEMA))
                .servers(List.of(new Server().url("/").description("Relativo al origen de la pagina: el gateway (8080) cuando la especificacion se ve agregada, o este servicio (8082) en su propio Swagger")));
    }
}
