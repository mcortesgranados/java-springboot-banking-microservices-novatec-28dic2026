import { Routes } from '@angular/router';
import { CatalogoComponent } from './catalogo/catalogo.component';
import { SolicitudFormComponent } from './solicitud-form/solicitud-form.component';

/**
 * Rutas de la SPA (§13, PA-11): el catálogo, el formulario de solicitud con el código del
 * producto en la ruta y todo lo demás redirigido al catálogo. No hay ruta de login: el
 * token se carga en sessionStorage (F11-T3).
 */
export const routes: Routes = [
  { path: 'catalogo', component: CatalogoComponent },
  { path: 'solicitudes/nueva/:codigo', component: SolicitudFormComponent },
  { path: '', pathMatch: 'full', redirectTo: 'catalogo' },
  { path: '**', redirectTo: 'catalogo' },
];
