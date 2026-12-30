import { DecimalPipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, inject } from '@angular/core';
import { FormBuilder, FormControl, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { ErrorRespuesta } from '../modelos/error-respuesta';
import { Moneda } from '../modelos/producto';
import { MotivoRechazo, NuevaSolicitud, Solicitud } from '../modelos/solicitud';
import { SolicitudService } from '../servicios/solicitud.service';

/** Mismo patrón que el objeto de valor `DocumentoCliente` del backend: 6 a 20 alfanuméricos. */
export const PATRON_DOCUMENTO = /^[A-Za-z0-9]{6,20}$/;

/** Mensaje de respaldo cuando el error no trae `ErrorRespuesta` utilizable. */
export const MENSAJE_ERROR_ENVIO = 'No se pudo enviar la solicitud. Intente de nuevo.';

/**
 * Pantalla de nueva solicitud para un producto (F11-T5, PA-11, SOL-01, RT-07, §13).
 *
 * <p>`form` es un `FormGroup` reactivo con `documento`, `montoInicial` y `moneda`; el
 * código del producto llega por la ruta `/solicitudes/nueva/:codigo`. `enviar()` marca
 * `enviando`, llama a {@link SolicitudService#crear} y muestra el desenlace del 201: PENDIENTE
 * con su mensaje, o RECHAZADA con el motivo traducido a texto legible. `manejarError(respuesta)`
 * convierte 400, 409 y 503 (y cualquier otro) en un mensaje claro con el `correlationId`
 * para poder rastrearlo en los logs.</p>
 */
@Component({
  selector: 'app-solicitud-form',
  imports: [ReactiveFormsModule, DecimalPipe],
  templateUrl: './solicitud-form.component.html',
  styleUrl: './solicitud-form.component.css',
})
export class SolicitudFormComponent implements OnInit {
  private readonly fb = inject(FormBuilder);
  private readonly solicitudService = inject(SolicitudService);
  private readonly ruta = inject(ActivatedRoute);
  private readonly router = inject(Router);

  /** FormGroup publicado por §13. */
  form: FormGroup;
  /** Producto al que se refiere la solicitud, leído de la ruta. */
  codigoProducto = '';
  /** Verdadero mientras el POST está en vuelo; bloquea el formulario y el botón. */
  enviando = false;
  /** Solicitud creada (PENDIENTE o RECHAZADA) tal como la devolvió el backend. */
  resultado: Solicitud | null = null;
  /** Aviso legible de un error HTTP (400, 409, 503, 401...), con su `correlationId`. */
  aviso: string | null = null;

  protected readonly monedas: Moneda[] = ['COP', 'USD'];

  protected readonly etiquetaMotivo: Record<MotivoRechazo, string> = {
    PRODUCTO_NO_EXISTE: 'El producto no existe en el catálogo.',
    PRODUCTO_INACTIVO: 'El producto está inactivo en el catálogo.',
    MONEDA_NO_COINCIDE: 'La moneda de la solicitud no coincide con la del producto.',
    MONTO_INSUFICIENTE: 'El monto inicial no alcanza el mínimo del producto.',
    PRODUCTO_DESACTIVADO: 'El producto se desactivó mientras se procesaba la solicitud.',
  };

  constructor() {
    this.form = this.fb.group({
      documento: ['', [Validators.required, Validators.pattern(PATRON_DOCUMENTO)]],
      montoInicial: [null as number | null, [Validators.required, Validators.min(0)]],
      moneda: ['COP' as Moneda, [Validators.required]],
    });
  }

  ngOnInit(): void {
    this.codigoProducto = this.ruta.snapshot.paramMap.get('codigo') ?? '';
  }

  get documento(): FormControl {
    return this.form.get('documento') as FormControl;
  }

  get montoInicial(): FormControl {
    return this.form.get('montoInicial') as FormControl;
  }

  /**
   * Envía la solicitud: valida el formulario, marca `enviando`, llama a `SolicitudService.crear`
   * y guarda el resultado (201) o el aviso de error. Un segundo clic mientras `enviando` está
   * activo no repite la petición.
   */
  enviar(): void {
    if (this.enviando) {
      return;
    }
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }
    const valores = this.form.getRawValue() as {
      documento: string;
      montoInicial: number;
      moneda: Moneda;
    };
    const nueva: NuevaSolicitud = {
      documento: String(valores.documento).trim(),
      codigoProducto: this.codigoProducto,
      montoInicial: Number(valores.montoInicial),
      moneda: valores.moneda,
    };
    this.enviando = true;
    this.aviso = null;
    this.resultado = null;
    this.solicitudService.crear(nueva).subscribe({
      next: (solicitud) => {
        this.resultado = solicitud;
        this.enviando = false;
      },
      error: (respuesta: HttpErrorResponse) => {
        this.enviando = false;
        this.aviso = this.manejarError(respuesta);
      },
    });
  }

  /**
   * Traduce un error HTTP del POST a un mensaje legible (RT-07). Para 400, 409 y 503 usa el
   * `mensaje` del `ErrorRespuesta` si viene y, si no, un texto propio por código de estado;
   * siempre añade el `correlationId` (del cuerpo o de la cabecera `X-Correlation-Id`).
   */
  manejarError(respuesta: HttpErrorResponse): string {
    const cuerpo = respuesta.error as ErrorRespuesta | string | null;
    const esObjeto = cuerpo !== null && typeof cuerpo === 'object';
    const delServidor = esObjeto && cuerpo.mensaje ? cuerpo.mensaje : null;

    let mensaje: string;
    switch (respuesta.status) {
      case 400:
        mensaje = delServidor ?? 'Los datos de la solicitud no son válidos. Revise el documento y el monto.';
        break;
      case 409:
        mensaje = delServidor ?? 'El cliente ya tiene una solicitud pendiente para este producto.';
        break;
      case 503:
        mensaje = delServidor ?? 'El catálogo de productos no está disponible. Intente de nuevo en unos minutos.';
        break;
      case 401:
        mensaje = delServidor ?? 'La sesión no tiene un token válido. Péguelo de nuevo para enviar la solicitud.';
        break;
      case 403:
        mensaje = delServidor ?? 'El rol del token no permite crear solicitudes (se necesita CLIENTE).';
        break;
      default:
        mensaje = delServidor ?? MENSAJE_ERROR_ENVIO;
    }

    const correlacion =
      (esObjeto ? cuerpo.correlationId : null) ??
      respuesta.headers?.get('X-Correlation-Id') ??
      null;
    return correlacion ? `${mensaje} (correlationId: ${correlacion})` : mensaje;
  }

  /** Motivo del rechazo en texto legible (cadena vacía si no hay motivo). */
  protected motivoLegible(solicitud: Solicitud): string {
    return solicitud.motivoRechazo ? this.etiquetaMotivo[solicitud.motivoRechazo] : '';
  }

  /** Vuelve al catálogo. */
  volverAlCatalogo(): void {
    void this.router.navigate(['/catalogo']);
  }
}
