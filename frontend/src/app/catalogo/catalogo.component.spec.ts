import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { Router, provideRouter } from '@angular/router';
import { PaginaRespuesta } from '../modelos/pagina-respuesta';
import { Producto } from '../modelos/producto';
import { CatalogoComponent, MENSAJE_ERROR_CATALOGO } from './catalogo.component';

/** CatalogoComponent (F11-T4, §13): carga, filtros, tabla, navegación y avisos de error. */
describe('CatalogoComponent', () => {
  let fixture: ComponentFixture<CatalogoComponent>;
  let componente: CatalogoComponent;
  let http: HttpTestingController;

  function producto(cambios: Partial<Producto>): Producto {
    return {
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
      ...cambios,
    };
  }

  function pagina(contenido: Producto[]): PaginaRespuesta<Producto> {
    return {
      contenido,
      pagina: 0,
      tamano: 20,
      totalElementos: contenido.length,
      totalPaginas: contenido.length > 0 ? 1 : 0,
    };
  }

  function crearComponente(): HTMLElement {
    fixture = TestBed.createComponent(CatalogoComponent);
    componente = fixture.componentInstance;
    fixture.detectChanges(); // dispara ngOnInit -> buscar
    return fixture.nativeElement as HTMLElement;
  }

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [CatalogoComponent],
      providers: [provideHttpClient(), provideHttpClientTesting(), provideRouter([])],
    });
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('en ngOnInit pide /api/productos y pinta la tabla con sus columnas', () => {
    const html = crearComponente();

    const peticion = http.expectOne((req) => req.url === '/api/productos');
    expect(peticion.request.method).toBe('GET');
    expect(peticion.request.params.get('page')).toBe('0');
    expect(peticion.request.params.get('size')).toBe('20');
    peticion.flush(
      pagina([
        producto({}),
        producto({
          id: '11111111-2222-4333-8444-555555555555',
          codigo: 'CDT-01',
          nombre: 'CDT plazo fijo',
          tipo: 'CDT',
          tasaAnual: 8.5,
          montoMinimo: 1000000,
          estado: 'INACTIVO',
        }),
      ]),
    );
    fixture.detectChanges();

    const filas = Array.from(html.querySelectorAll('tbody tr'));
    expect(filas.length).toBe(2);

    const primera = filas[0].textContent ?? '';
    expect(primera).toContain('AHO-01');
    expect(primera).toContain('Cuenta de ahorros digital');
    expect(primera).toContain('Cuenta de ahorros');
    expect(primera).toContain('4.25 %');
    expect(primera).toContain('50,000.00');
    expect(primera).toContain('COP');
    expect(primera).toContain('Activo');

    const segunda = filas[1].textContent ?? '';
    expect(segunda).toContain('CDT-01');
    expect(segunda).toContain('CDT');
    expect(segunda).toContain('8.50 %');
    expect(segunda).toContain('Inactivo');

    const encabezados = Array.from(html.querySelectorAll('thead th')).map((th) => th.textContent?.trim());
    expect(encabezados).toEqual(['Código', 'Nombre', 'Tipo', 'Tasa anual', 'Monto mínimo', 'Moneda', 'Estado', '']);
  });

  it('buscar(filtro) recarga con tipo, estado, tasaMin y tasaMax', () => {
    crearComponente();
    http.expectOne((req) => req.url === '/api/productos').flush(pagina([]));

    componente.buscar({ tipo: 'CDT', estado: 'ACTIVO', tasaMin: 3.5, tasaMax: 8 });

    const peticion = http.expectOne((req) => req.url === '/api/productos');
    expect(peticion.request.params.get('tipo')).toBe('CDT');
    expect(peticion.request.params.get('estado')).toBe('ACTIVO');
    expect(peticion.request.params.get('tasaMin')).toBe('3.5');
    expect(peticion.request.params.get('tasaMax')).toBe('8');
    expect(componente.filtro).toEqual({ tipo: 'CDT', estado: 'ACTIVO', tasaMin: 3.5, tasaMax: 8 });
    peticion.flush(pagina([producto({ codigo: 'CDT-01', tipo: 'CDT' })]));
    fixture.detectChanges();

    expect(fixture.nativeElement.querySelectorAll('tbody tr').length).toBe(1);
  });

  it('sin resultados lo dice en pantalla', () => {
    const html = crearComponente();
    http.expectOne((req) => req.url === '/api/productos').flush(pagina([]));
    fixture.detectChanges();

    expect(html.querySelector('table')).toBeNull();
    expect(html.textContent).toContain('No hay productos para los filtros elegidos.');
  });

  it('al pulsar Nueva solicitud navega a /solicitudes/nueva/:codigo', () => {
    const router = TestBed.inject(Router);
    const navegar = spyOn(router, 'navigate').and.resolveTo(true);
    const html = crearComponente();
    http.expectOne((req) => req.url === '/api/productos').flush(pagina([producto({}), producto({ codigo: 'CDT-01', tipo: 'CDT' })]));
    fixture.detectChanges();

    const botones = Array.from(html.querySelectorAll('tbody button')) as HTMLButtonElement[];
    expect(botones.length).toBe(2);
    botones[1].click();

    expect(navegar).toHaveBeenCalledWith(['/solicitudes/nueva', 'CDT-01']);
  });

  it('un 503 se enseña como aviso con su correlationId y sin tabla', () => {
    const html = crearComponente();

    http.expectOne((req) => req.url === '/api/productos').flush(
      {
        codigo: 'CATALOGO_NO_DISPONIBLE',
        mensaje: 'El catálogo de productos no está disponible. Intente de nuevo en unos minutos.',
        correlationId: 'corr-503-01',
      },
      { status: 503, statusText: 'Service Unavailable' },
    );
    fixture.detectChanges();

    expect(componente.productos).toEqual([]);
    expect(componente.aviso).toContain('El catálogo de productos no está disponible.');
    expect(componente.aviso).toContain('corr-503-01');
    const aviso = html.querySelector('.aviso') as HTMLElement;
    expect(aviso.textContent).toContain('corr-503-01');
    expect(html.querySelector('table')).toBeNull();
  });

  it('un 401 se enseña como aviso con su correlationId', () => {
    const html = crearComponente();

    http.expectOne((req) => req.url === '/api/productos').flush(
      {
        codigo: 'NO_AUTENTICADO',
        mensaje: 'El token es obligatorio o no es válido.',
        correlationId: 'corr-401-01',
      },
      { status: 401, statusText: 'Unauthorized' },
    );
    fixture.detectChanges();

    const aviso = html.querySelector('.aviso') as HTMLElement;
    expect(aviso.textContent).toContain('El token es obligatorio o no es válido.');
    expect(aviso.textContent).toContain('corr-401-01');
  });

  it('sin ErrorRespuesta en el cuerpo usa el mensaje de respaldo y el correlationId de la cabecera', () => {
    crearComponente();

    http.expectOne((req) => req.url === '/api/productos').flush('Fallo', {
      status: 500,
      statusText: 'Server Error',
      headers: { 'X-Correlation-Id': 'corr-cabecera-01' },
    });
    fixture.detectChanges();

    expect(componente.aviso).toContain(MENSAJE_ERROR_CATALOGO);
    expect(componente.aviso).toContain('corr-cabecera-01');
  });
});
