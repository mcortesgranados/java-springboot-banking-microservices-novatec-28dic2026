#!/usr/bin/env bash
# dev/humo-compose.sh · prueba de humo del compose (F12-T5, VER-02, RT-06)
#
# Encadena con curl el recorrido completo contra el gateway:
#   1. espera a que /actuator/health responda UP
#   2. crea un producto como ADMINISTRADOR y lo consulta
#   3. crea una solicitud PENDIENTE (cliente 1032456789) y otra RECHAZADA por moneda (cliente 1032456791, USD)
#   4. crea una segunda solicitud PENDIENTE (cliente 1032456790) que queda a la espera del evento
#   5. aprueba como ASESOR la primera PENDIENTE
#   6. desactiva el producto como ADMINISTRADOR (DELETE) y comprueba que queda INACTIVO
#   7. espera a que el evento ProductoDesactivado rechace la PENDIENTE que quedaba con motivo PRODUCTO_DESACTIVADO
#      y comprueba que la APROBADA sigue APROBADA
#
# Uso:
#   dev/humo-compose.sh [URL_BASE]
#
# Variables de entorno (todas opcionales):
#   URL_BASE          URL del gateway; el argumento 1 manda sobre esta variable; por defecto http://localhost:8080
#   ENV_FILE          archivo con JWT_SECRET y JWT_ISSUER; por defecto .env y, si no existe, .env.example
#   CODIGO            codigo del producto de prueba; por defecto HUMO-01
#   ESPERA_SALUD_S    segundos maximos de espera al /actuator/health; por defecto 90
#   ESPERA_EVENTO_S   segundos maximos de espera al evento; por defecto 60
#
# Repetir desde cero (VER-02):
#   docker compose --env-file .env.example down -v
#   docker compose --env-file .env.example up -d --build
#   dev/humo-compose.sh
#
# Codigos de salida: 0 todo bien, 1 alguna comprobacion fallo, 2 no se pudo empezar (faltan herramientas,
# secretos o tokens).
# Requiere bash, curl y openssl (Git Bash en Windows los trae).

set -u -o pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEV="$RAIZ/dev"

URL_BASE="${1:-${URL_BASE:-http://localhost:8080}}"
URL_BASE="${URL_BASE%/}"
CODIGO="${CODIGO:-HUMO-01}"
ESPERA_SALUD_S="${ESPERA_SALUD_S:-90}"
ESPERA_EVENTO_S="${ESPERA_EVENTO_S:-60}"

# --- preflight ---------------------------------------------------------------------------

for herramienta in curl openssl; do
  if ! command -v "$herramienta" >/dev/null 2>&1; then
    echo "Error: no se encontro $herramienta en el PATH." >&2
    exit 2
  fi
done

ARCHIVO_ENTORNO="${ENV_FILE:-}"
if [ -z "$ARCHIVO_ENTORNO" ]; then
  if [ -f "$RAIZ/.env" ]; then
    ARCHIVO_ENTORNO="$RAIZ/.env"
  else
    ARCHIVO_ENTORNO="$RAIZ/.env.example"
  fi
fi
if [ ! -f "$ARCHIVO_ENTORNO" ]; then
  echo "Error: no existe el archivo de entorno $ARCHIVO_ENTORNO (copie .env.example a .env)." >&2
  exit 2
fi
export ENV_FILE="$ARCHIVO_ENTORNO"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

FALLOS=0
TOTAL=0
estado=""
cuerpo=""
cabeceras=""

# --- utilidades --------------------------------------------------------------------------

token() { # sub roles
  local t
  if ! t="$(bash "$DEV/tokens.sh" "$1" "$2")"; then
    echo "Error: no se pudo fabricar el token de $1 ($2)." >&2
    exit 2
  fi
  if [ -z "$t" ]; then
    echo "Error: el token de $1 ($2) salio vacio." >&2
    exit 2
  fi
  printf '%s' "$t"
}

