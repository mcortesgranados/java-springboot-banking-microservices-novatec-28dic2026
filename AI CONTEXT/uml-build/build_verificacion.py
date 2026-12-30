# -*- coding: utf-8 -*-
"""Construye docs/verificacion.html · checklist VER-01 a VER-06 con evidencia (F16-T1)."""
import io
import os

import htmlkit as hk
import page

OUT = os.path.join(page.DOC, 'verificacion.html')


def R(*ids):
    return ' '.join(hk.rid(i) for i in ids)


s_como = """
      <section id="como-leer">
        <h2>Cómo leer esta página</h2>
        <p>El PDF cierra con seis comprobaciones antes de enviar (VER-01 a VER-06, en la sección <a href="index.html#verificacion">Lista de verificación</a>). Esta página las repasa una a una: qué pide cada una, con qué comando se demostró, qué salió y dónde verlo. Las seis se pueden repetir en cualquier equipo con Git, Docker, JDK 17, Maven y Node 20.</p>
        <div class="grid-cards">
          <div class="mini"><h4>VER-01</h4><span class="big">Repositorio accesible</span><p>Público en GitHub, rama <code>main</code>; la API responde 200 sin credenciales.</p></div>
          <div class="mini"><h4>VER-02</h4><span class="big">Compose desde cero</span><p><code>docker compose up --build</code> levanta los siete contenedores y la prueba de humo pasa entera.</p></div>
          <div class="mini"><h4>VER-03</h4><span class="big">Pruebas en verde</span><p>182 unitarias (30 + 53 + 57 + 42) y 33 de integración con Testcontainers en <code>mvn verify</code>.</p></div>
          <div class="mini"><h4>VER-04</h4><span class="big">README con los ocho puntos</span><p>RD-01 a RD-08, uno por sección del <code>README.md</code>.</p></div>
          <div class="mini"><h4>VER-05</h4><span class="big">Los tres diagramas</span><p>DIA-01, DIA-02 y DIA-03 como páginas HTML y como SVG sueltos en <code>docs/diagramas/</code>.</p></div>
          <div class="mini"><h4>VER-06</h4><span class="big">Sin secretos versionados</span><p>Solo <code>.env.example</code> con valores de ejemplo; <code>.env</code> está ignorado.</p></div>
        </div>
        <div class="lit">
          <ul>
            <li><strong>Cada punto tiene tres piezas:</strong> la frase literal del PDF, el comando o el enlace que lo demuestra y el resultado observado al ejecutarlo (2026-12-30).</li>
            <li><strong>Los comandos se escriben tal como se lanzaron</strong> en esta máquina (Windows con PowerShell 7, Docker Desktop, JDK 17 y Maven 3.9); en Linux o macOS los mismos comandos sirven cambiando los de PowerShell por sus equivalentes de <code>grep</code> y <code>ls</code>.</li>
            <li><strong>Los números de pruebas y tiempos</strong> son los de la última ejecución registrada en la <a href="plan-implementacion.html#bitacora">bitácora del plan</a>; los detalles de cada fase están en el <a href="plan-implementacion.html">plan de implementación</a>.</li>
          </ul>
        </div>
        <div class="note"><strong>Lo que esta página no afirma:</strong> no se ha ejecutado el compose en un segundo equipo, el pipeline de GitHub Actions todavía no tiene un run verde (ver <a href="#pipeline">el pipeline</a>) y no se pasó un escáner de secretos dedicado. El alcance exacto está en <a href="#limites">Alcance de la verificación</a>.</div>
      </section>
"""

RESUMEN = [
    ('VER-01', 'El repositorio está en GitHub, GitLab o Bitbucket, y el banco tiene acceso.',
     '<span class="yes">cumple</span>',
     'Repositorio público en GitHub; <code>git remote -v</code> y la API responden sin credenciales (200).'),
    ('VER-02', 'Cloné el repositorio desde cero y <code>docker compose up</code> levanta todo siguiendo el README.',
     '<span class="yes">cumple</span>',
     'Siete contenedores sanos desde cero y <code>dev/humo-compose.sh</code> con 30 comprobaciones y salida 0 (tres ciclos en F12-T5).'),
    ('VER-03', 'Las pruebas automáticas pasan.',
     '<span class="yes">cumple</span>',
     '<code>mvn test</code> 30 + 53 + 57, <code>npm test</code> 42, <code>mvn verify</code> +15 y +18 de integración; 0 fallos.'),
    ('VER-04', 'El README tiene los ocho puntos de la sección 3.',
     '<span class="yes">cumple</span>',
     '<code>README.md</code>: RD-01 a RD-08, uno por sección (§1 a §8), cada uno rotulado.'),
    ('VER-05', 'Los tres diagramas están en el repositorio.',
     '<span class="yes">cumple</span>',
     'DIA-01 <a href="arquitectura.html">arquitectura</a>, DIA-02 <a href="modelo-de-datos.html">modelo de datos</a> y DIA-03 <a href="diagrama-de-secuencia.html">secuencia</a>; 26 SVG en <code>docs/diagramas/</code>.'),
    ('VER-06', 'No hay contraseñas ni llaves reales en el código.',
     '<span class="yes">cumple</span>',
     'Solo se versiona <code>.env.example</code> con valores de ejemplo; <code>.env</code> está en <code>.gitignore</code>; los YAML leen variables.'),
]

