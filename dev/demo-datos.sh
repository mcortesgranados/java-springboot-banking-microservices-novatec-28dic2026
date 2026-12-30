#!/usr/bin/env bash
# dev/demo-datos.sh · datos de demostración para la entrega (F16-T3, RD-06)
#
# Deja el catálogo con un producto de cada tipo y solicitudes en los tres estados,
# todo a través del gateway y con los tokens de dev/tokens.sh (nada de SQL a mano):
#
#   5 productos    DEMO-AHO (ahorros, COP), DEMO-COR (corriente, COP), DEMO-CDT (CDT, USD),
#                  DEMO-TC (tarjeta de credito, COP) y DEMO-CRE (credito de consumo, COP)
#   4 solicitudes  1032456789 DEMO-AHO 100.000 COP  -> PENDIENTE
#                  1032456790 DEMO-COR 500.000 COP  -> APROBADA (la aprueba el ASESOR)
#                  1032456791 DEMO-CDT 100 USD      -> RECHAZADA por MONTO_INSUFICIENTE (el mínimo es 1.000)
#                  1032456790 DEMO-CDT 2.000 USD    -> PENDIENTE
#
# Uso:
#   dev/demo-datos.sh [URL_BASE]
#
# Variables de entorno (todas opcionales):
#   URL_BASE        URL del gateway; el argumento 1 manda sobre esta variable; por defecto http://localhost:8080
#   ENV_FILE        archivo con JWT_SECRET y JWT_ISSUER; por defecto .env y, si no existe, .env.example
#   ESPERA_SALUD_S  segundos máximos de espera a /actuator/health; por defecto 90
#
# Se puede repetir sobre los mismos datos: los productos que ya existan (409) se saltan
# con un aviso y las solicitudes PENDIENTE duplicadas (409 SOLICITUD_PENDIENTE_DUPLICADA)
# también. Ojo: la APROBADA y la RECHAZADA por monto son estados finales, así que una
# segunda pasada crearía otra solicitud igual para esos dos casos; para una demo limpia,
# `docker compose down -v` y volver a subir.
#
# Códigos de salida: 0 todo bien, 1 alguna comprobación falló, 2 no se pudo empezar.
# Requiere bash, curl y openssl (Git Bash en Windows los trae).

set -u -o pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEV="$RAIZ/dev"

URL_BASE="${1:-${URL_BASE:-http://localhost:8080}}"
URL_BASE="${URL_BASE%/}"
ESPERA_SALUD_S="${ESPERA_SALUD_S:-90}"

# --- preflight ---------------------------------------------------------------------------

for herramienta in curl openssl; do
  if ! command -v "$herramienta" >/dev/null 2>&1; then
    echo "Error: no se encontró $herramienta en el PATH." >&2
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

# --- utilidades --------------------------------------------------------------------------

token() { # sub roles
  local t
  if ! t="$(bash "$DEV/tokens.sh" "$1" "$2")"; then
    echo "Error: no se pudo fabricar el token de $1 ($2)." >&2
    exit 2
  fi
  printf '%s' "$t"
}

llamar() { # metodo ruta token [cuerpo_json]
  local metodo="$1" ruta="$2" tok="${3:-}" datos="${4:-}"
  local -a args
  args=(-sS --max-time 30 -o "$TMP/cuerpo" -w '%{http_code}' -X "$metodo" "$URL_BASE$ruta")
  [ -n "$tok" ] && args+=(-H "Authorization: Bearer $tok")
  if [ -n "$datos" ]; then
    args+=(-H 'Content-Type: application/json' --data "$datos")
  fi
  : > "$TMP/cuerpo"
  estado="$(curl "${args[@]}" 2>"$TMP/curl.err")" || estado="000"
  cuerpo="$(cat "$TMP/cuerpo")"
}

