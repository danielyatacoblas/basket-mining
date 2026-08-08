<?php

namespace App\Http\Controllers;

use App\Services\ResumenService;
use Illuminate\View\View;

class PanelController extends Controller
{
    public function __construct(private readonly ResumenService $resumen)
    {
    }

    public function index(): View
    {
        return view('panel', $this->resumen->obtener());
    }
}