llamar() { # metodo ruta token [cuerpo_json]
  local metodo="$1" ruta="$2" token="${3:-}" datos="${4:-}"
  local -a args
  args=(-sS --max-time 30 -o "$TMP/cuerpo" -D "$TMP/cabeceras" -w '%{http_code}' -X "$metodo" "$URL_BASE$ruta")
  [ -n "$token" ] && args+=(-H "Authorization: Bearer $token")
  if [ -n "$datos" ]; then
    args+=(-H 'Content-Type: application/json' --data "$datos")
  fi
  : > "$TMP/cuerpo"
  : > "$TMP/cabeceras"
  estado="$(curl "${args[@]}" 2>"$TMP/curl.err")" || estado="000"
  cuerpo="$(cat "$TMP/cuerpo")"
  cabeceras="$(cat "$TMP/cabeceras")"
}

tiene() { # texto que debe aparecer tal cual en el cuerpo
  printf '%s' "$cuerpo" | grep -qF -- "$1"
}

campo() { # nombre de un campo de texto del cuerpo JSON
  printf '%s' "$cuerpo" | grep -oE "\"$1\"[[:space:]]*:[[:space:]]*\"[^\"]*\"" | head -n 1 |
    sed -E 's/^[^:]*:[[:space:]]*"([^"]*)".*$/\1/'
}

campo_nulo() { # nombre de un campo cuyo valor debe ser null
  printf '%s' "$cuerpo" | grep -qE "\"$1\"[[:space:]]*:[[:space:]]*null"
}

comprobar() { # descripcion esperado obtenido
  TOTAL=$((TOTAL + 1))
  if [ "$2" = "$3" ]; then
    printf '   [OK]    %s (%s)\n' "$1" "$3"
  else
    FALLOS=$((FALLOS + 1))
    printf '   [FALLO] %s: se esperaba %s y llego %s\n' "$1" "$2" "$3"
    if [ -n "$cuerpo" ]; then
      printf '           cuerpo: %.400s\n' "$(printf '%s' "$cuerpo" | tr '\r\n' '  ')"
    fi
  fi
}

comprobar_verdad() { # descripcion condicion(0/1) detalle
  TOTAL=$((TOTAL + 1))
  if [ "$2" = "0" ]; then
    printf '   [OK]    %s (%s)\n' "$1" "$3"
  else
    FALLOS=$((FALLOS + 1))
    printf '   [FALLO] %s: se esperaba %s\n' "$1" "$3"
    if [ -n "$cuerpo" ]; then
      printf '           cuerpo: %.400s\n' "$(printf '%s' "$cuerpo" | tr '\r\n' '  ')"
    fi
  fi
}

abortar_si_hay_fallos() {
  if [ "$FALLOS" -gt 0 ]; then
    printf '\nRESULTADO: %d comprobaciones, %d fallos. Recorrido interrumpido.\n' "$TOTAL" "$FALLOS"
    exit 1
  fi
}

# --- 0. contexto y tokens ----------------------------------------------------------------

printf '== Prueba de humo del compose (F12-T5) ==\n'
printf 'Gateway:   %s\n' "$URL_BASE"
printf 'Entorno:   %s\n' "$ARCHIVO_ENTORNO"
printf 'Producto:  %s\n\n' "$CODIGO"

TOKEN_ADMIN="$(token usuario-admin ADMINISTRADOR)"
TOKEN_ASESOR="$(token usuario-asesor ASESOR)"
TOKEN_CLIENTE1="$(token 1032456789 CLIENTE)"
TOKEN_CLIENTE2="$(token 1032456790 CLIENTE)"
TOKEN_CLIENTE3="$(token 1032456791 CLIENTE)"

# --- 1. salud del gateway ----------------------------------------------------------------

printf '1. Salud del gateway\n'
inicio="$(date +%s)"
listo=1
while :; do
  llamar GET /actuator/health
  if [ "$estado" = "200" ] && tiene '"status":"UP"'; then
    listo=0
    break
  fi
  if [ "$(( $(date +%s) - inicio ))" -ge "$ESPERA_SALUD_S" ]; then
    break
  fi
  sleep 2