s_resultado = """
      <section id="resultado">
        <h2>Las seis, de un vistazo</h2>
        <p>La misma lista del PDF con el veredicto y la evidencia en una línea. Debajo hay una sección por punto con el comando completo y lo que devolvió.</p>
        __TBL_RESUMEN__
        <div class="note"><strong>Las seis están cumplidas</strong> y cada una se puede reproducir con los comandos de <a href="#comandos">Los comandos</a>. La única casilla que sigue abierta en el plan no es una de las seis: es el pipeline de <a href="#pipeline">GitHub Actions</a> (PA-10, opcional), pendiente de un run verde por un bloqueo de la cuenta.</div>
      </section>
"""

s_ver01 = """
      <section id="ver-01">
        <h2>VER-01 · El repositorio está en GitHub, GitLab o Bitbucket, y el banco tiene acceso</h2>
        <div class="note"><strong>Lo que pide el PDF:</strong> el repositorio está alojado en un servicio accesible y la persona que evalúa puede leerlo.</div>
        <p>El repositorio está en GitHub, es público y su rama de entrega es <code>main</code>: <a href="https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026">github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026</a>.</p>
        <pre class="sql"><span class="c"># el remoto configurado en el clon</span>
git remote -v
<span class="c"># lectura sin credenciales: la API pública responde 200</span>
curl -s -o /dev/null -w '%{http_code}\\n' https://api.github.com/repos/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026</pre>
        <div class="lit">
          <ul>
            <li><strong><code>git remote -v</code></strong> devuelve el mismo repositorio para <code>fetch</code> y <code>push</code>, en la rama <code>main</code>.</li>
            <li><strong>La API pública respondió <code>200</code></strong> sin <code>Authorization</code> (comprobado el 2026-12-30): no hace falta invitación para leer el código. Es lo que cubre ENT-02 (<em>acceso de lectura al repositorio</em>).</li>
            <li><strong>El historial cuenta el avance:</strong> un commit por tarea o por cierre de fase (ENT-03); el último de esta verificación es el cierre de F0-T4 (<code>5767019</code>).</li>
          </ul>
        </div>
        <p><strong>Dónde verlo:</strong> <a href="https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026">el repositorio en GitHub</a> · <a href="https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026/blob/main/README.md">README.md</a> · esta publicación en <a href="index.html">GitHub Pages</a>.</p>
      </section>
"""

