# -*- coding: utf-8 -*-
"""Construye docs/despliegue.html"""
import io
import os

import dep1
import dep2
import htmlkit as hk
import page

OUT = os.path.join(page.DOC, 'despliegue.html')


def R(*ids):
    return ' '.join(hk.rid(i) for i in ids)


s_como = """
      <section id="como-leer">
        <h2>Cómo leer el despliegue</h2>
        <p>Las páginas de <a href="arquitectura.html">arquitectura</a> y de <a href="modelo-de-datos.html">modelo de datos</a> cuentan el sistema por dentro. Esta lo cuenta por fuera: qué corre en el equipo de quien evalúa, con qué imagen, en qué puerto y en qué orden. Son dos figuras: los nodos y sus artefactos, y la secuencia de arranque.</p>
        <div class="grid-cards">
          <div class="mini"><h4>Figura 1</h4><span class="big">Nodos y artefactos</span><p>Un host con Docker, la red del compose, siete contenedores con su imagen o su jar, dos puertos publicados y tres volúmenes.</p></div>
          <div class="mini"><h4>Figura 2</h4><span class="big">Orden de arranque</span><p>Quién espera a quién: los <code>depends_on</code> con su condición y el healthcheck que hay detrás de cada uno.</p></div>
        </div>
        <div class="lit">
          <ul>
            <li><strong>Los nodos son cajas en perspectiva</strong> con el estereotipo <code>«container»</code>: la cara superior y el lateral son solo profundidad. Dentro, en monoespaciada, la imagen, el artefacto y el puerto.</li>
            <li><strong>Los marcos</strong> son el equipo (<code>«device»</code>) y la red del compose (<code>«network»</code>). Lo que queda fuera de la red no es alcanzable desde el host salvo por los puertos publicados.</li>
            <li><strong>Los cilindros grises</strong> son volúmenes de Docker, no tablas: la tabla <code>producto</code> vive dentro de <code>db-productos</code>, que es otro nodo.</li>
            <li><strong>Las flechas de la figura 2 no son llamadas:</strong> son dependencias de arranque del compose. <code>healthy</code> es <code>service_healthy</code>; <code>started</code>, <code>service_started</code>.</li>
          </ul>
        </div>
        <div class="note"><strong>Esta página es un extra.</strong> El PDF pide tres diagramas (DIA-01 arquitectura, DIA-02 modelo de datos, DIA-03 secuencia) y los tres están hechos. La vista física no la pide nadie, pero es la que se juega el RT-06 y el VER-02: si <code>docker compose up --build</code> no levanta los siete contenedores en este orden, lo demás no se evalúa.</div>
      </section>
"""

s_nodos = """
      <section id="nodos">
        <h2>Figura 1 · Nodos y artefactos</h2>
        <p>Siete contenedores en una sola red, un host que solo necesita Git y Docker, y dos puertos abiertos: 4200 para el navegador y 8080 para el gateway. Cada servicio lleva su jar dentro de una imagen JRE; las bases y el broker llevan su volumen.</p>
        __FIG_DP1__
        <div class="lit">
          <ul>
            <li><strong>El host no necesita JDK ni Maven.</strong> Cada imagen se construye en dos etapas: <code>maven:3.9-eclipse-temurin-17</code> compila y <code>eclipse-temurin:17-jre-alpine</code> ejecuta. El frontend compila con <code>node:20-alpine</code> y sirve con <code>nginx:1.27-alpine</code>.</li>
            <li><strong>Solo dos puertos salen al host (PA-05):</strong> <code>4200:80</code> y <code>8080:8080</code>. 8081, 8082, 5432 y 9092 existen dentro de la red del compose y no se publican: desde el equipo no se llega a las bases ni a los servicios.</li>
            <li><strong>El navegador solo conoce <code>localhost:4200</code>:</strong> nginx sirve la SPA y reenvía <code>/api/**</code> a <code>api-gateway:8080</code>. El frontend no sabe en qué puerto vive cada servicio.</li>
            <li><strong>Los tres volúmenes</strong> (<code>pg-productos</code>, <code>pg-solicitudes</code>, <code>kafka-data</code>) hacen que <code>docker compose down</code> no borre los datos; <code>down -v</code> los borra para empezar limpio.</li>
            <li><strong>El topic no se auto-crea:</strong> el broker arranca con <code>KAFKA_AUTO_CREATE_TOPICS_ENABLE=false</code> y <code>productos.eventos</code> lo declara ms-productos con su bean <code>NewTopic</code>.</li>
          </ul>
        </div>
      </section>
"""