done
comprobar "GET /actuator/health responde 200" "200" "$estado"
comprobar_verdad "GET /actuator/health informa UP" "$listo" '"status":"UP"'
if [ "$listo" = "0" ]; then
  printf '   (salud UP en %s s)\n' "$(( $(date +%s) - inicio ))"
else
  printf '   (espera agotada tras %s s; ultimo error de curl: %s)\n' "$ESPERA_SALUD_S" \
    "$(tr '\r\n' '  ' < "$TMP/curl.err" 2>/dev/null)"
fi
abortar_si_hay_fallos

# --- 2. alta del producto ----------------------------------------------------------------

printf '\n2. Alta de producto como ADMINISTRADOR\n'
CUERPO_PRODUCTO="$(cat <<JSON
{"codigo":"$CODIGO","nombre":"Producto de humo","tipo":"CUENTA_AHORROS","descripcion":"Producto creado por la prueba de humo del compose.","tasaAnual":4.25,"montoMinimo":50000.00,"moneda":"COP","estado":"ACTIVO"}
JSON
)"
llamar POST /api/productos "$TOKEN_ADMIN" "$CUERPO_PRODUCTO"
if [ "$estado" = "409" ]; then
  echo "   El producto $CODIGO ya existe en la base (409 CODIGO_DUPLICADO)."
  echo "   Para repetir desde cero: docker compose down -v  (o use otro CODIGO)."
fi
comprobar "POST /api/productos" "201" "$estado"
comprobar "codigo devuelto" "$CODIGO" "$(campo codigo)"
comprobar "estado devuelto" "ACTIVO" "$(campo estado)"
if printf '%s' "$cabeceras" | grep -qiE "^location:.*/api/productos/$CODIGO"; then loc=0; else loc=1; fi
comprobar_verdad "cabecera Location" "$loc" "/api/productos/$CODIGO"
abortar_si_hay_fallos

# --- 3. consulta del producto ------------------------------------------------------------

printf '\n3. Consulta del producto\n'
llamar GET "/api/productos/$CODIGO" "$TOKEN_ADMIN"
comprobar "GET /api/productos/$CODIGO" "200" "$estado"
comprobar "estado del producto" "ACTIVO" "$(campo estado)"
comprobar "moneda del producto" "COP" "$(campo moneda)"
abortar_si_hay_fallos

# --- 4. solicitud PENDIENTE --------------------------------------------------------------

printf '\n4. Solicitud PENDIENTE (cliente 1032456789, COP)\n'
CUERPO_SOL1="$(cat <<JSON
{"documento":"1032456789","codigoProducto":"$CODIGO","montoInicial":200000.00,"moneda":"COP"}
JSON
)"
llamar POST /api/solicitudes "$TOKEN_CLIENTE1" "$CUERPO_SOL1"
comprobar "POST /api/solicitudes" "201" "$estado"
comprobar "estado de la solicitud" "PENDIENTE" "$(campo estado)"
if campo_nulo motivoRechazo; then nulo=0; else nulo=1; fi
comprobar_verdad "motivoRechazo nulo" "$nulo" "null"
ID_PENDIENTE="$(campo id)"
if [ -n "$ID_PENDIENTE" ]; then idok=0; else idok=1; fi
comprobar_verdad "id de la solicitud" "$idok" "un UUID"
abortar_si_hay_fallos

# --- 5. solicitud RECHAZADA por moneda ---------------------------------------------------

printf '\n5. Solicitud RECHAZADA por moneda (cliente 1032456791, USD sobre producto COP)\n'
CUERPO_SOL3="$(cat <<JSON
{"documento":"1032456791","codigoProducto":"$CODIGO","montoInicial":200000.00,"moneda":"USD"}
JSON
)"
llamar POST /api/solicitudes "$TOKEN_CLIENTE3" "$CUERPO_SOL3"
comprobar "POST /api/solicitudes" "201" "$estado"
comprobar "estado de la solicitud" "RECHAZADA" "$(campo estado)"
comprobar "motivo de rechazo" "MONEDA_NO_COINCIDE" "$(campo motivoRechazo)"
abortar_si_hay_fallos