s_ver02 = """
      <section id="ver-02">
        <h2>VER-02 · Cloné el repositorio desde cero y <code>docker compose up</code> levanta todo siguiendo el README</h2>
        <div class="note"><strong>Lo que pide el PDF:</strong> un clon nuevo, los pasos del README y un solo comando que deje el sistema arriba.</div>
        <p>El README §3 da la secuencia exacta: <code>git clone</code>, <code>cp .env.example .env</code>, <code>docker compose up --build -d</code>, <code>docker compose ps</code> y <code>curl http://localhost:8080/actuator/health</code>. El compose declara siete servicios (<code>db-productos</code>, <code>db-solicitudes</code>, <code>kafka</code>, <code>ms-productos</code>, <code>ms-solicitudes</code>, <code>api-gateway</code> y <code>frontend</code>) y tres volúmenes.</p>
        <pre class="sql"><span class="c"># desde un directorio vacío</span>
git clone https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026.git
cd java-springboot-banking-microservices-novatec-28dic2026
cp .env.example .env
docker compose up --build -d
docker compose ps
curl -s http://localhost:8080/actuator/health

<span class="c"># con los contenedores arriba: el recorrido completo por la API (30 comprobaciones)</span>
bash dev/humo-compose.sh</pre>
        <div class="lit">
          <ul>
            <li><strong>Tres ciclos completos desde cero (F12-T5):</strong> <code>docker compose down -v</code> deja 0 contenedores y 0 volúmenes; <code>up -d --build</code> tarda 60, 57 y 79 s y deja los siete contenedores en marcha con los cinco que tienen sonda en <code>healthy</code>.</li>
            <li><strong>La prueba de humo pasó en los tres ciclos:</strong> <code>dev/humo-compose.sh</code> recorre la salud del gateway, el alta de un producto como ADMINISTRADOR, su consulta, una solicitud PENDIENTE, una RECHAZADA por moneda (<code>MONEDA_NO_COINCIDE</code>), una segunda PENDIENTE, la aprobación como ASESOR, el <code>DELETE</code> del producto y la espera a que el evento de Kafka rechace la PENDIENTE con <code>PRODUCTO_DESACTIVADO</code>: 30 comprobaciones y salida 0.</li>
            <li><strong>El topic lo crea la aplicación:</strong> Kafka arranca con la auto-creación apagada y ms-productos declara <code>productos.eventos</code> con un bean <code>NewTopic</code> (una partición, una réplica).</li>
            <li><strong>En esta máquina, el 8080 lo ocupa otro proyecto</strong> (<code>nexsys-marketplace-core-1</code>), así que las pruebas se hicieron con un override temporal (no versionado) que publica el gateway en 18080, como el propio README §3 permite («cambia el puerto publicado»). El <code>docker-compose.yml</code> versionado sigue publicando <code>8080:8080</code>.</li>
            <li><strong>La comprobación final con un clon nuevo</strong> se repite al cerrar la entrega (F16-T5) y su resultado queda en la <a href="plan-implementacion.html#bitacora">bitácora</a>.</li>
          </ul>
        </div>
        <p><strong>Dónde verlo:</strong> <a href="despliegue.html">Despliegue</a> (los siete contenedores y el orden de arranque) · <a href="https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026/blob/main/docker-compose.yml">docker-compose.yml</a> · <a href="https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026/blob/main/dev/humo-compose.sh">dev/humo-compose.sh</a> · README §3.</p>
      </section>
"""

s_ver03 = """
      <section id="ver-03">
        <h2>VER-03 · Las pruebas automáticas pasan</h2>
        <div class="note"><strong>Lo que pide el PDF:</strong> la suite automática del proyecto en verde.</div>
        <p>Hay cuatro suites unitarias y dos de integración. Las unitarias no levantan Spring (JUnit 5, Mockito y AssertJ); las de integración (<code>*IT</code>) usan Testcontainers con PostgreSQL 16 y Kafka reales y corren en la fase <code>verify</code> (failsafe), así que necesitan el daemon de Docker.</p>
        <pre class="sql"><span class="c"># unitarias (sin Docker)</span>
cd ms-productos    &amp;&amp; mvn -o -B test      <span class="c"># 30</span>
cd ../ms-solicitudes &amp;&amp; mvn -o -B test     <span class="c"># 53</span>
cd ../api-gateway  &amp;&amp; mvn -o -B test      <span class="c"># 57</span>
cd ../frontend     &amp;&amp; npm test            <span class="c"># 42 SUCCESS en ChromeHeadless</span>

<span class="c"># integración + cobertura (con Docker)</span>
cd ../ms-productos   &amp;&amp; mvn -B verify     <span class="c"># 30 unitarias + 15 IT + JaCoCo</span>
cd ../ms-solicitudes &amp;&amp; mvn -B verify     <span class="c"># 53 unitarias + 18 IT + JaCoCo</span></pre>
        __TBL_PRUEBAS__
        <div class="lit">
          <ul>
            <li><strong>Las unitarias se repitieron el 2026-12-30</strong> con los comandos de arriba: ms-productos 30, ms-solicitudes 53, api-gateway 57 y frontend 42, todos con 0 fallos.</li>
            <li><strong>Las de integración están enlazadas a <code>verify</code> desde F13-T1:</strong> ms-productos 15 (persistencia 8, caché 3, Kafka 4) y ms-solicitudes 18 (persistencia 14, evento 4). <code>mvn test</code> sigue corriendo solo las unitarias (surefire excluye <code>*IT</code>).</li>
            <li><strong>Cobertura con JaCoCo sin umbral que rompa el build:</strong> ms-productos 89,1 % de líneas, 64,6 % de ramas y 90,6 % de métodos; ms-solicitudes 87,9 %, 62,8 % y 89,5 %. El reporte queda en <code>target/site/jacoco/index.html</code>.</li>
            <li><strong>Una prueba suelta:</strong> <code>mvn -o -B test -Dtest=ProductoJpaAdapterIT</code>.</li>
            <li><strong>En GitHub Actions</strong> las mismas órdenes están escritas en <code>.github/workflows/ci.yml</code>; su estado está en <a href="#pipeline">el pipeline</a>.</li>
          </ul>
        </div>
        <p><strong>Dónde verlo:</strong> README §5 · <a href="plan-implementacion.html#f13">F13 en el plan</a> · <a href="especificacion-implementacion.md">§12 de la especificación</a>.</p>
      </section>
"""

