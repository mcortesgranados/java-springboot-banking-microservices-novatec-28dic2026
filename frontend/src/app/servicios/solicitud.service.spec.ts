import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { PaginaRespuesta } from '../modelos/pagina-respuesta';
import { NuevaSolicitud, Solicitud } from '../modelos/solicitud';
import { SolicitudService } from './solicitud.service';

/** SolicitudService (F11-T2, §13): crear y listar por documento contra `/api/solicitudes`. */
describe('SolicitudService', () => {
  let servicio: SolicitudService;
  let http: HttpTestingController;

  const solicitud: Solicitud = {
    id: '5d6e7f80-1a2b-4c3d-9e4f-5a6b7c8d9e0f',
    documento: '1032456789',
    codigoProducto: 'AHO-01',
    montoInicial: 200000,
    moneda: 'COP',
    estado: 'PENDIENTE',
    motivoRechazo: null,
    producto: {
      codigo: 'AHO-01',
      nombre: 'Cuenta de ahorros digital',
      moneda: 'COP',
      montoMinimo: 50000,
      tasaAnual: 4.25,
      activo: true,
    },
    creadoEn: '2026-12-16T15:05:10Z',
    actualizadoEn: '2026-12-16T15:05:10Z',
  };

  const rechazada: Solicitud = {
    ...solicitud,
    estado: 'RECHAZADA',
    motivoRechazo: 'PRODUCTO_NO_EXISTE',
    producto: null,
  };

  const pagina: PaginaRespuesta<Solicitud> = {
    contenido: [solicitud],
    pagina: 0,
    tamano: 20,
    totalElementos: 1,
    totalPaginas: 1,
  };

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    servicio = TestBed.inject(SolicitudService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('crear hace POST /api/solicitudes con el cuerpo de §5.6 y devuelve la solicitud creada', () => {
    const nueva: NuevaSolicitud = {
      documento: '1032456789',
      codigoProducto: 'AHO-01',
      montoInicial: 200000,
      moneda: 'COP',
    };
    let creada: Solicitud | undefined;
    servicio.crear(nueva).subscribe((respuesta) => (creada = respuesta));

    const peticion = http.expectOne('/api/solicitudes');
    expect(peticion.request.method).toBe('POST');
    expect(peticion.request.body).toEqual(nueva);
    peticion.flush(solicitud, { status: 201, statusText: 'Created' });

    expect(creada).toEqual(solicitud);
  });

  it('crear devuelve también la solicitud que nace RECHAZADA, con su motivo y producto nulo', () => {
    let creada: Solicitud | undefined;
    servicio
      .crear({ documento: '1032456789', codigoProducto: 'AHO-99', montoInicial: 200000, moneda: 'COP' })
      .subscribe((respuesta) => (creada = respuesta));

    http
      .expectOne('/api/solicitudes')
      .flush(rechazada, { status: 201, statusText: 'Created' });

    expect(creada?.estado).toBe('RECHAZADA');
    expect(creada?.motivoRechazo).toBe('PRODUCTO_NO_EXISTE');
    expect(creada?.producto).toBeNull();
  });

  it('listar pide /api/solicitudes con documento, page y size y devuelve el contenido de la página', () => {
    let recibidas: Solicitud[] = [];
    servicio.listar('1032456789').subscribe((solicitudes) => (recibidas = solicitudes));

    const peticion = http.expectOne((req) => req.url === '/api/solicitudes');
    expect(peticion.request.method).toBe('GET');
    expect(peticion.request.params.get('documento')).toBe('1032456789');
    expect(peticion.request.params.get('page')).toBe('0');
    expect(peticion.request.params.get('size')).toBe('20');
    peticion.flush(pagina);

    expect(recibidas).toEqual([solicitud]);
  });

  it('todas las llamadas van contra /api y nunca al puerto de un microservicio', () => {
    servicio.listar('1032456789').subscribe();
    servicio
      .crear({ documento: '1032456789', codigoProducto: 'AHO-01', montoInicial: 1, moneda: 'COP' })
      .subscribe();

    const peticiones = http.match(() => true);
    expect(peticiones.map((peticion) => peticion.request.url)).toEqual([
      '/api/solicitudes',
      '/api/solicitudes',
    ]);
    peticiones[0].flush(pagina);
    peticiones[1].flush(solicitud, { status: 201, statusText: 'Created' });
  });
});
