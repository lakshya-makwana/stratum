import { configDefaults, defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    // The applications under apps/ run their own unit and browser test suites.
    exclude: [...configDefaults.exclude, 'apps/**'],
  },
});