TBL_PRUEBAS = [
    ('<code>ms-productos</code>', '30 unitarias', '15 integración (PostgreSQL 16, Kafka, caché)', '89,1 % líneas · 64,6 % ramas · 90,6 % métodos'),
    ('<code>ms-solicitudes</code>', '53 unitarias', '18 integración (PostgreSQL 16, Kafka)', '87,9 % líneas · 62,8 % ramas · 89,5 % métodos'),
    ('<code>api-gateway</code>', '57 unitarias', '— (rutas, JWT, correlación y documentación con servidores stub)', '—'),
    ('<code>frontend</code>', '42 (Karma + Jasmine, ChromeHeadless)', '—', '—'),
]

s_ver04 = """
      <section id="ver-04">
        <h2>VER-04 · El README tiene los ocho puntos de la sección 3</h2>
        <div class="note"><strong>Lo que pide el PDF:</strong> el README de la raíz cubre los ocho puntos de la sección 3 de la prueba (RD-01 a RD-08).</div>
        <p>El <a href="https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026/blob/main/README.md">README.md</a> abre con los ocho RD numerados y dedica una sección a cada uno, en el mismo orden:</p>
        __TBL_RD__
        <div class="lit">
          <ul>
            <li><strong>El orden del README es el del PDF:</strong> §1 decisiones (RD-01) hasta §8 supuestos y mejoras (RD-08), con los rótulos <code>(RD-0n)</code> en cada título para que se puedan buscar.</li>
            <li><strong>Los ejemplos son ejecutables:</strong> ocho bloques <code>curl</code> en §6 y la colección de Postman (<code>postman/banco-tecnica.postman_collection.json</code>, 26 peticiones) como alternativa.</li>
            <li><strong>La deuda y las mejoras están dichas:</strong> §1.4 y §8.2, enlazadas con §16.2 de la especificación.</li>
          </ul>
        </div>
        <p><strong>Dónde verlo:</strong> <a href="https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026/blob/main/README.md">README.md</a> · <a href="plan-implementacion.html#f15">F15 en el plan</a>.</p>
      </section>
"""

TBL_RD = [
    ('RD-01', 'La solución y las decisiones', '§1', 'Componentes, camino de una solicitud, diez decisiones con la alternativa descartada y la deuda declarada.'),
    ('RD-02', 'Requisitos previos', '§2', 'Docker con Compose v2, puertos 8080 y 4200 libres; JDK, Maven y Node solo fuera de Docker.'),
    ('RD-03', 'Instalación desde el repositorio', '§3', '<code>git clone</code>, <code>cp .env.example .env</code>, <code>docker compose up --build -d</code> y comprobación de salud.'),
    ('RD-04', 'Direcciones, puertos y usuarios de prueba', '§4', 'URLs publicadas, usuarios de prueba con <code>dev/tokens.sh</code> y la matriz de quién puede hacer qué.'),
    ('RD-05', 'Pruebas automáticas', '§5', 'Comandos de test y verify, cobertura, prueba suelta, pipeline y prueba de humo.'),
    ('RD-06', 'Ejemplos de uso de la API', '§6', 'Ocho ejemplos con <code>curl</code>, la colección de Postman y la tabla de errores.'),
    ('RD-07', 'Puntos adicionales implementados', '§7', 'PA-01 a PA-11 con una línea y dónde verlo; PA-10 declarado como no implementado como run verde.'),
    ('RD-08', 'Supuestos, deuda y qué mejoraría', '§8', 'Supuestos, nueve mejoras con más tiempo y enlace a los diagramas de <code>docs/diagramas/</code>.'),
]

