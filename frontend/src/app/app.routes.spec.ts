import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { RouterTestingHarness } from '@angular/router/testing';
import { routes } from './app.routes';
import { CatalogoComponent } from './catalogo/catalogo.component';
import { SolicitudFormComponent } from './solicitud-form/solicitud-form.component';

/**
 * Rutas de la SPA (F11-T1, §13): catálogo, formulario con código y redirección al catálogo.
 * El catálogo pide su listado al abrirse (F11-T4); aquí se responde con una página vacía.
 */
describe('rutas de la aplicación', () => {
  let harness: RouterTestingHarness;
  let http: HttpTestingController;

  beforeEach(async () => {
    TestBed.configureTestingModule({
      providers: [provideRouter(routes), provideHttpClient(), provideHttpClientTesting()],
    });
    harness = await RouterTestingHarness.create();
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  function responderCatalogoVacio(): void {
    http.match((req) => req.url === '/api/productos').forEach((peticion) =>
      peticion.flush({ contenido: [], pagina: 0, tamano: 20, totalElementos: 0, totalPaginas: 0 }),
    );
  }

  it('abre CatalogoComponent en /catalogo', async () => {
    const componente = await harness.navigateByUrl('/catalogo', CatalogoComponent);
    responderCatalogoVacio();
    expect(componente).toBeInstanceOf(CatalogoComponent);
  });

  it('abre SolicitudFormComponent en /solicitudes/nueva/:codigo', async () => {
    const componente = await harness.navigateByUrl('/solicitudes/nueva/AHO-01', SolicitudFormComponent);
    expect(componente).toBeInstanceOf(SolicitudFormComponent);
  });

  it('redirige la raíz al catálogo', async () => {
    const componente = await harness.navigateByUrl('/', CatalogoComponent);
    responderCatalogoVacio();
    expect(componente).toBeInstanceOf(CatalogoComponent);
  });

  it('redirige una ruta desconocida al catálogo', async () => {
    const componente = await harness.navigateByUrl('/ruta-que-no-existe', CatalogoComponent);
    responderCatalogoVacio();
    expect(componente).toBeInstanceOf(CatalogoComponent);
  });
});
