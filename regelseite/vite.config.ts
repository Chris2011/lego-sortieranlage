import { fileURLToPath, URL } from 'node:url';
import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';
import tailwindcss from '@tailwindcss/vite';
import { VitePWA } from 'vite-plugin-pwa';

export default defineConfig({
  plugins: [
    vue(),
    tailwindcss(),
    VitePWA({
      registerType: 'autoUpdate',
      manifest: {
        name: 'Regelseite',
        short_name: 'Regelseite',
        description: 'Rules page for the LEGO sorting plant: decide in the browser which part goes into which box.',
        icons: [{ src: 'icon.svg', sizes: 'any', type: 'image/svg+xml' }],
      },
    }),
  ],
  // Tauri loads the dev server from this fixed port (src-tauri/tauri.conf.json › devUrl) and prints its own output.
  clearScreen: false,
  server: {
    port: 5173,
    strictPort: true,
    // Android/iOS devices reach the dev server over the network: Tauri sets TAURI_DEV_HOST for them.
    host: process.env.TAURI_DEV_HOST || false,
    hmr: process.env.TAURI_DEV_HOST ? { protocol: 'ws', host: process.env.TAURI_DEV_HOST, port: 1421 } : undefined,
    // the rules live on the Pi: pi/server.py on this computer, or PI_URL=http://raspberrypi.local:8080
    proxy: { '/api': process.env.PI_URL ?? 'http://localhost:8080' },
    watch: { ignored: ['**/src-tauri/**'] },
  },
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  define: {
    __VUE_I18N_FULL_INSTALL__: true,
    __VUE_I18N_LEGACY_API__: false,
    __INTLIFY_PROD_DEVTOOLS__: false,
  },
});
