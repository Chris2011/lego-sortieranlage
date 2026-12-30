import { AppError, fail, ok, type Result } from '@/shared/errors';
import type { PiConfig } from './rules';

const URL = '/api/regeln';
const TIMEOUT_MS = 10_000;

async function request(init: RequestInit = {}): Promise<Result<PiConfig>> {
  let response: Response;
  try {
    response = await fetch(URL, { ...init, signal: AbortSignal.timeout(TIMEOUT_MS) });
  } catch (cause) {
    return fail(new AppError('offline', undefined, {}, { cause }));
  }
  // no JSON: something other than pi/server.py answered, e.g. the dev proxy without a Pi behind it
  const body = await response.json().catch(() => undefined);
  if (response.ok && body?.modus) {
    return ok(body as PiConfig);
  }
  return fail(body?.fehler ? new AppError('rejected', body.fehler, { detail: body.fehler }) : new AppError('offline'));
}

export const loadRules = () => request();

export const saveRules = (config: PiConfig) =>
  request({ method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(config) });
