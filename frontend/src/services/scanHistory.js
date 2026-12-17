const STORAGE_KEY = 'threat_defense_scan_history';
const MAX_ENTRIES = 25;

export function getScanHistory() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function recordScanHistory(entry) {
  try {
    const existing = getScanHistory();
    const next = [
      {
        id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
        timestamp: new Date().toISOString(),
        ...entry,
      },
      ...existing,
    ].slice(0, MAX_ENTRIES);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    window.dispatchEvent(new CustomEvent('scan-history-updated'));
  } catch {
    // Ignore storage quota / privacy mode errors
  }
}

export function clearScanHistory() {
  try {
    localStorage.removeItem(STORAGE_KEY);
    window.dispatchEvent(new CustomEvent('scan-history-updated'));
  } catch {
    // Ignore
  }
}