s_ver05 = """
      <section id="ver-05">
        <h2>VER-05 · Los tres diagramas están en el repositorio</h2>
        <div class="note"><strong>Lo que pide el PDF:</strong> DIA-01 (arquitectura), DIA-02 (modelo de datos) y DIA-03 (secuencia del flujo de creación) dentro del repositorio.</div>
        <p>Los tres están de dos formas: como página HTML con el SVG en línea (<code>docs/</code>) y como archivo SVG suelto (<code>docs/diagramas/</code>, con su índice en <code>docs/diagramas/README.md</code>).</p>
        <pre class="sql"><span class="c"># cuantos SVG sueltos hay en el repositorio</span>
(Get-ChildItem docs/diagramas -Filter *.svg).Count      <span class="c"># 26</span>
<span class="c"># o, en bash</span>
ls docs/diagramas/*.svg | wc -l</pre>
        __TBL_DIA__
        <div class="lit">
          <ul>
            <li><strong>26 figuras SVG</strong> repartidas por página: arquitectura 3, modelo de datos 3, secuencia 4, estados 3, despliegue 2, casos de uso 5 y clases 6.</li>
            <li><strong>Cada página HTML es autocontenida</strong> (CSS y SVG en línea, sin CDN): se abre con doble clic. Los SVG de <code>docs/diagramas/</code> se pueden ampliar y reutilizar.</li>
            <li><strong>Las cifras y los nombres</strong> de los diagramas son los del código (F16-T2 los cruza contra las páginas y la especificación).</li>
          </ul>
        </div>
        <p><strong>Dónde verlo:</strong> <a href="arquitectura.html">arquitectura.html</a> · <a href="modelo-de-datos.html">modelo-de-datos.html</a> · <a href="diagrama-de-secuencia.html">diagrama-de-secuencia.html</a> · <a href="https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026/tree/main/docs/diagramas">docs/diagramas/</a>.</p>
      </section>
"""

TBL_DIA = [
    ('<strong>DIA-01</strong>', 'Arquitectura', '<a href="arquitectura.html">arquitectura.html</a>', '<code>docs/diagramas/arquitectura.svg</code> (+ <code>arquitectura-2.svg</code>, <code>arquitectura-3.svg</code>)'),
    ('<strong>DIA-02</strong>', 'Modelo de datos', '<a href="modelo-de-datos.html">modelo-de-datos.html</a>', '<code>docs/diagramas/modelo-de-datos.svg</code> (+ <code>modelo-de-datos-2.svg</code>, <code>modelo-de-datos-3.svg</code>)'),
    ('<strong>DIA-03</strong>', 'Secuencia de creación', '<a href="diagrama-de-secuencia.html">diagrama-de-secuencia.html</a>', '<code>docs/diagramas/diagrama-de-secuencia.svg</code> (+ tres figuras más)'),
]

s_ver06 = """
      <section id="ver-06">
        <h2>VER-06 · No hay contraseñas ni llaves reales en el código</h2>
        <div class="note"><strong>Lo que pide el PDF:</strong> el repositorio no lleva credenciales ni llaves reales; lo que se necesita para arrancar entra por el <code>.env</code>, que no se versiona.</div>
        <p>Los tres <code>application.yml</code> leen <code>${POSTGRES_PASSWORD}</code>, <code>${JWT_SECRET}</code> y <code>${JWT_ISSUER}</code>; el compose lee las cuatro variables del <code>.env</code>; <code>dev/tokens.sh</code> toma el secreto del entorno o del archivo de entorno. Lo único versionado es la plantilla <code>.env.example</code>, con valores que dicen «cambia esta clave».</p>
        <pre class="sql"><span class="c"># 1) que archivos .env hay versionados (solo .env.example)</span>
git ls-files | Select-String -Pattern '(^|/)\\.env'
<span class="c"># 2) que .env esta ignorado y por que regla</span>
git check-ignore -v .env
<span class="c"># 3) asignaciones literales de secreto fuera de la documentacion</span>
git grep -n -E '(POSTGRES_PASSWORD|JWT_SECRET)=' -- ':!*.md'</pre>
        <div class="lit">
          <ul>
            <li><strong><code>git ls-files</code> solo lista <code>.env.example</code>.</strong> Ningún <code>.env</code> está versionado; <code>git check-ignore -v .env</code> responde <code>.gitignore:11:.env</code>.</li>
            <li><strong>Las únicas asignaciones literales</strong> están en <code>.env.example</code> (<code>cambia_esta_clave</code> y <code>cambia_esta_clave_de_al_menos_32_caracteres</code>) y en la documentación que lo explica.</li>
            <li><strong>La clave de prueba de los tests</strong> (<code>clave-de-prueba-para-hs256-0123456789abcdef</code>, en <code>ProductoControllerTest</code> y <code>SolicitudControllerTest</code>) es una cadena de test, no un secreto de producción.</li>
            <li><strong>Los <code>application.yml</code></strong> de ms-productos, ms-solicitudes y api-gateway no llevan ninguna contraseña: solo marcadores <code>${...}</code>.</li>
            <li><strong>Límite dicho:</strong> la comprobación es por listado de archivos versionados y búsqueda de asignaciones; no se pasó un escáner de secretos dedicado (como gitleaks) ni hay análisis de dependencias.</li>
          </ul>
        </div>
        <p><strong>Dónde verlo:</strong> <a href="https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026/blob/main/.env.example">.env.example</a> · <a href="https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026/blob/main/.gitignore">.gitignore</a> · README §3 y §4.2 · <a href="plan-implementacion.html#f0">F0-T5</a>.</p>
      </section>
"""

