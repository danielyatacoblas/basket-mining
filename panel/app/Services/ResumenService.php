<?php

namespace App\Services;

/**
 * Unico punto que sabe de donde vienen los datos.
 *
 * Hoy lee el archivo que genera el cuaderno. Si manana viniera de una base de
 * datos, solo cambia esta clase: el controlador y la vista siguen igual.
 */
class ResumenService
{
    public function obtener(): array
    {
        $ruta = storage_path('datos/resumen.json');

        if (! is_readable($ruta)) {
            // Sin datos la vista muestra su estado vacio, nunca un error.
            return ['metricas' => [], 'filas' => [], 'disponible' => false];
        }

        $datos = json_decode(file_get_contents($ruta), true) ?: [];

        return [
            'metricas' => $datos['metricas'] ?? [],
            'filas' => $datos['filas'] ?? [],
            'disponible' => true,
        ];
    }
}
