# frontend · SPA Angular (PA-11)

Catálogo de productos, formulario de solicitud y el interceptor que pone el token y la
correlación en cada llamada. Angular 20 (LTS) con componentes standalone; el detalle de
pantallas, modelos y contratos está en `docs/especificacion-implementacion.md` §13.

## Comandos

```bash
npm install          # dependencias
npm start            # ng serve en http://localhost:4200 (proxy /api -> http://localhost:8080)
npm run build        # bundle de producción en dist/frontend
npm test             # Karma + Jasmine en ChromeHeadless (una pasada)
npm run test:watch   # Karma en modo vigilancia
```

En desarrollo, `proxy.conf.json` reenvía `/api` al gateway del 8080; la SPA nunca conoce
los puertos de los microservicios. En el contenedor (F12) no hay proxy: nginx sirve la SPA
y reenvía `/api` al gateway.

`npm test` usa `ChromeHeadless`; si Chrome no está en la ruta habitual, exporta `CHROME_BIN`
antes de lanzarlo.

## Estructura

```
src/app/
├── app.ts · app.html · app.css   raíz: cabecera y <router-outlet />
├── app.config.ts                 providers de la aplicación
├── app.routes.ts                 /catalogo, /solicitudes/nueva/:codigo, resto -> /catalogo
├── catalogo/                     CatalogoComponent
├── solicitud-form/               SolicitudFormComponent
├── modelos/                      Producto, Solicitud, FiltroCatalogo, PaginaRespuesta, ErrorRespuesta
└── servicios/                    ProductoService, SolicitudService, SesionService, authInterceptor
proxy.conf.json                   /api -> http://localhost:8080 (solo ng serve)
```

## Sesión

No hay pantalla de login: el token JWT se guarda en `sessionStorage` con la clave `token`
(`SesionService`) y `authInterceptor` lo manda como `Authorization: Bearer <token>` en cada
llamada, junto con un `X-Correlation-Id` nuevo. Para probar a mano en la consola del
navegador:

```js
sessionStorage.setItem('token', '<jwt>'); location.reload();
```
