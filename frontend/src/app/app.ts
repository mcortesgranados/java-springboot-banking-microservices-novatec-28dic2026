import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';

/** Raíz de la SPA: cabecera fija y el outlet donde el router pinta la pantalla activa. */
@Component({
  selector: 'app-root',
  imports: [RouterOutlet],
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App {}
