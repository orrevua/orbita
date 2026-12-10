import { defineConfig } from 'orval'

export default defineConfig({
  orbita: {
    input: '../api/openapi.json',
    output: {
      mode: 'tags-split',
      target: 'src/shared/api/generated/orbita.ts',
      schemas: 'src/shared/api/generated/model',
      client: 'react-query',
      prettier: false,
      override: {
        mutator: { path: './src/shared/api/fetcher.ts', name: 'apiFetch' },
        query: { useQuery: true, signal: true },
      },
    },
  },
})
