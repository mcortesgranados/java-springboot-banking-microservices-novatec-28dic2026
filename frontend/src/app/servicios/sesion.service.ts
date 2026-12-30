import { Injectable } from '@angular/core';

/** Clave de `sessionStorage` donde vive el token (§13). */
export const CLAVE_TOKEN = 'token';

/**
 * Sesión mínima de la SPA (§13, PA-11): lee, guarda y borra el token JWT de
 * `sessionStorage` con la clave `token`. En la entrega no hay pantalla de login: el token
 * se pega en la consola o se obtiene del emisor de desarrollo (lo explica el README). Al
 * cerrar la pestaña, `sessionStorage` se vacía solo.
 */
@Injectable({ providedIn: 'root' })
export class SesionService {
  /** Token guardado, o `null` si no hay o está en blanco. */
  token(): string | null {
    const valor = sessionStorage.getItem(CLAVE_TOKEN);
    return valor && valor.trim().length > 0 ? valor.trim() : null;
  }

  /** Guarda el token tal cual, sin recortar el contenido salvo espacios en los extremos. */
  guardarToken(token: string): void {
    sessionStorage.setItem(CLAVE_TOKEN, token.trim());
  }

  /** Olvida el token. */
  cerrarSesion(): void {
    sessionStorage.removeItem(CLAVE_TOKEN);
  }

  /** Hay sesión cuando hay un token no vacío. */
  haySesion(): boolean {
    return this.token() !== null;
  }
}
