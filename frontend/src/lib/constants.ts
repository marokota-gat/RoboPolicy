// Business constants from spec §5
export const MAX_TOK = 0.15; // 15% max sconto token
export const MAX_MAN = 0.10; // 10% max sconto usura virtuosa
export const MAX_TOT = 0.20; // 20% cap sconto totale

export const STOCK_CRITICAL_THRESHOLD = 0.20; // <20% disponibilità = alert rosso

// TanStack Query stale times (ms)
export const STALE_FLEET = 30_000;
export const STALE_HEALTH = 15_000;
export const STALE_TOKEN_DASHBOARD = 60_000;
