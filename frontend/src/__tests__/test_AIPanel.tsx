/**
 * Tests for AIPanel component.
 */
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import AIPanel from '../components/AIPanel'

// ─── Normal rendering ───────────────────────────────────────

describe('AIPanel', () => {
  it('should render AI insight content', () => {
    render(<AIPanel summary="Today the market shows strong momentum across semiconductors." />)
    expect(screen.getByText('AI 投资洞察')).toBeDefined()
    expect(screen.getByText(/strong momentum/)).toBeDefined()
  })

  it('should render model name', () => {
    render(<AIPanel summary="Test" model="DeepSeek" />)
    expect(screen.getByText('DeepSeek')).toBeDefined()
  })

  it('should render default model name', () => {
    render(<AIPanel summary="Test" />)
    expect(screen.getByText('DeepSeek')).toBeDefined()
  })

  // ─── Loading state ──────────────────────────────────────

  it('should render loading skeleton when isLoading=true', () => {
    const { container } = render(<AIPanel summary="" isLoading={true} />)
    const skeletons = container.querySelectorAll('.skeleton')
    expect(skeletons.length).toBeGreaterThan(0)
    // Should not show content
    expect(screen.queryByText('AI 投资洞察')).toBeNull()
    expect(screen.queryByText('DeepSeek')).toBeNull()
  })

  // ─── Error state ────────────────────────────────────────

  it('should render error message when error is set', () => {
    render(<AIPanel summary="" error="API rate limit exceeded" />)
    expect(screen.getByText(/API rate limit exceeded/)).toBeDefined()
    expect(screen.getByText(/⚠️/)).toBeDefined()
    // Should not show normal content
    expect(screen.queryByText('AI 投资洞察')).toBeNull()
  })

  // ─── Refresh button ───────────────────────────────────

  it('should render refresh button when onRefresh provided', () => {
    const onRefresh = vi.fn()
    render(<AIPanel summary="Test" onRefresh={onRefresh} />)
    expect(screen.getByText('刷新')).toBeDefined()
  })

  it('should call onRefresh when refresh clicked', () => {
    const onRefresh = vi.fn()
    render(<AIPanel summary="Test" onRefresh={onRefresh} />)
    fireEvent.click(screen.getByText('刷新'))
    expect(onRefresh).toHaveBeenCalledOnce()
  })

  it('should not render refresh button when onRefresh not provided', () => {
    render(<AIPanel summary="Test" />)
    expect(screen.queryByText('刷新')).toBeNull()
  })

  // ─── Empty state ────────────────────────────────────────

  it('should render empty summary gracefully', () => {
    render(<AIPanel summary="" />)
    expect(screen.getByText('AI 投资洞察')).toBeDefined()
    // The summary paragraph should be empty
    const paragraph = screen.getByText('AI 投资洞察').parentElement?.nextElementSibling
    expect(paragraph?.tagName).toBe('P')
    expect(paragraph?.textContent).toBe('')
  })

  // ─── Edge: long content ─────────────────────────────────

  it('should render long summary text', () => {
    const longText = 'A'.repeat(1000)
    render(<AIPanel summary={longText} />)
    expect(screen.getByText(longText)).toBeDefined()
  })
})
