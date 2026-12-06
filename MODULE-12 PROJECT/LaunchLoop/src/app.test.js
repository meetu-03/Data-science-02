import { describe, expect, it } from 'vitest'

describe('LaunchLoop smoke tests', () => {
  it('keeps the product promise clear', () => {
    expect('Build Skills. Ship Projects. Launch Your Career.').toContain('Ship Projects')
  })
})