s_arranque = """
      <section id="arranque">
        <h2>Figura 2 · Orden de arranque</h2>
        <p><code>docker compose up --build</code> construye las imágenes y levanta en el orden de los <code>depends_on</code>. Lo que se espera no es que el contenedor exista sino que su healthcheck pase, salvo donde la condición es <code>service_started</code>.</p>
        __FIG_DP2__
        <div class="lit">
          <ul>
            <li><strong>Primero los datos y el broker:</strong> las dos bases esperan a <code>pg_isready -U $POSTGRES_USER -d &lt;base&gt;</code> y Kafka a <code>kafka-broker-api-versions.sh --bootstrap-server localhost:9092</code>, cada 10 s con 12 intentos y 15 s de gracia.</li>
            <li><strong>Después los servicios:</strong> ms-productos y ms-solicitudes esperan a su base en <code>healthy</code> y a Kafka en <code>healthy</code>. Al arrancar, Flyway aplica sus migraciones (V1 en productos; V1 y V2 en solicitudes) y ms-productos crea el topic.</li>
            <li><strong>El healthcheck de los servicios</strong> es <code>wget -qO- http://localhost:8081/actuator/health | grep -q '"status":"UP"'</code>, cada 10 s con 12 intentos; el de las bases, cada 5 s con 20 intentos. Son valores del compose y dejan margen para que Flyway termine.</li>
            <li><strong>El gateway espera a los dos servicios en <code>healthy</code></strong> y el frontend espera al gateway en <code>started</code>: nada espera al frontend, que es la última pieza.</li>
            <li><strong>Si un healthcheck no pasa,</strong> lo que depende de él no arranca y el compose lo dice: el fallo se ve en <code>docker compose ps</code>, no en un 503 tres capas más arriba.</li>
          </ul>
        </div>
      </section>
"""

s_contenedores = """
      <section id="contenedores">
        <h2>Los siete contenedores</h2>
        <p>La misma información de la figura 1, con el healthcheck y la dependencia de cada uno. <code>—</code> significa que el compose no declara nada para ese contenedor.</p>
        __TBL_CONT__
        <div class="note"><strong>Sin healthcheck en dos contenedores, a propósito:</strong> nadie espera al gateway ni al frontend; se comprueban desde el navegador y con <code>/actuator/health</code>. Los otros cinco lo llevan porque alguien los espera: las bases con <code>pg_isready</code>, Kafka con <code>kafka-broker-api-versions.sh</code> y los servicios con <code>/actuator/health</code>.</div>
      </section>
"""

s_entorno = """
      <section id="entorno">
        <h2>Variables, puertos y secretos</h2>
        <p>Lo que entra por entorno y lo que se publica. Cuatro variables vienen del <code>.env</code>; el resto lo fija el compose en cada servicio.</p>
        __TBL_ENV__
        <div class="lit">
          <ul>
            <li><strong><code>.env</code> no se versiona; <code>.env.example</code> sí (ENT-04):</strong> <code>POSTGRES_USER</code>, <code>POSTGRES_PASSWORD</code>, <code>JWT_SECRET</code> y <code>JWT_ISSUER</code>, con valores de ejemplo que no sirven en producción.</li>
            <li><strong>El mismo <code>JWT_SECRET</code> y el mismo <code>JWT_ISSUER</code> en los tres módulos:</strong> el gateway y los dos servicios validan firma, vigencia y emisor por su cuenta. Si uno cambia, el otro responde 401.</li>
            <li><strong>HS256 pide una clave de 32 caracteres o más.</strong> El <code>.env.example</code> lo dice en el propio valor; un secreto corto hace fallar la firma.</li>
            <li><strong>Ninguna contraseña vive en el código ni en el YAML versionado (VER-06):</strong> los <code>application.yml</code> leen <code>${POSTGRES_PASSWORD}</code>, <code>${JWT_SECRET}</code> y <code>${JWT_ISSUER}</code>.</li>
          </ul>
        </div>
      </section>
"""

