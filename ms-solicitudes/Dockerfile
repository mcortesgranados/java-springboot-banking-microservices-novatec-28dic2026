# syntax=docker/dockerfile:1
# ms-solicitudes · imagen multi-etapa (F12-T1, RT-06)
# Etapa 1: compila y empaqueta con Maven 3.9 y JDK 17. Sin pruebas: mvn test corre aparte (RT-04).
FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /build
COPY pom.xml ./
COPY src ./src
RUN mvn -B -ntp -DskipTests package

# Etapa 2: solo el JRE y el jar ejecutable, con usuario no root.
FROM eclipse-temurin:17-jre-alpine
RUN addgroup -S app && adduser -S -G app app
WORKDIR /app
COPY --from=build --chown=app:app /build/target/ms-solicitudes-*.jar /app/app.jar
USER app
EXPOSE 8082
# La imagen se detiene con SIGTERM: exec reemplaza al sh por la JVM y Spring cierra ordenadamente.
ENTRYPOINT ["sh", "-c", "exec java $JAVA_OPTS -jar /app/app.jar"]
