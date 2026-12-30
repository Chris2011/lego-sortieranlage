import '@/app/styles.css';
import { startApp } from '@/app/startApp';

startApp().catch((error: unknown) => {
  console.error('[regelseite] start failed', error);
  document.body.textContent = 'Regelseite could not start. Please reload the page.';
});