s_traz = """
      <section id="trazabilidad">
        <h2>Trazabilidad: de requisito a contenedor o decisión</h2>
        <p>Los requisitos que hablan de cómo se levanta y se configura la entrega. Los códigos son los del PDF; los nombres de contenedor, imagen y variable son los del compose de la especificación (§14.1).</p>
        __TBL_TRAZ__
      </section>
"""

s_decisiones = """
      <section id="decisiones">
        <h2>Decisiones y límites del despliegue</h2>
        <p>Lo que hay detrás de cada contenedor y de cada healthcheck, en el orden en que lo defendería en la entrevista, y lo que dejé fuera a propósito.</p>
        <div class="steps-n">
          <div class="step-n"><span class="n">1</span><p><strong>Compose y no Kubernetes.</strong> Siete contenedores, un archivo y un comando; el evaluador tiene Git y Docker (ENT-06). Un clúster, manifiestos e ingress serían ruido para una prueba de 48 horas.</p></div>
          <div class="step-n"><span class="n">2</span><p><strong>Imágenes multi-etapa.</strong> El build ocurre dentro de Docker: quien evalúa no instala JDK, Maven ni Node. La imagen final lleva solo el JRE y el jar, y el frontend solo nginx con el <code>dist/</code>.</p></div>
          <div class="step-n"><span class="n">3</span><p><strong>Solo dos puertos publicados (PA-05).</strong> Publicar 8081 o 5432 haría que el gateway y la seguridad de los servicios dejaran de ser la única puerta. En la red interna los servicios se llaman por su nombre de servicio: <code>http://ms-productos:8081</code>.</p></div>
          <div class="step-n"><span class="n">4</span><p><strong>Healthchecks donde alguien espera.</strong> Bases con <code>pg_isready</code>, Kafka con <code>kafka-broker-api-versions.sh</code> y servicios con <code>/actuator/health</code>. Kafka lo lleva porque tarda unos 15 s en aceptar clientes y <code>KafkaAdmin</code> necesita el broker vivo para crear el topic; el gateway y el frontend no llevan healthcheck porque nadie los espera.</p></div>
          <div class="step-n"><span class="n">5</span><p><strong>Kafka en KRaft y de un nodo.</strong> Sin Zookeeper: un contenedor menos que mantener. La auto-creación de topics está apagada a propósito: el topic es explícito (<code>NewTopic</code>) y no aparece por accidente con una configuración rara.</p></div>
          <div class="step-n"><span class="n">6</span><p><strong>Volúmenes nombrados.</strong> Los datos sobreviven a <code>docker compose down</code> y se borran con <code>-v</code>. Es lo que permite repetir la prueba de humo desde cero sin tocar el disco a mano.</p></div>
          <div class="step-n"><span class="n">7</span><p><strong>Secretos por entorno.</strong> <code>.env</code> fuera de Git, <code>.env.example</code> al lado y los <code>application.yml</code> leyendo variables. El <code>JWT_SECRET</code> del ejemplo es de 32 caracteres o más porque HS256 lo exige.</p></div>
          <div class="step-n"><span class="n">8</span><p><strong>Flyway dentro de la aplicación.</strong> No hay contenedor de migración: cada servicio migra su base al arrancar y el healthcheck no pasa hasta que termina. Menos piezas y el orden lo garantiza el propio arranque.</p></div>
          <div class="step-n"><span class="n">9</span><p><strong>Usuarios de prueba con token ya emitido.</strong> En la entrega no hay proveedor de identidad: los tokens son HS256 firmados con <code>JWT_SECRET</code> por un script <code>dev/tokens.sh</code>, y el README trae uno por rol (RD-04).</p></div>
          <div class="step-n"><span class="n">10</span><p><strong>Límites dichos.</strong> Sin réplicas ni balanceo, sin límites de CPU y memoria, sin TLS ni mTLS dentro de la red, sin secretos de Docker ni vault, sin observabilidad más allá de los logs con correlación y <code>/actuator/health</code>. Son mejoras de producción, no huecos del diseño.</p></div>
        </div>
        <div class="note"><strong>Si tuviera que defender una sola cosa,</strong> defendería que el compose sea el contrato: un comando, siete contenedores sanos en un orden explícito y dos puertos. Quien evalúa no necesita leer el código para ver que el sistema arranca.</div>
      </section>
"""