s_comandos = """
      <section id="comandos">
        <h2>Los comandos, de arriba abajo</h2>
        <p>La lista completa para repetir la verificación en un equipo limpio, en el orden del README: clonar, levantar, humo, pruebas y comprobaciones de secretos.</p>
        <pre class="sql"><span class="c"># --- VER-01: repositorio accesible ---</span>
git remote -v
curl -s -o /dev/null -w '%{http_code}\\n' https://api.github.com/repos/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026

<span class="c"># --- VER-02: clonar y levantar (README §3) ---</span>
git clone https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026.git
cd java-springboot-banking-microservices-novatec-28dic2026
cp .env.example .env
docker compose up --build -d
docker compose ps
curl -s http://localhost:8080/actuator/health
bash dev/humo-compose.sh

<span class="c"># --- VER-03: pruebas ---</span>
(cd ms-productos   &amp;&amp; mvn -o -B test)
(cd ms-solicitudes &amp;&amp; mvn -o -B test)
(cd api-gateway    &amp;&amp; mvn -o -B test)
(cd frontend       &amp;&amp; npm ci &amp;&amp; npm test)
(cd ms-productos   &amp;&amp; mvn -B verify)
(cd ms-solicitudes &amp;&amp; mvn -B verify)

<span class="c"># --- VER-05: diagramas ---</span>
ls docs/diagramas/*.svg | wc -l

<span class="c"># --- VER-06: secretos ---</span>
git ls-files | grep -E '(^|/)\\.env$'
git check-ignore -v .env
git grep -n -E '(POSTGRES_PASSWORD|JWT_SECRET)=' -- ':!*.md'

<span class="c"># --- parar y empezar de cero ---</span>
docker compose down -v</pre>
        <div class="lit">
          <ul>
            <li><strong>Si el 8080 o el 4200 están ocupados,</strong> cambia el puerto publicado en <code>docker-compose.yml</code> (por ejemplo <code>18080:8080</code>) y usa esa dirección en <code>dev/humo-compose.sh http://localhost:18080</code> (lo dice el README §3).</li>
            <li><strong>Las pruebas de integración (<code>mvn verify</code>) necesitan Docker</strong> porque usan Testcontainers; <code>mvn test</code> y <code>npm test</code> no.</li>
            <li><strong>El humo se puede repetir sin <code>down -v</code>:</strong> la segunda pasada avisa del 409 <code>CODIGO_DUPLICADO</code> y sale con 1; para un ciclo limpio, <code>down -v</code> primero.</li>
          </ul>
        </div>
      </section>
"""

s_pipeline = """
      <section id="pipeline">
        <h2>El pipeline de GitHub Actions (PA-10, opcional)</h2>
        <p>El workflow <code>.github/workflows/ci.yml</code> está en el repositorio y corre en cada push y pull request: una matriz para <code>ms-productos</code>, <code>ms-solicitudes</code> y <code>api-gateway</code> (<code>mvn -B verify</code>, con el Docker del runner para los Testcontainers, y el reporte de JaCoCo como artefacto) y un trabajo para <code>frontend</code> (<code>npm ci</code> y <code>npm test</code>).</p>
        <div class="lit">
          <ul>
            <li><strong>Lo observado:</strong> los runs #1 (<code>0cd1ad5</code>) y #2 (<code>5391b5e</code>) terminaron en <code>failure</code>; los cuatro jobs (<code>frontend · npm test</code>, <code>ms-productos · mvn -B verify</code>, <code>ms-solicitudes · mvn -B verify</code> y <code>api-gateway · mvn -B verify</code>) fallaron a los pocos segundos, sin pasos ejecutados y sin runner asignado en la respuesta de la API.</li>
            <li><strong>La causa que apunta el README</strong> es el bloqueo de facturación de la cuenta de GitHub: está por confirmar en Settings → Billing and plans. Cuando se resuelva, se relanza (Actions → CI → Re-run jobs) y, si sale verde, la tarea F14-T1 pasa a hecha.</li>
            <li><strong>Mientras tanto, las mismas órdenes pasan en local:</strong> los comandos del workflow son los de <a href="#ver-03">VER-03</a>, ejecutados con JDK 17, Maven 3.9, Node 20 y Docker.</li>
            <li><strong>El pipeline no es una de las seis casillas del PDF:</strong> es PA-10 (punto adicional). Las seis casillas de arriba se verifican sin él.</li>
          </ul>
        </div>
        <p><strong>Dónde verlo:</strong> <a href="https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026/blob/main/.github/workflows/ci.yml">.github/workflows/ci.yml</a> · <a href="https://github.com/mcortesgranados/java-springboot-banking-microservices-novatec-28dic2026/actions">Actions</a> · <a href="plan-implementacion.html#f14">F14 en el plan</a>.</p>
      </section>
"""