campo() { # nombre: valor de un campo de texto del cuerpo JSON
  printf '%s' "$cuerpo" | grep -oE "\"$1\"[[:space:]]*:[[:space:]]*\"[^\"]*\"" | head -n 1 |
    sed -E 's/^[^:]*:[[:space:]]*"([^"]*)".*$/\1/'
}

anotar() { # ok? descripcion detalle
  TOTAL=$((TOTAL + 1))
  if [ "$1" = "0" ]; then
    printf '   [OK]    %-58s %s\n' "$2" "$3"
  else
    FALLOS=$((FALLOS + 1))
    printf '   [FALLO] %-58s %s\n' "$2" "$3"
    [ -n "$cuerpo" ] && printf '           cuerpo: %.300s\n' "$(printf '%s' "$cuerpo" | tr '\r\n' '  ')"
  fi
}

esperar_salud() {
  local intento=0 limite=$((ESPERA_SALUD_S / 2))
  while [ "$intento" -lt "$limite" ]; do
    llamar GET /actuator/health ""
    if [ "$estado" = "200" ] && printf '%s' "$cuerpo" | grep -q '"UP"'; then
      return 0
    fi
    intento=$((intento + 1))
    sleep 2
  done
  return 1
}

# --- 0. gw arriba y tokens ---------------------------------------------------------------

printf '== Datos de demostración (F16-T3) ==\n'
printf 'Gateway: %s\n' "$URL_BASE"
printf 'Entorno: %s\n\n' "$ARCHIVO_ENTORNO"

if ! esperar_salud; then
  echo "Error: el gateway no respondió UP en ${ESPERA_SALUD_S}s. ¿Está levantado el compose?" >&2
  exit 2
fi

TOKEN_ADMIN="$(token usuario-admin ADMINISTRADOR)"
TOKEN_ASESOR="$(token usuario-asesor ASESOR)"
TOKEN_CLI1="$(token 1032456789 CLIENTE)"
TOKEN_CLI2="$(token 1032456790 CLIENTE)"
TOKEN_CLI3="$(token 1032456791 CLIENTE)"

# --- 1. catálogo: un producto de cada tipo ------------------------------------------------

crear_producto() { # codigo nombre tipo descripcion tasa minimo moneda
  local datos
  datos="$(printf '{"codigo":"%s","nombre":"%s","tipo":"%s","descripcion":"%s","tasaAnual":%s,"montoMinimo":%s,"moneda":"%s","estado":"ACTIVO"}' \
    "$1" "$2" "$3" "$4" "$5" "$6" "$7")"
  llamar POST /api/productos "$TOKEN_ADMIN" "$datos"
  if [ "$estado" = "201" ]; then
    anotar 0 "$1 · $2" "$3 · ${5}% · $7 · mínimo $6"
  elif [ "$estado" = "409" ] && printf '%s' "$cuerpo" | grep -q 'CODIGO_DUPLICADO'; then
    TOTAL=$((TOTAL + 1))
    printf '   [--]    %-58s ya existía, se salta\n' "$1 · $2"
  else
    anotar 1 "$1 · $2" "HTTP $estado"
  fi
}

printf 'Catálogo\n'
crear_producto DEMO-AHO "Cuenta de ahorros"      CUENTA_AHORROS   "Cuenta de ahorros para personas naturales" 4.50 50000 COP
crear_producto DEMO-COR "Cuenta corriente"       CUENTA_CORRIENTE "Cuenta corriente empresarial"              1.20 0     COP
crear_producto DEMO-CDT "CDT a 180 dias"         CDT              "Certificado de deposito a termino"          9.25 1000  USD
crear_producto DEMO-TC  "Tarjeta de credito"     TARJETA_CREDITO  "Tarjeta de credito con cupo rotativo"      28.90 0    COP
crear_producto DEMO-CRE "Credito de consumo"     CREDITO_CONSUMO  "Credito de libre inversion"                19.50 1000000 COP

# --- 2. solicitudes en los tres estados ---------------------------------------------------

