import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { authInterceptor, CABECERA_CORRELACION } from './auth.interceptor';
import { SesionService } from './sesion.service';
import { SolicitudService } from './solicitud.service';

/** UUID versión 4, que es lo que devuelve crypto.randomUUID(). */
const UUID_V4 = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

/**
 * authInterceptor (F11-T3, §13): Authorization con el token de la sesión y un
 * X-Correlation-Id nuevo en cada llamada; sin token la petición sale igual.
 */
describe('authInterceptor', () => {
  let http: HttpTestingController;
  let cliente: HttpClient;
  let sesion: SesionService;

  beforeEach(() => {
    sessionStorage.clear();
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(withInterceptors([authInterceptor])),
        provideHttpClientTesting(),
      ],
    });
    http = TestBed.inject(HttpTestingController);
    cliente = TestBed.inject(HttpClient);
    sesion = TestBed.inject(SesionService);
  });

  afterEach(() => {
    http.verify();
    sessionStorage.clear();
  });

  it('con token añade Authorization: Bearer y un X-Correlation-Id UUID', () => {
    sesion.guardarToken('cabecera.carga.firma');
    cliente.get('/api/productos/AHO-01').subscribe();

    const peticion = http.expectOne('/api/productos/AHO-01');
    expect(peticion.request.headers.get('Authorization')).toBe('Bearer cabecera.carga.firma');
    expect(peticion.request.headers.get(CABECERA_CORRELACION)).toMatch(UUID_V4);
    peticion.flush({});
  });

  it('sin token la petición sale igual, sin Authorization y con su X-Correlation-Id', () => {
    cliente.get('/api/productos').subscribe();

    const peticion = http.expectOne('/api/productos');
    expect(peticion.request.headers.has('Authorization')).toBeFalse();
    expect(peticion.request.headers.get(CABECERA_CORRELACION)).toMatch(UUID_V4);
    peticion.flush({});
  });

  it('cada llamada lleva su propio X-Correlation-Id', () => {
    cliente.get('/api/productos').subscribe();
    cliente.get('/api/productos').subscribe();

    const peticiones = http.match('/api/productos');
    expect(peticiones.length).toBe(2);
    const ids = peticiones.map((peticion) => peticion.request.headers.get(CABECERA_CORRELACION));
    expect(ids[0]).toMatch(UUID_V4);
    expect(ids[1]).toMatch(UUID_V4);
    expect(ids[0]).not.toBe(ids[1]);
    peticiones.forEach((peticion) => peticion.flush({}));
  });

  it('las llamadas de los servicios salen con las dos cabeceras', () => {
    sesion.guardarToken('token.de.cliente');
    TestBed.inject(SolicitudService)
      .crear({ documento: '1032456789', codigoProducto: 'AHO-01', montoInicial: 200000, moneda: 'COP' })
      .subscribe();

    const peticion = http.expectOne('/api/solicitudes');
    expect(peticion.request.method).toBe('POST');
    expect(peticion.request.headers.get('Authorization')).toBe('Bearer token.de.cliente');
    expect(peticion.request.headers.get(CABECERA_CORRELACION)).toMatch(UUID_V4);
    peticion.flush({}, { status: 201, statusText: 'Created' });
  });
});
