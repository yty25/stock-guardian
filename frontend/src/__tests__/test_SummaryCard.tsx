/**
 * Tests for SummaryCard component.
 */
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import SummaryCard, { SummaryCardSkeleton } from '../components/SummaryCard'

// ─── Normal rendering ───────────────────────────────────────

describe('SummaryCard', () => {
  it('should render label and value', () => {
    render(<SummaryCard label="总市值" value="$50,000" />)
    expect(screen.getByText('总市值')).toBeDefined()
    expect(screen.getByText('$50,000')).toBeDefined()
  })

  it('should render subValue and subLabel', () => {
    render(
      <SummaryCard
        label="今日盈亏"
        value="+$500"
        subValue="+1.05%"
        subLabel="vs yesterday"
        variant="gain"
      />
    )
    expect(screen.getByText('+1.05%')).toBeDefined()
    expect(screen.getByText('vs yesterday')).toBeDefined()
  })

  it('should render prefix', () => {
    render(<SummaryCard label="Price" value="130.50" prefix="$" />)
    const prefixSpan = screen.getByText('$')
    expect(prefixSpan).toBeDefined()
  })

  it('should call onClick when clicked', () => {
    const onClick = vi.fn()
    render(<SummaryCard label="Clickable" value="Test" onClick={onClick} />)
    fireEvent.click(screen.getByText('Clickable').closest('.card-hover')!)
    expect(onClick).toHaveBeenCalledOnce()
  })

  // ─── Variants ────────────────────────────────────────────

  it('should apply gain variant styles', () => {
    render(<SummaryCard label="Gain" value="+500" variant="gain" />)
    const valueEl = screen.getByText('+500')
    expect(valueEl.className).toContain('text-gain')
  })

  it('should apply loss variant styles', () => {
    render(<SummaryCard label="Loss" value="-500" variant="loss" />)
    const valueEl = screen.getByText('-500')
    expect(valueEl.className).toContain('text-loss')
  })

  it('should apply neutral variant styles', () => {
    render(<SummaryCard label="Neutral" value="0" variant="neutral" />)
    const valueEl = screen.getByText('0')
    expect(valueEl.className).toContain('text-text')
  })

  it('should default to default variant', () => {
    render(<SummaryCard label="Default" value="100" />)
    const valueEl = screen.getByText('100')
    expect(valueEl.className).toContain('text-white')
  })

  // ─── Edge cases ──────────────────────────────────────────

  it('should handle empty subValue', () => {
    render(<SummaryCard label="Test" value="0" subLabel="hint" />)
    expect(screen.getByText('hint')).toBeDefined()
  })

  it('should not render sub-section when both subValue and subLabel are absent', () => {
    const { container } = render(<SummaryCard label="Test" value="0" />)
    expect(container.querySelector('.text-\\[13px\\].mt-1')).toBeNull()
  })
})

// ─── Skeleton ───────────────────────────────────────────────

describe('SummaryCardSkeleton', () => {
  it('should render skeleton elements', () => {
    const { container } = render(<SummaryCardSkeleton />)
    const skeletons = container.querySelectorAll('.skeleton')
    expect(skeletons.length).toBe(3)
  })
})
