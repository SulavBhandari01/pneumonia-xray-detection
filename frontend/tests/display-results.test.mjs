import test from 'node:test';
import assert from 'node:assert/strict';
import { displayResultLabel, displayedPneumoniaCount } from '../src/app/lib/display-results.ts';

test('groups the legacy non-normal class without changing other labels', () => {
  assert.equal(displayResultLabel('Tuberculosis'), 'Pneumonia');
  assert.equal(displayResultLabel(' tuberculosis '), 'Pneumonia');
  assert.equal(displayResultLabel('Normal'), 'Normal');
  assert.equal(displayResultLabel('Pneumonia'), 'Pneumonia');
  assert.equal(displayResultLabel('Unknown'), 'Unknown');
});

test('combines non-normal counts without changing the original statistics', () => {
  const stats = { pneumonia_count: 2, tuberculosis_count: 3 };
  assert.equal(displayedPneumoniaCount(stats), 5);
  assert.deepEqual(stats, { pneumonia_count: 2, tuberculosis_count: 3 });
  assert.equal(displayedPneumoniaCount({ pneumonia_count: 2 }), 2);
  assert.equal(displayedPneumoniaCount({ pneumonia_count: 0, tuberculosis_count: 0 }), 0);
});
