import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { PaginaRespuesta } from '../modelos/pagina-respuesta';
import { Producto } from '../modelos/producto';
import { ProductoService } from './producto.service';

/** ProductoService (F11-T2, §13): solo `/api/productos`, con los filtros de §5.3. */
describe('ProductoService', () => {
  let servicio: ProductoService;
  let http: HttpTestingController;

  const producto: Producto = {
    id: '0b0e1c2d-3e4f-4a5b-8c6d-7e8f9a0b1c2d',
    codigo: 'AHO-01',
    nombre: 'Cuenta de ahorros digital',
    tipo: 'CUENTA_AHORROS',
    descripcion: 'Cuenta sin cuota de manejo.',
    tasaAnual: 4.25,
    montoMinimo: 50000,
    moneda: 'COP',
    estado: 'ACTIVO',
    creadoEn: '2026-12-16T15:05:10Z',
    actualizadoEn: '2026-12-16T15:05:10Z',
    version: 0,
  };

  const pagina: PaginaRespuesta<Producto> = {
    contenido: [producto],
    pagina: 0,
    tamano: 20,
    totalElementos: 1,
    totalPaginas: 1,
  };

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    servicio = TestBed.inject(ProductoService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('listar pide /api/productos con page y size y devuelve el contenido de la página', () => {
    let recibidos: Producto[] = [];
    servicio.listar().subscribe((productos) => (recibidos = productos));

    const peticion = http.expectOne((req) => req.url === '/api/productos');
    expect(peticion.request.method).toBe('GET');
    expect(peticion.request.params.get('page')).toBe('0');
    expect(peticion.request.params.get('size')).toBe('20');
    expect(peticion.request.params.has('tipo')).toBeFalse();
    expect(peticion.request.params.has('estado')).toBeFalse();
    expect(peticion.request.params.has('tasaMin')).toBeFalse();
    expect(peticion.request.params.has('tasaMax')).toBeFalse();
    peticion.flush(pagina);

    expect(recibidos).toEqual([producto]);
  });

  it('listar manda tipo, estado, tasaMin y tasaMax cuando vienen en el filtro', () => {
    servicio.listar({ tipo: 'CDT', estado: 'ACTIVO', tasaMin: 3.5, tasaMax: 8 }).subscribe();

    const peticion = http.expectOne((req) => req.url === '/api/productos');
    expect(peticion.request.params.get('tipo')).toBe('CDT');
    expect(peticion.request.params.get('estado')).toBe('ACTIVO');
    expect(peticion.request.params.get('tasaMin')).toBe('3.5');
    expect(peticion.request.params.get('tasaMax')).toBe('8');
    peticion.flush(pagina);
  });

  it('listar omite los filtros nulos o vacíos', () => {
    servicio.listar({ tipo: null, estado: undefined, tasaMin: null, tasaMax: 10 }).subscribe();

    const peticion = http.expectOne((req) => req.url === '/api/productos');
    expect(peticion.request.params.has('tipo')).toBeFalse();
    expect(peticion.request.params.has('estado')).toBeFalse();
    expect(peticion.request.params.has('tasaMin')).toBeFalse();
    expect(peticion.request.params.get('tasaMax')).toBe('10');
    peticion.flush(pagina);
  });

  it('listar acepta página y tamaño distintos de los de por defecto', () => {
    servicio.listar({ estado: 'ACTIVO' }, 2, 50).subscribe();

    const peticion = http.expectOne((req) => req.url === '/api/productos');
    expect(peticion.request.params.get('page')).toBe('2');
    expect(peticion.request.params.get('size')).toBe('50');
    peticion.flush(pagina);
  });

  it('obtener pide /api/productos/{codigo}', () => {
    let recibido: Producto | undefined;
    servicio.obtener('AHO-01').subscribe((producto) => (recibido = producto));

    const peticion = http.expectOne('/api/productos/AHO-01');
    expect(peticion.request.method).toBe('GET');
    peticion.flush(producto);

    expect(recibido).toEqual(producto);
  });

  it('todas las llamadas van contra /api y nunca al puerto de un microservicio', () => {
    servicio.listar().subscribe();
    servicio.obtener('CDT-01').subscribe();

    const peticiones = http.match(() => true);
    expect(peticiones.map((peticion) => peticion.request.url)).toEqual([
      '/api/productos',
      '/api/productos/CDT-01',
    ]);
    peticiones[0].flush(pagina);
    peticiones[1].flush(producto);
  });
});
