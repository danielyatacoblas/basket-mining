import { expect, test, type Page } from '@playwright/test';

/**
 * Pruebas de extremo a extremo del panel de PublicBasket.
 *
 * Las reglas que caen son tan informativas como las que aguantan: son
 * exactamente lo que un informe descuidado publicaria. Que aparezcan en
 * pantalla es lo que convierte el bloque en una prueba.
 */

function vigilarErrores(pagina: Page): string[] {
  const errores: string[] = [];
  pagina.on('console', (m) => {
    if (m.type() === 'error') errores.push(`consola: ${m.text()}`);
  });
  pagina.on('pageerror', (e) => errores.push(`pagina: ${e.message}`));
  return errores;
}

test.describe('panel con datos', () => {
  test('carga sin errores y muestra el titulo', async ({ page }) => {
    const errores = vigilarErrores(page);
    await page.goto('/');

    await expect(page.getByRole('heading', { name: 'PublicBasket' })).toBeVisible();
    await expect(page).toHaveTitle(/PublicBasket/);
    expect(errores).toEqual([]);
  });

  test('la hoja de estilos se aplica', async ({ page }) => {
    await page.goto('/');
    const familia = await page.locator('body').evaluate(
      (el) => getComputedStyle(el).fontFamily);
    expect(familia.toLowerCase()).toContain('inter');
  });

  test('las cuatro tarjetas traen un valor', async ({ page }) => {
    await page.goto('/');
    const valores = page.locator('.rejilla-4 .metrica');
    expect(await valores.count()).toBeGreaterThanOrEqual(4);
  });

  test('publica los dos criterios con su veredicto', async ({ page }) => {
    await page.goto('/');
    await expect(page.locator('.criterios .insignia')).toHaveCount(2);
  });

  test('muestra las reglas que sobreviven al anio reservado', async ({ page }) => {
    await page.goto('/');
    await expect(page.getByRole('heading',
      { name: /Reglas que sobreviven al anio reservado/ })).toBeVisible();
    const supervivientes = page.locator('.regla:not(.caida)');
    expect(await supervivientes.count()).toBeGreaterThan(0);
  });

  test('muestra tambien las que no sobreviven', async ({ page }) => {
    await page.goto('/');
    await expect(page.getByRole('heading',
      { name: /Y las que no sobreviven/ })).toBeVisible();
    const caidas = page.locator('.regla.caida');
    expect(await caidas.count()).toBeGreaterThan(0);
  });

  test('cada regla enfrenta su lift antes y despues', async ({ page }) => {
    await page.goto('/');
    const primera = page.locator('.regla').first();
    await expect(primera.getByText('2020-2022')).toBeVisible();
    await expect(primera.getByText('2023')).toBeVisible();
  });

  test('la segmentacion publica silueta y estabilidad juntas', async ({ page }) => {
    await page.goto('/');
    // Publicar el numero de grupos sin las dos cifras seria presentar una
    // particion arbitraria como un descubrimiento.
    //
    // Se busca la etiqueta exacta: "estabilidad" aparece tambien dentro del
    // texto explicativo y del criterio declarado.
    await expect(page.getByText('Silueta media', { exact: true })).toBeVisible();
    await expect(page.getByText('Estabilidad', { exact: true })).toBeVisible();
    await expect(page.getByText(/Cualquier algoritmo devuelve grupos/)).toBeVisible();
  });

  test('explica como se construyo la canasta', async ({ page }) => {
    await page.goto('/');
    await expect(page.getByRole('heading',
      { name: /Como se construyo la canasta/ })).toBeVisible();
    await expect(page.getByText(/Las ordenes de un solo producto se descartan/)).toBeVisible();
  });

  test('no imprime comentarios de plantilla', async ({ page }) => {
    await page.goto('/');
    const cuerpo = await page.locator('body').innerText();
    expect(cuerpo).not.toContain('--}');
  });
});

test.describe('adaptacion', () => {
  test('en movil la pagina no se desplaza en horizontal', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto('/');
    const desbordamiento = await page.evaluate(
      () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
    );
    expect(desbordamiento).toBeLessThanOrEqual(1);
  });
});