TRAZ = [
    ('<strong>VER-01</strong>', 'Repositorio accesible', 'ENT-01 · ENT-02 · ENT-03', 'Repo público en GitHub, rama <code>main</code>', 'sin comando: enlace'),
    ('<strong>VER-02</strong>', 'Compose desde cero', 'RT-06 · ENT-06 · VER-02', 'Siete contenedores sanos; humo con 30 comprobaciones', '<code>docker compose up --build -d</code> + <code>dev/humo-compose.sh</code>'),
    ('<strong>VER-03</strong>', 'Pruebas automáticas', 'RT-04 · PA-09 · PA-10', '182 unitarias y 33 de integración en verde; JaCoCo', '<code>mvn test</code> · <code>mvn verify</code> · <code>npm test</code>'),
    ('<strong>VER-04</strong>', 'README con los ocho puntos', 'RD-01 … RD-08 · ENT-06', '<code>README.md</code> §1 a §8', 'enlace al README'),
    ('<strong>VER-05</strong>', 'Tres diagramas en el repositorio', 'DIA-01 · DIA-02 · DIA-03 · VER-05', '26 SVG en <code>docs/diagramas/</code> y las páginas HTML', '<code>ls docs/diagramas/*.svg</code>'),
    ('<strong>VER-06</strong>', 'Sin contraseñas ni llaves reales', 'ENT-04 · VER-06', 'Solo <code>.env.example</code>; <code>.env</code> ignorado', '<code>git ls-files</code> · <code>git check-ignore -v .env</code>'),
]

s_traz = """
      <section id="trazabilidad">
        <h2>Trazabilidad: de la lista de verificación al requisito</h2>
        <p>Cada casilla del PDF, los requisitos que toca y la evidencia con la que se demostró.</p>
        __TBL_TRAZ__
      </section>
"""

s_limites = """
      <section id="limites">
        <h2>Alcance de la verificación</h2>
        <p>Lo que se comprobó, dónde y con qué límites, para que la respuesta a «¿esto está probado?» sea exacta.</p>
        <div class="steps-n">
          <div class="step-n"><span class="n">1</span><p><strong>Una sola máquina.</strong> Todo se ejecutó en Windows con Docker Desktop, JDK 17, Maven 3.9 y Node 20. El <code>docker compose up --build</code> no se ha probado en un segundo equipo; el README está escrito para que no haga falta nada más que Git y Docker.</p></div>
          <div class="step-n"><span class="n">2</span><p><strong>El puerto 8080 está ocupado por otro proyecto</strong> en esta máquina. Las pruebas del compose usaron un override temporal a 18080; el archivo versionado publica <code>8080:8080</code> y el README §3 dice cómo cambiarlo.</p></div>
          <div class="step-n"><span class="n">3</span><p><strong>El pipeline de GitHub Actions no tiene un run verde</strong> (F14-T1). Los dos primeros terminaron en <code>failure</code> sin pasos ejecutados; la causa que apunta el README es el bloqueo de facturación de la cuenta, por confirmar. Las mismas pruebas pasan en local.</p></div>
          <div class="step-n"><span class="n">4</span><p><strong>Sin escáner de secretos ni de dependencias.</strong> VER-06 se comprobó por listado de archivos versionados y búsqueda de asignaciones literales, no con gitleaks ni con un análisis de vulnerabilidades de dependencias.</p></div>
          <div class="step-n"><span class="n">5</span><p><strong>Las pruebas de integración dependen de Docker</strong> (Testcontainers): sin el daemon, <code>mvn verify</code> falla en <code>integration-test</code>; <code>mvn test</code> y <code>npm test</code> no lo necesitan.</p></div>
          <div class="step-n"><span class="n">6</span><p><strong>«El banco tiene acceso» se verificó como repositorio público:</strong> la API de GitHub responde 200 sin credenciales. Si el repositorio pasara a privado, habría que invitar a la persona que evalúa (ENT-02).</p></div>
        </div>
        <div class="note"><strong>Lo que sigue:</strong> el estado día a día de las tareas está en la <a href="plan-implementacion.html#tablero">bitácora y el tablero del plan</a>; los requisitos, en la <a href="especificacion-implementacion.md">especificación de implementación</a>.</div>
      </section>
"""