crear_solicitud() { # token documento codigo monto moneda etiqueta
  local datos
  datos="$(printf '{"documento":"%s","codigoProducto":"%s","montoInicial":%s,"moneda":"%s"}' "$2" "$3" "$4" "$5")"
  llamar POST /api/solicitudes "$1" "$datos"
  if [ "$estado" = "201" ]; then
    local id estado_sol motivo
    id="$(campo id)"
    estado_sol="$(campo estado)"
    motivo="$(campo motivoRechazo)"
    anotar 0 "$2 · $3 · $4 $5" "$estado_sol${motivo:+ ($motivo)}"
    printf '%s' "$id" > "$TMP/ultima_solicitud"
  elif [ "$estado" = "409" ]; then
    TOTAL=$((TOTAL + 1))
    printf '   [--]    %-58s ya tenía una pendiente, se salta\n' "$2 · $3 · $4 $5"
    printf '' > "$TMP/ultima_solicitud"
  else
    anotar 1 "$2 · $3 · $4 $5" "HTTP $estado"
    printf '' > "$TMP/ultima_solicitud"
  fi
}

aprobar() { # id
  llamar POST "/api/solicitudes/$1/aprobacion" "$TOKEN_ASESOR"
  if [ "$estado" = "200" ]; then
    anotar 0 "El asesor aprueba la solicitud de DEMO-COR" "$(campo estado)"
  else
    anotar 1 "El asesor aprueba la solicitud de DEMO-COR" "HTTP $estado"
  fi
}

printf '\nSolicitudes\n'
crear_solicitud "$TOKEN_CLI1" 1032456789 DEMO-AHO 100000 COP "pendiente"
crear_solicitud "$TOKEN_CLI2" 1032456790 DEMO-COR 500000 COP "aprobar"
ID_APROBAR="$(cat "$TMP/ultima_solicitud")"
[ -n "$ID_APROBAR" ] && aprobar "$ID_APROBAR"
crear_solicitud "$TOKEN_CLI3" 1032456791 DEMO-CDT 100    USD "rechazo por monto"
crear_solicitud "$TOKEN_CLI2" 1032456790 DEMO-CDT 2000   USD "pendiente"

# --- 3. resumen calculado contra la API (no sobre lo que creemos haber hecho) -------------

printf '\nResumen (relisto por la API)\n'
PENDIENTES=0
APROBADAS=0
RECHAZADAS=0
for par in "1032456789:$TOKEN_CLI1" "1032456790:$TOKEN_CLI2" "1032456791:$TOKEN_CLI3"; do
  doc="${par%%:*}"
  tk="${par#*:}"
  llamar GET "/api/solicitudes?documento=$doc&page=0&size=100" "$tk"
  if [ "$estado" != "200" ]; then
    anotar 1 "Listar las solicitudes de $doc" "HTTP $estado"
    continue
  fi
  p="$(printf '%s' "$cuerpo" | grep -o '"estado":"PENDIENTE"' | wc -l | tr -d ' ')"
  a="$(printf '%s' "$cuerpo" | grep -o '"estado":"APROBADA"' | wc -l | tr -d ' ')"
  r="$(printf '%s' "$cuerpo" | grep -o '"estado":"RECHAZADA"' | wc -l | tr -d ' ')"
  PENDIENTES=$((PENDIENTES + p))
  APROBADAS=$((APROBADAS + a))
  RECHAZADAS=$((RECHAZADAS + r))
done
printf '   %s PENDIENTE · %s APROBADA · %s RECHAZADA\n' "$PENDIENTES" "$APROBADAS" "$RECHAZADAS"

if [ "$FALLOS" -gt 0 ]; then
  printf '\nRESULTADO: %d comprobaciones, %d fallos.\n' "$TOTAL" "$FALLOS"
  exit 1
fi
printf '\nRESULTADO: %d comprobaciones OK. Los datos quedaron cargados.\n' "$TOTAL"
exit 0
