/**
 * Tests for PriceCard component.
 */
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import PriceCard, { PriceCardSkeleton } from '../components/PriceCard'

// ─── Normal rendering ───────────────────────────────────────

describe('PriceCard', () => {
  const baseProps = {
    symbol: 'NVDA',
    name: 'NVIDIA Corporation',
    tag: '核心持仓',
    tagColor: 'blue' as const,
    price: 130.50,
    change: 2.50,
    changePercent: 1.95,
    sparkline: [0.01, -0.02, 0.03, -0.01, 0.02, 0.01, -0.01, 0.03],
  }

  it('should render symbol and name', () => {
    render(<PriceCard {...baseProps} />)
    expect(screen.getByText('NVDA')).toBeDefined()
    expect(screen.getByText('NVIDIA Corporation')).toBeDefined()
  })

  it('should render tag with correct color', () => {
    render(<PriceCard {...baseProps} />)
    const tag = screen.getByText('核心持仓')
    expect(tag.className).toContain('text-blue-400')
  })

  it('should render price with dollar sign', () => {
    render(<PriceCard {...baseProps} />)
    expect(screen.getByText('$130.50')).toBeDefined()
  })

  it('should render positive change with gain color', () => {
    render(<PriceCard {...baseProps} />)
    const changeTag = screen.getByText('▲ 1.95%')
    expect(changeTag.className).toContain('text-gain')
  })

  it('should render negative change with loss color', () => {
    render(<PriceCard {...baseProps} change={-3.00} changePercent={-2.30} />)
    const changeTag = screen.getByText('▼ -2.30%')
    expect(changeTag.className).toContain('text-loss')
  })

  // ─── Tag variants ────────────────────────────────────────

  it('should render amber tag', () => {
    render(<PriceCard {...baseProps} tagColor="amber" tag="关注" />)
    expect(screen.getByText('关注').className).toContain('text-yellow-400')
  })

  it('should render purple tag', () => {
    render(<PriceCard {...baseProps} tagColor="purple" tag="观察" />)
    expect(screen.getByText('观察').className).toContain('text-purple-400')
  })

  // ─── Sparkline ────────────────────────────────────────────

  it('should render sparkline bars', () => {
    const { container } = render(<PriceCard {...baseProps} />)
    const bars = container.querySelectorAll('.bar-up, .bar-down')
    expect(bars.length).toBeGreaterThan(0)
  })

  it('should generate random sparkline when none provided', () => {
    const { container } = render(
      <PriceCard {...baseProps} sparkline={undefined} />
    )
    const bars = container.querySelectorAll('.bar-up, .bar-down')
    expect(bars.length).toBe(20)
  })

  // ─── onClick ──────────────────────────────────────────────

  it('should call onClick when clicked', () => {
    const onClick = vi.fn()
    render(<PriceCard {...baseProps} onClick={onClick} />)
    fireEvent.click(screen.getByText('NVDA').closest('.stock-card')!)
    expect(onClick).toHaveBeenCalledOnce()
  })

  // ─── Boundary: zero change ────────────────────────────────

  it('should render zero change as positive (green)', () => {
    render(<PriceCard {...baseProps} change={0} changePercent={0} />)
    const changeTag = screen.getByText('▲ 0.00%')
    expect(changeTag.className).toContain('text-gain')
  })
})

// ─── Skeleton ───────────────────────────────────────────────

describe('PriceCardSkeleton', () => {
  it('should render skeleton elements', () => {
    const { container } = render(<PriceCardSkeleton />)
    const skeletons = container.querySelectorAll('.skeleton')
    expect(skeletons.length).toBeGreaterThan(0)
  })
})
