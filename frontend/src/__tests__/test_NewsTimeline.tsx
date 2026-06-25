/**
 * Tests for NewsTimeline component.
 */
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import NewsTimeline from '../components/NewsTimeline'
import type { NewsItem } from '../services/api'

// ─── Fixtures ───────────────────────────────────────────────

const mockItems: NewsItem[] = [
  {
    id: '1',
    title: 'NVIDIA beats earnings expectations',
    summary: 'NVIDIA reported record revenue',
    url: 'https://example.com/1',
    source: 'Reuters',
    publishedAt: new Date(Date.now() - 3600000).toISOString(), // 1h ago
    sentiment: 'positive',
    symbols: ['NVDA'],
  },
  {
    id: '2',
    title: 'Chip sector faces headwinds',
    summary: 'Semiconductor stocks dip',
    url: 'https://example.com/2',
    source: 'Bloomberg',
    publishedAt: new Date(Date.now() - 7200000).toISOString(),
    sentiment: 'negative',
    symbols: ['NVDA', 'AMD'],
  },
  {
    id: '3',
    title: 'Market opens flat',
    summary: '',
    url: 'https://example.com/3',
    source: 'CNBC',
    publishedAt: new Date(Date.now() - 300000).toISOString(),
    sentiment: 'neutral',
    symbols: [],
  },
]

// ─── Normal rendering ───────────────────────────────────────

describe('NewsTimeline', () => {
  it('should render all news items', () => {
    render(<NewsTimeline items={mockItems} />)
    expect(screen.getByText('NVIDIA beats earnings expectations')).toBeDefined()
    expect(screen.getByText('Chip sector faces headwinds')).toBeDefined()
    expect(screen.getByText('Market opens flat')).toBeDefined()
  })

  it('should render sentiment badges', () => {
    render(<NewsTimeline items={mockItems} />)
    expect(screen.getByText('利好')).toBeDefined()
    expect(screen.getByText('利空')).toBeDefined()
    expect(screen.getByText('中性')).toBeDefined()
  })

  it('should render source names', () => {
    render(<NewsTimeline items={mockItems} />)
    expect(screen.getByText('Reuters')).toBeDefined()
    expect(screen.getByText('Bloomberg')).toBeDefined()
  })

  it('should render time ago', () => {
    render(<NewsTimeline items={mockItems} />)
    // Should show relative time strings
    const timeTexts = screen.getAllByText(/(\d+min|\d+h|\d+d)/)
    expect(timeTexts.length).toBeGreaterThan(0)
  })

  it('should render symbols when present', () => {
    render(<NewsTimeline items={mockItems} />)
    expect(screen.getByText('NVDA')).toBeDefined()
    expect(screen.getByText('NVDA, AMD')).toBeDefined()
  })

  // ─── Empty state ────────────────────────────────────────

  it('should render empty state when no items', () => {
    render(<NewsTimeline items={[]} />)
    expect(screen.getByText('暂无新闻数据')).toBeDefined()
  })

  // ─── Loading state ──────────────────────────────────────

  it('should render skeleton when loading', () => {
    const { container } = render(<NewsTimeline items={mockItems} isLoading={true} />)
    // Skeleton should have skeleton class elements, not news content
    expect(container.querySelectorAll('.skeleton').length).toBeGreaterThan(0)
    // Should not show actual news titles
    expect(screen.queryByText('NVIDIA beats earnings expectations')).toBeNull()
  })

  // ─── maxItems ───────────────────────────────────────────

  it('should respect maxItems limit', () => {
    render(<NewsTimeline items={mockItems} maxItems={2} />)
    expect(screen.getByText('NVIDIA beats earnings expectations')).toBeDefined()
    expect(screen.getByText('Chip sector faces headwinds')).toBeDefined()
    expect(screen.queryByText('Market opens flat')).toBeNull()
  })

  // ─── onClick ────────────────────────────────────────────

  it('should call onItemClick when item clicked', () => {
    const onItemClick = vi.fn()
    render(<NewsTimeline items={mockItems} onItemClick={onItemClick} />)
    fireEvent.click(screen.getByText('NVIDIA beats earnings expectations').closest('.news-item-hover')!)
    expect(onItemClick).toHaveBeenCalledWith(mockItems[0])
  })

  // ─── Boundary: single item ──────────────────────────────

  it('should render single news item', () => {
    render(<NewsTimeline items={[mockItems[0]]} />)
    expect(screen.getByText('NVIDIA beats earnings expectations')).toBeDefined()
  })
})