TBL_CONT = [
    ('<code>frontend</code>', 'build ./frontend · node:20-alpine → nginx:1.27-alpine', '<code>4200:80</code>', '—', '—', 'api-gateway (<code>service_started</code>)'),
    ('<code>api-gateway</code>', 'build ./api-gateway', '<code>8080:8080</code>', '—', '—', 'ms-productos y ms-solicitudes (<code>service_healthy</code>)'),
    ('<code>ms-productos</code>', 'build ./ms-productos · maven:3.9-eclipse-temurin-17 → eclipse-temurin:17-jre-alpine', 'interno 8081', '—', '<code>wget</code> a <code>/actuator/health</code> · 10 s · 12 intentos', 'db-productos (<code>healthy</code>), kafka (<code>healthy</code>)'),
    ('<code>ms-solicitudes</code>', 'build ./ms-solicitudes · la misma imagen base', 'interno 8082', '—', '<code>wget</code> a <code>/actuator/health</code> · 10 s · 12 intentos', 'db-solicitudes (<code>healthy</code>), kafka (<code>healthy</code>)'),
    ('<code>db-productos</code>', 'postgres:16-alpine', 'interno 5432', '<code>pg-productos</code>', '<code>pg_isready -U $POSTGRES_USER -d ms_productos</code> · 5 s · 20 intentos', '—'),
    ('<code>db-solicitudes</code>', 'postgres:16-alpine', 'interno 5432', '<code>pg-solicitudes</code>', '<code>pg_isready -U $POSTGRES_USER -d ms_solicitudes</code> · 5 s · 20 intentos', '—'),
    ('<code>kafka</code>', 'apache/kafka · KRaft de un nodo', 'interno 9092', '<code>kafka-data</code>', '<code>kafka-broker-api-versions.sh</code> · 10 s · 12 intentos · 15 s de gracia', '—'),
]

TBL_ENV = [
    ('<code>POSTGRES_USER</code>', 'las dos bases y el datasource de los servicios', '<code>banco_app</code>', 'del <code>.env</code>'),
    ('<code>POSTGRES_PASSWORD</code>', 'las dos bases y el datasource de los servicios', '<code>cambia_esta_clave</code>', 'del <code>.env</code>; no se versiona'),
    ('<code>JWT_SECRET</code>', 'gateway, ms-productos y ms-solicitudes', 'de 32 caracteres o más', 'del <code>.env</code>; el mismo en los tres'),
    ('<code>JWT_ISSUER</code>', 'gateway, ms-productos y ms-solicitudes', '<code>banco-tecnica</code>', 'del <code>.env</code>; el mismo en los tres'),
    ('<code>SPRING_DATASOURCE_URL</code>', 'cada microservicio', '<code>jdbc:postgresql://db-productos:5432/ms_productos</code>', 'fijada en el compose'),
    ('<code>SPRING_KAFKA_BOOTSTRAP_SERVERS</code>', 'los dos microservicios', '<code>kafka:9092</code>', 'fijada en el compose'),
    ('<code>PRODUCTOS_CATALOGO_URL</code>', 'ms-solicitudes', '<code>http://ms-productos:8081</code>', 'fijada en el compose'),
]

TRAZ = [
    ('RT-06', 'docker compose levanta servicios, bases y broker', 'Figura 1 con los siete contenedores y la tabla de contenedores', '1'),
    ('RT-02', 'Una base por microservicio', '<code>db-productos</code> y <code>db-solicitudes</code>, cada una con su volumen', '1'),
    ('RT-03', 'REST entre servicios y eventos', '<code>kafka</code> con su volumen y el topic <code>productos.eventos</code>', '1'),
    ('PA-05', 'API Gateway como entrada única', 'Solo 4200 y 8080 publicados; 8081, 8082, 5432 y 9092 internos', '1'),
    ('PA-11', 'Frontend Angular', '<code>frontend</code>: nginx sirve el <code>dist/</code> y reenvía <code>/api/**</code>', '1'),
    ('ENT-04', 'Sin contraseñas reales; .env.example versionado', 'Nota ENT-04 de la figura 1 y tabla de variables', '1'),
    ('ENT-06', 'Se instala en un equipo limpio solo con el README', 'El host solo necesita Git y Docker; un comando', '1 y 2'),
    ('VER-02', 'Clonar y levantar con docker compose siguiendo el README', 'Figura 2: el orden de arranque y sus condiciones', '2'),
    ('VER-06', 'Sin contraseñas ni llaves reales', 'Cuatro variables del <code>.env</code>; ninguna en el YAML versionado', 'tabla de variables'),
    ('PA-08', 'Documentación OpenAPI', '<code>/swagger-ui.html</code> en cada servicio y la especificación agregada en el gateway', 'tabla de contenedores'),
]