# --- 6. segunda solicitud PENDIENTE (queda a la espera del evento) -----------------------

printf '\n6. Segunda solicitud PENDIENTE (cliente 1032456790, COP)\n'
CUERPO_SOL2="$(cat <<JSON
{"documento":"1032456790","codigoProducto":"$CODIGO","montoInicial":200000.00,"moneda":"COP"}
JSON
)"
llamar POST /api/solicitudes "$TOKEN_CLIENTE2" "$CUERPO_SOL2"
comprobar "POST /api/solicitudes" "201" "$estado"
comprobar "estado de la solicitud" "PENDIENTE" "$(campo estado)"
ID_PENDIENTE_2="$(campo id)"
if [ -n "$ID_PENDIENTE_2" ]; then idok=0; else idok=1; fi
comprobar_verdad "id de la solicitud" "$idok" "un UUID"
abortar_si_hay_fallos

# --- 7. aprobación como ASESOR -----------------------------------------------------------

printf '\n7. Aprobacion como ASESOR de la primera PENDIENTE\n'
llamar POST "/api/solicitudes/$ID_PENDIENTE/aprobacion" "$TOKEN_ASESOR"
comprobar "POST /api/solicitudes/$ID_PENDIENTE/aprobacion" "200" "$estado"
comprobar "estado de la solicitud" "APROBADA" "$(campo estado)"
if campo_nulo motivoRechazo; then nulo=0; else nulo=1; fi
comprobar_verdad "motivoRechazo nulo" "$nulo" "null"
abortar_si_hay_fallos

# --- 8. desactivación del producto -------------------------------------------------------

printf '\n8. Desactivacion del producto como ADMINISTRADOR\n'
llamar DELETE "/api/productos/$CODIGO" "$TOKEN_ADMIN"
comprobar "DELETE /api/productos/$CODIGO" "204" "$estado"
if [ -z "$cuerpo" ]; then vacio=0; else vacio=1; fi
comprobar_verdad "204 sin cuerpo" "$vacio" "cuerpo vacio"
llamar GET "/api/productos/$CODIGO" "$TOKEN_ADMIN"
comprobar "GET /api/productos/$CODIGO tras el DELETE" "200" "$estado"
comprobar "estado del producto" "INACTIVO" "$(campo estado)"
abortar_si_hay_fallos

# --- 9. evento ProductoDesactivado -------------------------------------------------------

printf '\n9. Evento ProductoDesactivado: la PENDIENTE que queda pasa a RECHAZADA\n'
inicio="$(date +%s)"
sondeos=0
estado_final=""
while :; do
  sondeos=$((sondeos + 1))
  llamar GET "/api/solicitudes/$ID_PENDIENTE_2" "$TOKEN_ASESOR"
  estado_final="$(campo estado)"
  if [ "$estado" = "200" ] && [ "$estado_final" = "RECHAZADA" ]; then
    break
  fi
  if [ "$(( $(date +%s) - inicio ))" -ge "$ESPERA_EVENTO_S" ]; then
    break
  fi
  sleep 2
done
transcurrido="$(( $(date +%s) - inicio ))"
comprobar "GET /api/solicitudes/$ID_PENDIENTE_2" "200" "$estado"
comprobar "estado tras el evento" "RECHAZADA" "$estado_final"
comprobar "motivo de rechazo" "PRODUCTO_DESACTIVADO" "$(campo motivoRechazo)"
printf '   (observado %s s despues del DELETE, %d sondeos)\n' "$transcurrido" "$sondeos"

llamar GET "/api/solicitudes/$ID_PENDIENTE" "$TOKEN_ASESOR"
comprobar "la solicitud APROBADA sigue APROBADA" "APROBADA" "$(campo estado)"
abortar_si_hay_fallos

# --- resumen -----------------------------------------------------------------------------

printf '\nRESULTADO: %d comprobaciones, %d fallos.\n' "$TOTAL" "$FALLOS"
if [ "$FALLOS" -gt 0 ]; then
  echo "HUMO FALLIDO"
  exit 1
fi
echo "HUMO OK: el recorrido completo del compose paso (VER-02)."
