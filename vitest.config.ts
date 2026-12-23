import { configDefaults, defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    // The frontend and backend run their own test suites.
    exclude: [...configDefaults.exclude, 'frontend/**', 'backend/**'],
  },
});
