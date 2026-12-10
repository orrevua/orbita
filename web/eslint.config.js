import js from '@eslint/js'
import globals from 'globals'
import reactHooks from 'eslint-plugin-react-hooks'
import reactRefresh from 'eslint-plugin-react-refresh'
import boundaries from 'eslint-plugin-boundaries'
import tseslint from 'typescript-eslint'

export default tseslint.config(
  { ignores: ['dist', 'dev-dist', 'src/routeTree.gen.ts', 'src/shared/api/generated/**'] },
  {
    extends: [js.configs.recommended, ...tseslint.configs.recommended],
    files: ['src/**/*.{ts,tsx}'],
    languageOptions: { ecmaVersion: 2022, globals: globals.browser },
    plugins: {
      'react-hooks': reactHooks,
      'react-refresh': reactRefresh,
      boundaries,
    },
    settings: {
      'boundaries/include': ['src/**/*'],
      'boundaries/elements': [
        { type: 'routes', pattern: 'src/routes/**/*' },
        { type: 'feature', pattern: 'src/features/*/**/*', capture: ['feature'] },
        { type: 'shared', pattern: 'src/shared/**/*' },
        { type: 'app', pattern: 'src/*' },
      ],
    },
    rules: {
      ...reactHooks.configs.recommended.rules,
      '@typescript-eslint/no-unused-vars': ['error', { argsIgnorePattern: '^_' }],
      // routes -> features -> shared. Uma feature nunca importa outra.
      'boundaries/element-types': [
        'error',
        {
          default: 'disallow',
          rules: [
            { from: 'app', allow: ['routes', 'feature', 'shared', 'app'] },
            { from: 'routes', allow: ['routes', 'feature', 'shared'] },
            { from: 'feature', allow: [['feature', { feature: '${from.feature}' }], 'shared'] },
            { from: 'shared', allow: ['shared'] },
          ],
        },
      ],
      // Fora da feature, importar só do index.ts dela.
      'boundaries/entry-point': [
        'error',
        {
          default: 'disallow',
          rules: [
            { target: ['feature'], allow: 'index.ts' },
            { target: ['shared'], allow: '**/*' },
            { target: ['routes', 'app'], allow: '**/*' },
          ],
        },
      ],
    },
  },
)
