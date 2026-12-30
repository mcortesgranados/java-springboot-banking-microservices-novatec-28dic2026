import { HttpErrorResponse, HttpHeaders, provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { ActivatedRoute, Router, convertToParamMap } from '@angular/router';
import { Solicitud } from '../modelos/solicitud';
import { SolicitudFormComponent } from './solicitud-form.component';

/**
 * SolicitudFormComponent (F11-T5, SOL-01, RT-07, §13): formulario reactivo, envío,
 * desenlaces PENDIENTE y RECHAZADA, y errores 400, 409 y 503 legibles con correlationId.
 */
describe('SolicitudFormComponent', () => {
  let fixture: ComponentFixture<SolicitudFormComponent>;
  let componente: SolicitudFormComponent;
  let http: HttpTestingController;
  let navegar: jasmine.Spy;

  const pendiente: Solicitud = {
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

  function rechazada(motivo: Solicitud['motivoRechazo']): Solicitud {
    return { ...pendiente, estado: 'RECHAZADA', motivoRechazo: motivo, producto: null };
  }

  function crearComponente(): HTMLElement {
    fixture = TestBed.createComponent(SolicitudFormComponent);
    componente = fixture.componentInstance;
    fixture.detectChanges();
    return fixture.nativeElement as HTMLElement;
  }

  function llenarFormulario(documento = '1032456789', montoInicial = 200000, moneda = 'COP'): void {
    componente.form.setValue({ documento, montoInicial, moneda });
  }

  beforeEach(() => {
    navegar = jasmine.createSpy('navigate').and.resolveTo(true);
    TestBed.configureTestingModule({
      imports: [SolicitudFormComponent],
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
        {
          provide: ActivatedRoute,
          useValue: { snapshot: { paramMap: convertToParamMap({ codigo: 'AHO-01' }) } },
        },
        { provide: Router, useValue: { navigate: navegar } },
      ],
    });
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('toma el código del producto de la ruta y arranca con moneda COP', () => {
    crearComponente();

    expect(componente.codigoProducto).toBe('AHO-01');
    expect(componente.form.value.moneda).toBe('COP');
    expect(componente.enviando).toBeFalse();
  });

  it('enviar() hace POST /api/solicitudes, marca enviando y muestra PENDIENTE', () => {
    const html = crearComponente();
    llenarFormulario();

    componente.enviar();
    expect(componente.enviando).toBeTrue();

    const peticion = http.expectOne('/api/solicitudes');
    expect(peticion.request.method).toBe('POST');
    expect(peticion.request.body).toEqual({
      documento: '1032456789',
      codigoProducto: 'AHO-01',
      montoInicial: 200000,
      moneda: 'COP',
    });

    peticion.flush(pendiente, { status: 201, statusText: 'Created' });
    expect(componente.enviando).toBeFalse();
    expect(componente.resultado?.estado).toBe('PENDIENTE');
    expect(componente.aviso).toBeNull();

    fixture.detectChanges();
    const resultado = html.querySelector('.resultado.pendiente') as HTMLElement;
    expect(resultado.textContent).toContain('PENDIENTE');
    expect(resultado.textContent).toContain(pendiente.id);
    expect(html.querySelector('.aviso')).toBeNull();
  });

  it('no repite el POST mientras enviando está activo', () => {
    crearComponente();
    llenarFormulario();

    componente.enviar();
    componente.enviar();

    const peticiones = http.match('/api/solicitudes');
    expect(peticiones.length).toBe(1);
    peticiones[0].flush(pendiente, { status: 201, statusText: 'Created' });
  });

  it('muestra RECHAZADA con el motivo traducido a texto legible', () => {
    const html = crearComponente();
    llenarFormulario();

    componente.enviar();
    http.expectOne('/api/solicitudes').flush(rechazada('MONTO_INSUFICIENTE'), {
      status: 201,
      statusText: 'Created',
    });
    fixture.detectChanges();

    const resultado = html.querySelector('.resultado.rechazada') as HTMLElement;
    expect(resultado.textContent).toContain('RECHAZADA');
    expect(resultado.textContent).toContain('El monto inicial no alcanza el mínimo del producto.');
    expect(resultado.textContent).toContain('MONTO_INSUFICIENTE');
  });

  it('traduce los cinco motivos de rechazo', () => {
    crearComponente();
    const esperados: Array<[Solicitud['motivoRechazo'], string]> = [
      ['PRODUCTO_NO_EXISTE', 'El producto no existe en el catálogo.'],
      ['PRODUCTO_INACTIVO', 'El producto está inactivo en el catálogo.'],
      ['MONEDA_NO_COINCIDE', 'La moneda de la solicitud no coincide con la del producto.'],
      ['MONTO_INSUFICIENTE', 'El monto inicial no alcanza el mínimo del producto.'],
      ['PRODUCTO_DESACTIVADO', 'El producto se desactivó mientras se procesaba la solicitud.'],
    ];

    for (const [motivo, texto] of esperados) {
      llenarFormulario();
      componente.enviar();
      http.expectOne('/api/solicitudes').flush(rechazada(motivo), { status: 201, statusText: 'Created' });
      fixture.detectChanges();
      expect((fixture.nativeElement as HTMLElement).textContent).toContain(texto);
    }
  });

  it('un 400 se muestra con el mensaje del servidor y su correlationId', () => {
    const html = crearComponente();
    // Formulario válido para el cliente; el 400 lo pone el servidor (mismo mensaje que DatosInvalidosException).
    llenarFormulario('1032456789', 200000);

    componente.enviar();
    http.expectOne('/api/solicitudes').flush(
      {
        codigo: 'DATOS_INVALIDOS',
        mensaje: 'El documento del cliente debe tener de 6 a 20 caracteres alfanuméricos, sin espacios ni símbolos.',
        correlationId: 'corr-400-01',
      },
      { status: 400, statusText: 'Bad Request' },
    );
    fixture.detectChanges();

    expect(componente.resultado).toBeNull();
    expect(componente.aviso).toContain('El documento del cliente debe tener de 6 a 20 caracteres alfanuméricos, sin espacios ni símbolos.');
    expect(componente.aviso).toContain('corr-400-01');
    expect((html.querySelector('.aviso') as HTMLElement).textContent).toContain('corr-400-01');
  });

  it('un 409 (solicitud pendiente duplicada) se muestra con el mensaje y su correlationId', () => {
    const html = crearComponente();
    llenarFormulario();

    componente.enviar();
    http.expectOne('/api/solicitudes').flush(
      {
        codigo: 'SOLICITUD_PENDIENTE_DUPLICADA',
        mensaje: 'El cliente ya tiene una solicitud pendiente para este producto.',
        correlationId: 'corr-409-01',
      },
      { status: 409, statusText: 'Conflict' },
    );
    fixture.detectChanges();

    const aviso = html.querySelector('.aviso') as HTMLElement;
    expect(aviso.textContent).toContain('El cliente ya tiene una solicitud pendiente para este producto.');
    expect(aviso.textContent).toContain('corr-409-01');
  });

  it('un 503 del catálogo se muestra con el mensaje y su correlationId', () => {
    const html = crearComponente();
    llenarFormulario();

    componente.enviar();
    http.expectOne('/api/solicitudes').flush(
      {
        codigo: 'CATALOGO_NO_DISPONIBLE',
        mensaje: 'El catálogo de productos no está disponible. Intente de nuevo en unos minutos.',
        correlationId: 'corr-503-01',
      },
      { status: 503, statusText: 'Service Unavailable' },
    );
    fixture.detectChanges();

    const aviso = html.querySelector('.aviso') as HTMLElement;
    expect(aviso.textContent).toContain('El catálogo de productos no está disponible.');
    expect(aviso.textContent).toContain('corr-503-01');
    expect(componente.enviando).toBeFalse();
  });

  it('manejarError usa textos propios si no hay ErrorRespuesta y toma el correlationId de la cabecera', () => {
    crearComponente();

    const sinCuerpo = new HttpErrorResponse({
      status: 503,
      statusText: 'Service Unavailable',
      error: 'Service Unavailable',
      headers: new HttpHeaders({ 'X-Correlation-Id': 'corr-cabecera-01' }),
    });
    const texto503 = componente.manejarError(sinCuerpo);
    expect(texto503).toContain('El catálogo de productos no está disponible.');
    expect(texto503).toContain('corr-cabecera-01');

    const texto400 = componente.manejarError(new HttpErrorResponse({ status: 400, error: null }));
    expect(texto400).toContain('Los datos de la solicitud no son válidos.');

    const texto409 = componente.manejarError(new HttpErrorResponse({ status: 409, error: null }));
    expect(texto409).toContain('El cliente ya tiene una solicitud pendiente para este producto.');

    const texto500 = componente.manejarError(new HttpErrorResponse({ status: 500, error: null }));
    expect(texto500).toContain('No se pudo enviar la solicitud.');
  });

  it('con el formulario inválido no llama al backend y marca los campos', () => {
    const html = crearComponente();

    componente.enviar();

    http.expectNone('/api/solicitudes');
    expect(componente.enviando).toBeFalse();
    expect(componente.documento.touched).toBeTrue();
    expect(componente.montoInicial.touched).toBeTrue();
    fixture.detectChanges();
    expect(html.querySelectorAll('.error-campo').length).toBe(2);
  });

  it('rechaza un documento con menos de 6 caracteres o con símbolos', () => {
    crearComponente();

    llenarFormulario('10324', 200000);
    expect(componente.documento.invalid).toBeTrue();

    llenarFormulario('10324-6789', 200000);
    expect(componente.documento.invalid).toBeTrue();

    llenarFormulario('1032456789', 200000);
    expect(componente.form.valid).toBeTrue();
  });

  it('el botón Volver al catálogo navega a /catalogo', () => {
    const html = crearComponente();

    const volver = Array.from(html.querySelectorAll('button')).find((boton) =>
      (boton.textContent ?? '').includes('Volver al catálogo'),
    ) as HTMLButtonElement;
    volver.click();

    expect(navegar).toHaveBeenCalledWith(['/catalogo']);
  });
});
