package com.banca.tecnica.gateway;

import com.nimbusds.jose.jwk.source.ImmutableSecret;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwsHeader;
import org.springframework.security.oauth2.jwt.JwtClaimsSet;
import org.springframework.security.oauth2.jwt.JwtEncoderParameters;
import org.springframework.security.oauth2.jwt.NimbusJwtEncoder;

import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.List;

/**
 * Tokens HS256 de las pruebas del gateway. El secreto y el emisor son los que las clases de
 * prueba registran en {@code jwt.secret} y {@code jwt.issuer}; los valores raros (vencido,
 * otro emisor, otra firma) se fabrican aqui a proposito.
 */
final class TokensDePrueba {

    static final String SECRETO = "secreto-de-prueba-para-hs256-banco-tecnica-2026";
    static final String EMISOR = "banco-tecnica-pruebas";
    private static final String OTRO_SECRETO = "otro-secreto-de-prueba-para-hs256-distinto-2026";

    private TokensDePrueba() {
    }

    /** Token valido con los roles dados (el {@code sub} es un documento de ejemplo). */
    static String token(String... roles) {
        return firmar(SECRETO, EMISOR, Instant.now().minusSeconds(60), Instant.now().plusSeconds(600), roles);
    }

    /** Token ya vencido: se emitio hace una hora y expiro hace un minuto. */
    static String vencido(String... roles) {
        return firmar(SECRETO, EMISOR, Instant.now().minusSeconds(3600), Instant.now().minusSeconds(60), roles);
    }

    /** Token con la firma correcta pero de otro emisor. */
    static String deOtroEmisor(String... roles) {
        return firmar(SECRETO, "otro-emisor", Instant.now().minusSeconds(60), Instant.now().plusSeconds(600), roles);
    }

    /** Token con el emisor correcto pero firmado con otra clave. */
    static String conOtraFirma(String... roles) {
        return firmar(OTRO_SECRETO, EMISOR, Instant.now().minusSeconds(60), Instant.now().plusSeconds(600), roles);
    }

    private static String firmar(String secreto, String emisor, Instant emision, Instant expira, String... roles) {
        SecretKey clave = new SecretKeySpec(secreto.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
        NimbusJwtEncoder codificador = new NimbusJwtEncoder(new ImmutableSecret<>(clave));
        JwtClaimsSet claims = JwtClaimsSet.builder()
                .issuer(emisor)
                .subject("1032456789")
                .issuedAt(emision)
                .expiresAt(expira)
                .claim("roles", List.of(roles))
                .build();
        return codificador.encode(JwtEncoderParameters.from(JwsHeader.with(MacAlgorithm.HS256).build(), claims))
                .getTokenValue();
    }
}
