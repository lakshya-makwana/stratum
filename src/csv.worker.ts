/// <reference lib="webworker" />
import { importLedger, ImportError } from './csv';
import { MAX_UPLOAD_BYTES, MAX_UPLOAD_MB } from './limits';
self.onmessage = async (event: MessageEvent<{ file: File; expensesComplete: boolean }>) => {
  try {
    const { file, expensesComplete } = event.data;
    if (file.size > MAX_UPLOAD_BYTES) throw new ImportError([`File exceeds the ${MAX_UPLOAD_MB} MB limit.`]);
    const text = await file.text();
    self.postMessage({ ok: true, dataset: importLedger(text, file.name, expensesComplete) });
  } catch (error) {
    self.postMessage({ ok: false, issues: error instanceof ImportError ? error.issues : ['Could not validate the file. Try a UTF-8 CSV ledger.'] });
  }
};
