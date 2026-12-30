import { DecimalPipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { ErrorRespuesta } from '../modelos/error-respuesta';
import { FILTRO_CATALOGO_VACIO, FiltroCatalogo } from '../modelos/filtro-catalogo';
import { EstadoProducto, Producto, TipoProducto } from '../modelos/producto';
import { ProductoService } from '../servicios/producto.service';

/** Texto de respaldo cuando el error no trae el `ErrorRespuesta` de §3.2. */
export const MENSAJE_ERROR_CATALOGO = 'No se pudo consultar el catálogo de productos.';

/**
 * Pantalla del catálogo de productos (F11-T4, PA-11, §13).
 *
 * <p>Mantiene `productos` y `filtro`; al abrirse (`ngOnInit`) carga con
 * {@link ProductoService#listar}; `buscar(filtro)` vuelve a cargar con tipo, estado y rango
 * de tasa; `abrirSolicitud(codigo)` navega a `/solicitudes/nueva/:codigo`. Un 401 o un 503
 * (o cualquier error) se muestran como aviso con el `correlationId` para poder rastrearlo
 * en los logs.</p>
 */
@Component({
  selector: 'app-catalogo',
  imports: [FormsModule, DecimalPipe],
  templateUrl: './catalogo.component.html',
  styleUrl: './catalogo.component.css',
})
export class CatalogoComponent implements OnInit {
  private readonly productoService = inject(ProductoService);
  private readonly router = inject(Router);

  protected readonly tipos: TipoProducto[] = [
    'CUENTA_AHORROS',
    'CUENTA_CORRIENTE',
    'CDT',
    'TARJETA_CREDITO',
    'CREDITO_CONSUMO',
  ];

  protected readonly estados: EstadoProducto[] = ['ACTIVO', 'INACTIVO'];

  protected readonly etiquetaTipo: Record<TipoProducto, string> = {
    CUENTA_AHORROS: 'Cuenta de ahorros',
    CUENTA_CORRIENTE: 'Cuenta corriente',
    CDT: 'CDT',
    TARJETA_CREDITO: 'Tarjeta de crédito',
    CREDITO_CONSUMO: 'Crédito de consumo',
  };

  productos: Producto[] = [];
  filtro: FiltroCatalogo = { ...FILTRO_CATALOGO_VACIO };
  cargando = false;
  /** Aviso de error legible, con el `correlationId` si la respuesta lo trae. */
  aviso: string | null = null;

  ngOnInit(): void {
    this.buscar(this.filtro);
  }

  /** Recarga el catálogo con los criterios dados (tipo, estado, tasa mínima y máxima). */
  buscar(filtro: FiltroCatalogo): void {
    this.filtro = { ...filtro };
    this.cargando = true;
    this.aviso = null;
    this.productoService.listar(this.filtro).subscribe({
      next: (productos) => {
        this.productos = productos;
        this.cargando = false;
      },
      error: (error: HttpErrorResponse) => {
        this.productos = [];
        this.cargando = false;
        this.aviso = this.traducirError(error);
      },
    });
  }

  /** Lleva al formulario de nueva solicitud para el producto elegido. */
  abrirSolicitud(codigo: string): void {
    void this.router.navigate(['/solicitudes/nueva', codigo]);
  }

  protected etiquetaEstado(estado: EstadoProducto): string {
    return estado === 'ACTIVO' ? 'Activo' : 'Inactivo';
  }

  /**
   * Traduce un error HTTP a un mensaje legible (§3.2): usa el `mensaje` del
   * `ErrorRespuesta` si viene y le añade el `correlationId` (o el de la cabecera
   * `X-Correlation-Id` si el cuerpo no traía el suyo).
   */
  private traducirError(error: HttpErrorResponse): string {
    const cuerpo = error.error as ErrorRespuesta | string | null;
    const esObjeto = cuerpo !== null && typeof cuerpo === 'object';
    const mensaje = (esObjeto && cuerpo.mensaje) || MENSAJE_ERROR_CATALOGO;
    const correlacion =
      (esObjeto ? cuerpo.correlationId : null) ??
      error.headers?.get('X-Correlation-Id') ??
      null;
    return correlacion ? `${mensaje} (correlationId: ${correlacion})` : mensaje;
  }
}
