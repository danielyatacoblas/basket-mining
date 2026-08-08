<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>PublicBasket — Que compra junto el Estado</title>
  {{-- Rutas relativas a la raiz, no asset(): asset() antepone APP_URL, que en
       desarrollo apunta a otro host. --}}
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <meta name="description"
        content="Reglas de compra conjunta y perfiles de gasto sobre 34.655
                 ordenes de compra del Estado peruano, validadas en un anio
                 reservado.">
  <link rel="stylesheet" href="/diseno.css">
  <style>
    .marco { max-width: var(--content-max); margin: 0 auto; padding: 24px; }
    .cabecera { display: flex; align-items: baseline; justify-content: space-between;
                gap: 16px; flex-wrap: wrap; margin-bottom: 20px; }
    .aviso { border-left: 3px solid rgb(var(--brand)); padding: 12px 16px;
             background: rgb(var(--brand-tint)); border-radius: var(--radius);
             font-size: 12px; margin: 0 0 20px; }
    .titular { font-size: 17px; font-weight: 500; line-height: 1.45;
               max-width: 72ch; margin: 0 0 20px;
               border-left: 3px solid rgb(var(--brand)); padding-left: 14px; }
    .apilado { display: grid; gap: 16px; }
    .tituloSeccion { font-size: 14px; margin: 0 0 4px; }
    .nota { font-size: 11px; color: rgb(var(--text-muted)); margin: 0 0 16px; max-width: 80ch; }

    .criterios { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
    .criterios li { display: grid;
                    grid-template-columns: 96px minmax(0, 1fr) auto;
                    align-items: center; gap: 14px; padding: 11px 13px;
                    border-radius: var(--radius); background: rgb(var(--canvas)); }
    /* Sin min-width: 0 el detalle largo del criterio empuja la fila entera. */
    .criterios li > * { min-width: 0; }
    .criterioTexto { display: flex; flex-direction: column; gap: 2px;
                     font-size: 12px; min-width: 0; }
    .criterioTexto > * { overflow-wrap: anywhere; }
    .criterioDetalle { font-size: 11px; color: rgb(var(--text-muted)); }
    .criterioLogrado { font-size: 14px; font-weight: 650; font-variant-numeric: tabular-nums; }

    .reglas { list-style: none; margin: 0; padding: 0; display: grid; gap: 9px; }
    .regla { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 14px;
             align-items: center; padding: 12px 14px; border-radius: var(--radius);
             background: rgb(var(--canvas)); border-left: 3px solid rgb(var(--success)); }
    .regla > * { min-width: 0; }
    .regla.caida { border-left-color: rgb(var(--danger)); }
    .flujo { font-size: 12px; display: flex; align-items: center;
             gap: 10px; flex-wrap: wrap; }
    .flecha { color: rgb(var(--text-muted)); }
    .lifts { display: flex; gap: 18px; font-size: 11px; white-space: nowrap; }
    .lifts span { display: flex; flex-direction: column; align-items: flex-end; }
    .lifts .rotulo { color: rgb(var(--text-muted)); }
    .lifts strong { font-size: 15px; font-variant-numeric: tabular-nums; }
    .lifts .cae { color: rgb(var(--danger)); }
    .lifts .aguanta { color: rgb(var(--success)); }

    .barras { list-style: none; margin: 0; padding: 0; display: grid; gap: 7px; }
    /* minmax(0, ...) y min-width: 0 porque una columna de rejilla no baja de su
       contenido por defecto: un nombre de familia largo empuja la fila y saca
       la pagina entera de la pantalla en movil. */
    .barras li { display: grid;
                 grid-template-columns: minmax(0, 230px) minmax(0, 1fr) 60px;
                 align-items: center; gap: 12px; }
    .barras li, .barras li > * { min-width: 0; }
    .barras li > span:first-child { overflow-wrap: anywhere; }
    .carril { position: relative; height: 15px; background: rgb(var(--canvas));
              border-radius: var(--radius-sm); }
    .barra { position: absolute; left: 0; top: 0; height: 15px;
             background: rgb(var(--brand)); border-radius: var(--radius-sm); }
    .cifra { font-size: 12px; font-weight: 600; text-align: right;
             font-variant-numeric: tabular-nums; }

    .lectura { margin: 16px 0 0; padding: 12px; font-size: 12px; line-height: 1.55;
               background: rgb(var(--brand-tint)); border-radius: var(--radius);
               max-width: 88ch; }
    .desplazable { overflow-x: auto; }
    .pie { margin-top: 24px; font-size: 11px; color: rgb(var(--text-muted));
           max-width: 78ch; }

    @media (max-width: 680px) {
      .criterios li { grid-template-columns: minmax(0, 1fr) auto; }
      .regla { grid-template-columns: minmax(0, 1fr); }
      .barras li { grid-template-columns: minmax(0, 1fr) 60px; }
      .carril { grid-column: 1 / -1; grid-row: 2; }
    }
  </style>
</head>
<body>
<div class="marco">
  <header class="cabecera">
    <div>
      <h1 class="titulo">PublicBasket</h1>
      <p class="subtitulo">
        Que compra junto el Estado, y que perfiles de gasto existen
      </p>
    </div>
    <span class="insignia insignia-ok">Analisis no supervisado</span>
  </header>

  @unless($disponible)
    <p class="aviso">
      Aun no hay datos generados. El panel se llena solo cuando el cuaderno
      escribe <code>storage/datos/resumen.json</code>.
    </p>
  @endunless

  @if($titular)
    <p class="titular">{{ $titular }}</p>
  @endif

  <div class="rejilla rejilla-4" style="margin-bottom:16px">
    @foreach (['registros' => 'Lineas de pedido', 'periodo' => 'Periodo',
               'cobertura' => 'Canastas', 'metrica' => 'Reglas que aguantan'] as $clave => $rotulo)
      <div class="panel">
        <div class="etiqueta">{{ $rotulo }}</div>
        <div class="metrica">{{ $metricas[$clave] ?? '—' }}</div>
      </div>
    @endforeach
  </div>

  @if($analisis)
    @php($a = $analisis)
    <div class="apilado">

      <div class="panel">
        <h2 class="tituloSeccion">Criterios declarados antes de analizar</h2>
        <p class="nota">
          Se fijaron antes de ver ningun resultado y se publican tal cual, se
          cumplan o no.
        </p>
        <ul class="criterios">
          @foreach ($a['criterios'] as $c)
            <li>
              <span class="insignia {{ $c['supera'] ? 'insignia-ok' : 'insignia-alerta' }}">
                {{ $c['supera'] ? 'cumplido' : 'no cumplido' }}
              </span>
              <span class="criterioTexto">
                <strong>{{ $c['nombre'] }}</strong>
                <span class="criterioDetalle">{{ $c['detalle'] }}</span>
              </span>
              <span class="criterioLogrado">{{ $c['logrado'] }}</span>
            </li>
          @endforeach
        </ul>
      </div>

      @php($r = $a['reglas'])
      <div class="panel">
        <h2 class="tituloSeccion">Reglas que sobreviven al anio reservado</h2>
        <p class="nota">
          Halladas con las canastas de 2020 a 2022 y comprobadas en
          {{ $r['anio_reservado'] }}, que no se uso para encontrarlas. El
          <strong>lift</strong> dice cuantas veces mas probable es que aparezca
          el segundo producto cuando ya esta el primero.
          Sobreviven {{ $r['sobreviven'] }} de {{ $r['encontradas'] }}.
        </p>

        <ul class="reglas">
          @foreach (array_slice($r['sobrevivientes'], 0, 12) as $regla)
            <li class="regla">
              <span class="flujo">
                <strong>{{ ucfirst(mb_strtolower($regla['si_compra'])) }}</strong>
                <span class="flecha">tambien pide</span>
                <strong>{{ ucfirst(mb_strtolower($regla['tambien_pide'])) }}</strong>
              </span>
              <span class="lifts">
                <span><span class="rotulo">2020-2022</span>
                      <strong>{{ $regla['lift_2020_2022'] }}</strong></span>
                <span><span class="rotulo">{{ $r['anio_reservado'] }}</span>
                      <strong class="aguanta">{{ $regla['lift_2023'] }}</strong></span>
              </span>
            </li>
          @endforeach
        </ul>
      </div>

      @if (count($r['caidas']))
        <div class="panel">
          <h2 class="tituloSeccion">Y las que no sobreviven</h2>
          <p class="nota">
            Estas son las que un informe descuidado publicaria. Un lift alto en
            tres anios que se desmorona al cuarto suele venir de una compra
            puntual grande, no de un habito.
          </p>
          <ul class="reglas">
            @foreach ($r['caidas'] as $regla)
              <li class="regla caida">
                <span class="flujo">
                  <strong>{{ ucfirst(mb_strtolower($regla['si_compra'])) }}</strong>
                  <span class="flecha">tambien pide</span>
                  <strong>{{ ucfirst(mb_strtolower($regla['tambien_pide'])) }}</strong>
                </span>
                <span class="lifts">
                  <span><span class="rotulo">2020-2022</span>
                        <strong>{{ $regla['lift_2020_2022'] }}</strong></span>
                  <span><span class="rotulo">{{ $r['anio_reservado'] }}</span>
                        <strong class="cae">{{ $regla['lift_2023'] }}</strong></span>
                </span>
              </li>
            @endforeach
          </ul>
        </div>
      @endif

      @php($s = $a['segmentacion'])
      <div class="panel">
        <h2 class="tituloSeccion">Perfiles de compra de los centros de costo</h2>
        <p class="nota">
          Cada centro se describe por la <strong>proporcion</strong> de su gasto
          en cada grupo de producto, no por el importe. Con el importe, la
          segmentacion separaria centros grandes de pequenios, que es algo que ya
          se sabe sin agrupar nada.
        </p>

        <div class="rejilla rejilla-4" style="margin-bottom:18px">
          <div class="panel"><div class="etiqueta">Centros analizados</div>
            <div class="metrica">{{ number_format($s['centros']) }}</div></div>
          <div class="panel"><div class="etiqueta">Grupos hallados</div>
            <div class="metrica">{{ $s['grupos'] }}</div></div>
          <div class="panel"><div class="etiqueta">Silueta media</div>
            <div class="metrica">{{ number_format($s['silueta'], 3) }}</div></div>
          <div class="panel"><div class="etiqueta">Estabilidad</div>
            <div class="metrica">{{ number_format($s['estabilidad'], 3) }}</div></div>
        </div>

        <div class="desplazable">
          <table>
            <thead>
              <tr><th>Grupo</th><th>Centros</th><th>Gasta mas en</th>
                  <th>Gasta menos en</th><th>Ejemplo</th></tr>
            </thead>
            <tbody>
              @foreach ($s['perfil'] as $p)
                <tr>
                  <td>{{ $p['grupo'] }}</td>
                  <td>{{ $p['centros'] }}</td>
                  <td>{{ $p['gasta_mas_en'] }}</td>
                  <td>{{ $p['gasta_menos_en'] }}</td>
                  <td>{{ $p['ejemplo'] }}</td>
                </tr>
              @endforeach
            </tbody>
          </table>
        </div>

        <p class="lectura">
          La <strong>silueta</strong> mide si los grupos estan separados; la
          <strong>estabilidad</strong>, si vuelven a salir los mismos al quitar
          un 20% de los centros al azar. Cualquier algoritmo devuelve grupos
          aunque no los haya: sin estas dos comprobaciones no habria forma de
          distinguir un patron de una particion arbitraria.
        </p>
      </div>

      @if (count($a['familias_frecuentes']))
        @php($maxFam = max(array_column($a['familias_frecuentes'], 'canastas')))
        <div class="panel">
          <h2 class="tituloSeccion">Que se pide mas</h2>
          <p class="nota">
            Numero de canastas en que aparece cada familia de producto.
          </p>
          <ul class="barras">
            @foreach ($a['familias_frecuentes'] as $f)
              <li>
                <span style="font-size:12px">{{ $f['familia'] }}</span>
                <span class="carril">
                  <span class="barra"
                        style="width: {{ round($f['canastas'] / $maxFam * 100, 1) }}%"></span>
                </span>
                <span class="cifra">{{ number_format($f['canastas']) }}</span>
              </li>
            @endforeach
          </ul>
        </div>
      @endif

      <div class="panel">
        <h2 class="tituloSeccion">Como se construyo la canasta</h2>
        @php($c = $a['canastas'])
        <div class="desplazable">
          <table>
            <tbody>
              <tr><td>Ordenes de compra totales</td>
                  <td>{{ number_format($c['ordenes_totales']) }}</td></tr>
              <tr><td>Con dos familias o mas, que son las analizables</td>
                  <td>{{ number_format($c['ordenes_con_canasta']) }}</td></tr>
              <tr><td>Nivel de producto</td><td>{{ $a['nivel_producto'] }}</td></tr>
              <tr><td>Familias con volumen suficiente</td>
                  <td>{{ $c['familias_con_volumen'] }}</td></tr>
              <tr><td>Soporte minimo exigido</td>
                  <td>{{ number_format($c['soporte_minimo'] * 100, 2) }}% de las canastas</td></tr>
              <tr><td>Lift minimo exigido</td><td>{{ $c['lift_minimo'] }}</td></tr>
            </tbody>
          </table>
        </div>
        <p class="lectura">
          Las ordenes de un solo producto se descartan: no pueden generar
          ninguna regla y, contadas en el denominador, hundirian el soporte de
          todas las demas hasta hacerlo ilegible.
        </p>
      </div>
    </div>
  @endif

  @if($generado)
    <footer class="pie">
      Fuente: ordenes de compra de bienes del Gobierno Regional de San Martin,
      publicadas en el Portal de Datos Abiertos del Estado. Analisis generado el
      {{ $generado }}.
    </footer>
  @endif
</div>
</body>
</html>
