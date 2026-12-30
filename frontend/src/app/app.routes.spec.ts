import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { RouterTestingHarness } from '@angular/router/testing';
import { routes } from './app.routes';
import { CatalogoComponent } from './catalogo/catalogo.component';
import { SolicitudFormComponent } from './solicitud-form/solicitud-form.component';

/** Rutas de la SPA (F11-T1, §13): catálogo, formulario con código y redirección al catálogo. */
describe('rutas de la aplicación', () => {
  let harness: RouterTestingHarness;

  beforeEach(async () => {
    TestBed.configureTestingModule({ providers: [provideRouter(routes)] });
    harness = await RouterTestingHarness.create();
  });

  it('abre CatalogoComponent en /catalogo', async () => {
    const componente = await harness.navigateByUrl('/catalogo', CatalogoComponent);
    expect(componente).toBeInstanceOf(CatalogoComponent);
  });

  it('abre SolicitudFormComponent en /solicitudes/nueva/:codigo', async () => {
    const componente = await harness.navigateByUrl('/solicitudes/nueva/AHO-01', SolicitudFormComponent);
    expect(componente).toBeInstanceOf(SolicitudFormComponent);
  });

  it('redirige la raíz al catálogo', async () => {
    const componente = await harness.navigateByUrl('/', CatalogoComponent);
    expect(componente).toBeInstanceOf(CatalogoComponent);
  });

  it('redirige una ruta desconocida al catálogo', async () => {
    const componente = await harness.navigateByUrl('/ruta-que-no-existe', CatalogoComponent);
    expect(componente).toBeInstanceOf(CatalogoComponent);
  });
});
