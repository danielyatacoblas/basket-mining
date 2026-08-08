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
    /** Forma vacia del resumen: la vista sabe dibujarla sin datos. */
    private const VACIO = [
        'metricas' => [],
        'titular' => '',
        'analisis' => null,
        'filas' => [],
        'generado' => '',
        'disponible' => false,
    ];

    public function obtener(): array
    {
        $ruta = storage_path('datos/resumen.json');

        if (! is_readable($ruta)) {
            // Sin datos la vista muestra su estado vacio, nunca un error.
            return self::VACIO;
        }

        $datos = json_decode(file_get_contents($ruta), true);

        if (! is_array($datos)) {
            // Un JSON corrupto no debe tumbar el panel.
            return self::VACIO;
        }

        return array_merge(self::VACIO, $datos, ['disponible' => true]);
    }
}
