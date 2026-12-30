#!/usr/bin/env bash
# dev/tokens.sh · emisor de tokens HS256 de prueba (RD-04, §14.1 de la especificacion)
#
# Uso:
#   dev/tokens.sh <sub> <rol>[,<rol>...]
#
# Ejemplos:
#   dev/tokens.sh usuario-admin ADMINISTRADOR
#   dev/tokens.sh usuario-asesor ASESOR
#   dev/tokens.sh 1032456789 CLIENTE
#
# Escribe el token por la salida estandar y nada mas (se usa dentro de $(...)).
# JWT_SECRET y JWT_ISSUER salen del entorno o del archivo de entorno: ENV_FILE si viene
# definido; si no, .env y, si no existe, .env.example (raiz del repositorio). Es el mismo
# archivo que lee docker compose.
# Vigencia: TOKEN_VIGENCIA_S segundos (600 por defecto).
# Requiere openssl (Git Bash en Windows lo trae).

set -u -o pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

uso() {
  sed -n '2,18p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
}

b64url() {
  openssl base64 -A | tr '+/' '-_' | tr -d '='
}

leer_entorno() {
  local archivo="$1" linea clave valor
  [ -f "$archivo" ] || return 0
  while IFS= read -r linea || [ -n "$linea" ]; do
    case "$linea" in '' | '#'*) continue ;; esac
    clave="${linea%%=*}"
    valor="${linea#*=}"
    valor="${valor%$'\r'}"
    valor="${valor#\"}"
    valor="${valor%\"}"
    case "$clave" in
      JWT_SECRET) [ -z "${JWT_SECRET:-}" ] && JWT_SECRET="$valor" ;;
      JWT_ISSUER) [ -z "${JWT_ISSUER:-}" ] && JWT_ISSUER="$valor" ;;
    esac
  done < "$archivo"
}

if [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ]; then
  uso
  exit 0
fi

if [ "$#" -ne 2 ]; then
  uso >&2
  echo "Error: se esperaban 2 argumentos (sub y roles) y llegaron $#." >&2
  exit 2
fi

if ! command -v openssl >/dev/null 2>&1; then
  echo "Error: no se encontro openssl en el PATH." >&2
  exit 2
fi

SUB="$1"
ROLES_CSV="$2"

ARCHIVO_ENTORNO="${ENV_FILE:-}"
if [ -z "$ARCHIVO_ENTORNO" ]; then
  if [ -f "$RAIZ/.env" ]; then
    ARCHIVO_ENTORNO="$RAIZ/.env"
  else
    ARCHIVO_ENTORNO="$RAIZ/.env.example"
  fi
fi
leer_entorno "$ARCHIVO_ENTORNO"

if [ -z "${JWT_SECRET:-}" ]; then
  echo "Error: falta JWT_SECRET (definalo en el entorno o en $ARCHIVO_ENTORNO)." >&2
  exit 2
fi
if [ -z "${JWT_ISSUER:-}" ]; then
  echo "Error: falta JWT_ISSUER (definalo en el entorno o en $ARCHIVO_ENTORNO)." >&2
  exit 2
fi
if [ "${#JWT_SECRET}" -lt 32 ]; then
  echo "Error: JWT_SECRET tiene ${#JWT_SECRET} caracteres; HS256 exige 32 como minimo." >&2
  exit 2
fi

ROLES_JSON=""
IFS=',' read -r -a roles <<< "$ROLES_CSV"
for rol in "${roles[@]}"; do
  rol="${rol// /}"
  [ -z "$rol" ] && continue
  case "$rol" in
    ADMINISTRADOR | ASESOR | CLIENTE) ;;
    *)
      echo "Error: rol desconocido '$rol'. Validos: ADMINISTRADOR, ASESOR, CLIENTE." >&2
      exit 2
      ;;
  esac
  ROLES_JSON="${ROLES_JSON:+$ROLES_JSON,}\"$rol\""
done
if [ -z "$ROLES_JSON" ]; then
  echo "Error: falta al menos un rol." >&2
  exit 2
fi

AHORA="$(date +%s)"
EXPIRA="$((AHORA + ${TOKEN_VIGENCIA_S:-600}))"

CABECERA="$(printf '{"alg":"HS256","typ":"JWT"}' | b64url)"
CUERPO="$(printf '{"sub":"%s","roles":[%s],"iss":"%s","iat":%s,"exp":%s}' \
  "$SUB" "$ROLES_JSON" "$JWT_ISSUER" "$AHORA" "$EXPIRA" | b64url)"
SIN_FIRMA="$CABECERA.$CUERPO"
FIRMA="$(printf '%s' "$SIN_FIRMA" | openssl dgst -sha256 -hmac "$JWT_SECRET" -binary | b64url)"

printf '%s.%s\n' "$SIN_FIRMA" "$FIRMA"
