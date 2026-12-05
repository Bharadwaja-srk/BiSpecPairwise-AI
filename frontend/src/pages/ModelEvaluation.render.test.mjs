import assert from 'node:assert/strict'
import { after, test } from 'node:test'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'

const vite = await createServer({
  configFile: 'vite.config.ts',
  appType: 'custom',
  logLevel: 'silent',
  server: { middlewareMode: true },
})
const { ModelEvaluation } = await vite.ssrLoadModule('/src/pages/ModelEvaluation.tsx')

after(async () => {
  await vite.close()
})

test('model evaluation starts without invented ranking or evaluation results', () => {
  const html = renderToStaticMarkup(createElement(ModelEvaluation, {
    indication: 'HCC',
    onIndicationChange: () => {},
    stores: null,
    storesLoading: false,
    storesError: null,
    onRetry: () => {},
  }))
  assert.match(html, /No trained model result is available/)
  assert.match(html, /no model predictions, rankings, or evaluation metrics/)
  assert.match(html, /opening this page does not rank candidates or train a model/)
  assert.doesNotMatch(html, /prediction_score|Model score|#1|89\.0%/)
})
