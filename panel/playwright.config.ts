import { defineConfig, devices } from '@playwright/test';

const PUERTO = 4219;

/**
 * Configuracion de las pruebas de extremo a extremo.
 *
 * Se usa `channel: 'chrome'` para trabajar contra el Chrome ya instalado en la
 * maquina. La alternativa, `npx playwright install`, descarga tres navegadores
 * y varios cientos de megas que aqui no aportan nada: el panel es un sitio
 * estatico sin APIs exoticas.
 */
export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  reporter: process.env.CI ? 'github' : 'list',
  retries: 0,

  use: {
    baseURL: `http://127.0.0.1:${PUERTO}`,
    trace: 'retain-on-failure',
  },

  projects: [
    {
      name: 'chrome',
      use: { ...devices['Desktop Chrome'], channel: 'chrome' },
    },
  ],

  // reuseExistingServer queda en false a proposito: reutilizar un servidor de
  // una ejecucion anterior sirve el build viejo, y las pruebas fallan o pasan
  // segun lo que quedara en el puerto. Vale mas medio minuto de construccion
  // que una prueba que miente.
  webServer: {
    command: `php -S 127.0.0.1:${PUERTO} -t public`,
    url: `http://127.0.0.1:${PUERTO}`,
    reuseExistingServer: false,
    timeout: 180_000,
  },
});