sections = [
    s_como,
    s_resultado.replace('__TBL_RESUMEN__', hk.table(
        ['ID', 'Qué pide el PDF', 'Veredicto', 'Evidencia'],
        [[f'<strong style="white-space:nowrap">{a}</strong>', b, c, d] for a, b, c, d in RESUMEN], 'compact')),
    s_ver01,
    s_ver02,
    s_ver03.replace('__TBL_PRUEBAS__', hk.table(
        ['Suite', 'Unitarias', 'Integración (<code>verify</code>)', 'Cobertura (JaCoCo)'],
        [[a, b, c, d] for a, b, c, d in TBL_PRUEBAS], 'compact')),
    s_ver04.replace('__TBL_RD__', hk.table(
        ['Punto', 'Qué pide', 'Sección', 'Qué contiene'],
        [[f'<strong style="white-space:nowrap">{a}</strong>', b, c, d] for a, b, c, d in TBL_RD], 'compact')),
    s_ver05.replace('__TBL_DIA__', hk.table(
        ['Diagrama', 'Qué es', 'Página', 'SVG en <code>docs/diagramas/</code>'],
        [[a, b, c, d] for a, b, c, d in TBL_DIA], 'compact')),
    s_ver06,
    s_comandos,
    s_pipeline,
    s_traz.replace('__TBL_TRAZ__', hk.table(
        ['VER', 'Punto', 'Requisitos', 'Evidencia', 'Cómo se comprueba'],
        [[a, b, c, d, e] for a, b, c, d, e in TRAZ], 'compact')),
    s_limites,
]

rail = [
    ('Empezar', [('#como-leer', 'Cómo leer la verificación'), ('#resultado', 'Las seis, de un vistazo')]),
    ('Checklist', [('#ver-01', 'VER-01 · Repositorio'), ('#ver-02', 'VER-02 · Compose desde cero'),
                   ('#ver-03', 'VER-03 · Pruebas'), ('#ver-04', 'VER-04 · README'),
                   ('#ver-05', 'VER-05 · Diagramas'), ('#ver-06', 'VER-06 · Secretos')]),
    ('Reproducir', [('#comandos', 'Los comandos'), ('#pipeline', 'El pipeline de Actions')]),
    ('Referencia', [('#trazabilidad', 'Trazabilidad'), ('#limites', 'Alcance de la verificación')]),
]

html = page.page(
    slug='verificacion',
    title='Verificación de la entrega · Prueba técnica Líder Técnico Java',
    eyebrow='Cierre · Verificación de la entrega',
    h1='Lista de verificación: seis puntos, seis evidencias',
    lead='La lista de verificación del PDF (VER-01 a VER-06) repasada punto por punto: qué pide cada uno, con qué comando se demostró, qué salió y dónde verlo. Las seis están cumplidas y se pueden repetir en un equipo con Git, Docker, JDK 17, Maven y Node 20.',
    notices=['<strong>Evidencia, no promesas:</strong> cada punto lleva el comando o el enlace que lo demuestra; los resultados son los de la última ejecución registrada en la bitácora del plan.',
             '<strong>La casilla abierta no es una de las seis:</strong> el pipeline de GitHub Actions (PA-10, opcional) sigue pendiente de un run verde por un bloqueo de la cuenta; las mismas órdenes pasan en local.'],
    badges=['VER-01 … VER-06', '6 de 6 con evidencia', '182 unitarias · 33 IT', '26 SVG'],
    rail=rail,
    sections=sections,
    foot='Verificación de la entrega · Prueba técnica Líder Técnico Java · Dec 16, 2026. <a href="index.html">Volver al índice</a> · <a href="casos-de-uso.html">Casos de uso</a> · <a href="diagrama-de-clases.html">Diagrama de clases</a> · <a href="diagrama-de-secuencia.html">Diagrama de secuencia</a> · <a href="diagrama-de-estados.html">Diagrama de estados</a> · <a href="modelo-de-datos.html">Modelo de datos</a> · <a href="arquitectura.html">Arquitectura</a> · <a href="despliegue.html">Despliegue</a> · <a href="plan-implementacion.html">Plan de implementación</a> · <a href="especificacion-implementacion.md">Especificación (.md)</a>.',
    rail_foot='Cierre · Verificación de la entrega<br>6 de 6 con evidencia<br>VER-01 … VER-06',
    extra_links='<a class="back" href="plan-implementacion.html">← Plan</a>',
)

io.open(OUT, 'w', encoding='utf-8').write(html)
print('written', OUT, len(html), 'chars')
