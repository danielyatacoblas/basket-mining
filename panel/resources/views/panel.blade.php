<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>BasketInsights — Perfiles de consumo de los hogares</title>
  <link rel="stylesheet" href="{{ asset('diseno.css') }}">
  <style>
    .marco { max-width: var(--content-max); margin: 0 auto; padding: 24px; }
    .cabecera { display: flex; align-items: baseline; justify-content: space-between;
                 gap: 16px; flex-wrap: wrap; margin-bottom: 20px; }
    .aviso { border-left: 3px solid rgb(var(--brand)); padding: 12px 16px;
              background: rgb(var(--brand-tint)); border-radius: var(--radius);
              font-size: 12px; margin: 0 0 20px; }
  </style>
</head>
<body>
<div class="marco">
  <header class="cabecera">
    <div>
      <h1 class="titulo">BasketInsights</h1>
      <p class="subtitulo">Perfiles de consumo de los hogares</p>
    </div>
    <span class="insignia insignia-aviso">Pendiente de entrenar el modelo</span>
  </header>

  @unless($disponible)
    <p class="aviso">
      Aun no hay datos generados. El panel se llena solo cuando el cuaderno
      escribe <code>storage/datos/resumen.json</code>.
    </p>
  @endunless

  <div class="rejilla rejilla-4" style="margin-bottom:16px">
    @foreach (['registros' => 'Registros', 'periodo' => 'Periodo',
               'cobertura' => 'Cobertura', 'metrica' => 'Metrica clave'] as $clave => $titulo)
      <div class="panel">
        <div class="etiqueta">{{ $titulo }}</div>
        <div class="metrica">{{ $metricas[$clave] ?? '—' }}</div>
      </div>
    @endforeach
  </div>

  <div class="panel">
    <h2 style="font-size:14px;margin:0 0 12px">Resultados</h2>
    @if (count($filas))
      {-- Las columnas se derivan del propio dato: la vista no impone esquema --}
      @php($columnas = array_keys((array) $filas[0]))
      <table>
        <thead><tr>@foreach ($columnas as $c)<th>{{ $c }}</th>@endforeach</tr></thead>
        <tbody>
          @foreach (array_slice($filas, 0, 50) as $f)
            <tr>@foreach ($columnas as $c)<td>{{ data_get($f, $c) }}</td>@endforeach</tr>
          @endforeach
        </tbody>
      </table>
    @else
      <p style="color:rgb(var(--text-muted));font-size:12px;margin:0">
        Ejecuta el cuaderno para generar <code>storage/datos/resumen.json</code>.
      </p>
    @endif
  </div>
</div>
</body>
</html>
