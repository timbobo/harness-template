export default [
  {
    ignores: ['dist/**', 'build/**', '.next/**', 'node_modules/**'],
  },
  {
    files: ['**/*.{js,jsx,ts,tsx}'],
    rules: {
      'no-console': 'warn',
      'no-debugger': 'error',
    },
  },
]
