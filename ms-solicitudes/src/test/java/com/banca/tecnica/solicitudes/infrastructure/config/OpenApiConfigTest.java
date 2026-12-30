package com.banca.tecnica.solicitudes.infrastructure.config;

import io.swagger.v3.oas.models.OpenAPI;
import io.swagger.v3.oas.models.security.SecurityScheme;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

/** El documento OpenAPI del servicio (PA-08): esquema bearerAuth, requisito global y servidor relativo. */
class OpenApiConfigTest {

    @Test
    void elDocumentoDeclaraBearerYUnServidorRelativo() {
        OpenAPI documento = new OpenApiConfig().documentoOpenApi();

        SecurityScheme esquema = documento.getComponents().getSecuritySchemes().get("bearerAuth");
        assertThat(esquema).isNotNull();
        assertThat(esquema.getType()).isEqualTo(SecurityScheme.Type.HTTP);
        assertThat(esquema.getScheme()).isEqualTo("bearer");
        assertThat(esquema.getBearerFormat()).isEqualTo("JWT");
        assertThat(documento.getSecurity()).hasSize(1);
        assertThat(documento.getSecurity().get(0)).containsKey("bearerAuth");
        assertThat(documento.getServers()).hasSize(1);
        assertThat(documento.getServers().get(0).getUrl()).isEqualTo("/");
        assertThat(documento.getInfo().getTitle()).isEqualTo("ms-solicitudes");
    }
}
