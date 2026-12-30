import { TestBed } from '@angular/core/testing';
import { CLAVE_TOKEN, SesionService } from './sesion.service';

/** SesionService (F11-T3, §13): el token vive en sessionStorage con la clave `token`. */
describe('SesionService', () => {
  let sesion: SesionService;

  beforeEach(() => {
    sessionStorage.clear();
    TestBed.configureTestingModule({});
    sesion = TestBed.inject(SesionService);
  });

  afterEach(() => sessionStorage.clear());

  it('sin token no hay sesión', () => {
    expect(sesion.token()).toBeNull();
    expect(sesion.haySesion()).toBeFalse();
  });

  it('guardarToken lo deja en sessionStorage con la clave token y sin espacios en los extremos', () => {
    sesion.guardarToken('  cabecera.carga.firma  ');

    expect(sessionStorage.getItem(CLAVE_TOKEN)).toBe('cabecera.carga.firma');
    expect(sesion.token()).toBe('cabecera.carga.firma');
    expect(sesion.haySesion()).toBeTrue();
  });

  it('un token en blanco no cuenta como sesión', () => {
    sessionStorage.setItem(CLAVE_TOKEN, '   ');

    expect(sesion.token()).toBeNull();
    expect(sesion.haySesion()).toBeFalse();
  });

  it('cerrarSesion borra el token', () => {
    sesion.guardarToken('cabecera.carga.firma');

    sesion.cerrarSesion();

    expect(sessionStorage.getItem(CLAVE_TOKEN)).toBeNull();
    expect(sesion.haySesion()).toBeFalse();
  });
});