sections = [
    s_como,
    s_nodos.replace('__FIG_DP1__', hk.uml(dep1.build(), '<b>Diagrama 1.</b> El equipo con Docker, la red del compose y los siete contenedores: entrada (frontend y gateway), servicios y datos. Los cilindros grises son los volúmenes; las notas de la derecha, lo que no se publica y lo que entra por entorno.', 'RT-06 · PA-05 · VER-02')),
    s_arranque.replace('__FIG_DP2__', hk.uml(dep2.build(), '<b>Diagrama 2.</b> De izquierda a derecha: datos y broker, servicios que migran y se declaran sanos, gateway y frontend. Cada flecha es un <code>depends_on</code> con su condición.', 'RT-06 · VER-02')),
    s_contenedores.replace('__TBL_CONT__', hk.table(['Contenedor', 'Imagen o build', 'Puerto', 'Volumen', 'Healthcheck', 'Depende de'], [[a, b, c, d, e, f] for a, b, c, d, e, f in TBL_CONT], 'compact')),
    s_entorno.replace('__TBL_ENV__', hk.table(['Variable', 'Quién la lee', 'Valor de ejemplo', 'Origen'], [[a, b, c, d] for a, b, c, d in TBL_ENV], 'compact')),
    s_traz.replace('__TBL_TRAZ__', hk.table(['Requisito', 'Qué exige', 'Dónde se cumple', 'Figura'], [[f'<strong>{a}</strong>', b, c, d] for a, b, c, d in TRAZ], 'compact')),
    s_decisiones,
]

rail = [
    ('Empezar', [('#como-leer', 'Cómo leer el despliegue')]),
    ('Despliegue', [('#nodos', '1 · Nodos y artefactos'), ('#arranque', '2 · Orden de arranque'), ('#contenedores', 'Los siete contenedores'), ('#entorno', 'Variables y secretos')]),
    ('Referencia', [('#trazabilidad', 'Trazabilidad'), ('#decisiones', 'Decisiones y límites')]),
]

html = page.page(
    slug='despliegue',
    title='Despliegue · Prueba técnica Líder Técnico Java',
    eyebrow='Análisis y diseño · UML · Despliegue',
    h1='Despliegue: siete contenedores, dos puertos y un solo comando',
    lead='La vista física del sistema: qué corre en el equipo de quien evalúa, con qué imagen, en qué puerto y en qué orden. Es lo que se juega el RT-06 y el VER-02: quien clona el repositorio solo necesita Git y Docker, y un <code>docker compose up --build</code> que deje los siete contenedores sanos.',
    notices=['<strong>Vista física, no lógica:</strong> quién habla con quién está en <a href="arquitectura.html">arquitectura</a>; aquí se ve dónde corre cada pieza y qué se publica al host.',
             'Los diagramas están en SVG dentro de la página: se pueden ampliar y exportar sin perder calidad.'],
    badges=['7 contenedores', '2 puertos publicados', '3 volúmenes', 'RT-06 · VER-02'],
    rail=rail,
    sections=sections,
    foot='Despliegue · Prueba técnica Líder Técnico Java · Dec 16, 2026. <a href="index.html">Volver al índice</a> · <a href="casos-de-uso.html">Casos de uso</a> · <a href="diagrama-de-clases.html">Diagrama de clases</a> · <a href="diagrama-de-secuencia.html">Diagrama de secuencia</a> · <a href="diagrama-de-estados.html">Diagrama de estados</a> · <a href="modelo-de-datos.html">Modelo de datos</a> · <a href="arquitectura.html">Arquitectura</a> · <a href="especificacion-implementacion.md">Especificación (.md)</a> · <a href="plan-implementacion.html">Plan de implementación</a>.',
    rail_foot='Análisis y diseño · Despliegue<br>7 contenedores · 2 puertos<br>RT-06 · VER-02 · ENT-06',
    extra_links='<a class="back" href="arquitectura.html">← Arquitectura</a>',
)

io.open(OUT, 'w', encoding='utf-8').write(html)
print('written', OUT, len(html), 'chars')
