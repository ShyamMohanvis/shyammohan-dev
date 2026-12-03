import globals from 'globals';
import react from 'eslint-plugin-react';

const correctness = {
  'no-constant-condition': ['error', { checkLoops: false }],
  'no-dupe-keys': 'error',
  'no-duplicate-imports': 'error',
  'no-redeclare': 'error',
  'no-undef': 'error',
  'no-unreachable': 'error',
  'no-unused-vars': ['error', { argsIgnorePattern: '^_', caughtErrors: 'none' }],
};

export default [
  { files: ['src/**/*.{js,jsx}'], languageOptions: {
    globals: globals.browser, parserOptions: { ecmaFeatures: { jsx: true } },
  }, plugins: { react }, rules: { ...correctness, 'react/jsx-uses-vars': 'error' } },
  { files: ['*.config.js', 'scripts/build-site.mjs', 'scripts/assets/*.mjs', 'e2e/**/*.js'], languageOptions: {
    globals: globals.node,
  }, rules: correctness },
  { files: ['e2e/**/*.js'], languageOptions: { globals: globals.browser } },
];
