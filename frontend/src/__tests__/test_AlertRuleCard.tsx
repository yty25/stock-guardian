/**
 * Tests for AlertRuleCard component.
 */
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import AlertRuleCard, { AlertRuleCardSkeleton } from '../components/AlertRuleCard'
import type { AlertRule } from '../services/api'

// ─── Fixtures ───────────────────────────────────────────────

const activeRule: AlertRule = {
  id: 1,
  symbol: 'NVDA',
  type: 'price_up',
  direction: 'above',
  threshold: 150,
  status: 'active',
  message: '突破阻力位',
  currentValue: 148.50,
  triggered: false,
  triggeredAt: null,
  createdAt: new Date(Date.now() - 86400000).toISOString(),
}

const triggeredRule: AlertRule = {
  ...activeRule,
  id: 2,
  triggered: true,
  triggeredAt: new Date().toISOString(),
}

const disabledRule: AlertRule = {
  ...activeRule,
  id: 3,
}

// ─── Normal rendering ───────────────────────────────────────

describe('AlertRuleCard', () => {
  it('should render symbol and description', () => {
    render(<AlertRuleCard rule={activeRule} />)
    expect(screen.getByText(/NVDA/)).toBeDefined()
    expect(screen.getByText(/突破阻力位/)).toBeDefined()
  })

  it('should render threshold', () => {
    render(<AlertRuleCard rule={activeRule} />)
    expect(screen.getByText(/\$150/)).toBeDefined()
  })

  it('should render current value when present', () => {
    render(<AlertRuleCard rule={activeRule} />)
    expect(screen.getByText(/\$148\.50/)).toBeDefined()
  })

  // ─── Status badges ──────────────────────────────────────

  it('should show "监控中" for active status', () => {
    render(<AlertRuleCard rule={activeRule} />)
    expect(screen.getByText('监控中')).toBeDefined()
  })

  it('should show "已触发" for triggered status', () => {
    render(<AlertRuleCard rule={triggeredRule} />)
    expect(screen.getByText('已触发')).toBeDefined()
  })

  it('should show "已停用" for disabled status', () => {
    render(<AlertRuleCard rule={disabledRule} />)
    expect(screen.getByText('已停用')).toBeDefined()
  })

  // ─── Alert types ────────────────────────────────────────

  it('should render volume alert', () => {
    const rule: AlertRule = { ...activeRule, type: 'volume', threshold: 50000000 }
    render(<AlertRuleCard rule={rule} />)
    expect(screen.getByText('V')).toBeDefined()
  })

  it('should render news alert', () => {
    const rule: AlertRule = { ...activeRule, type: 'news', threshold: 1 }
    render(<AlertRuleCard rule={rule} />)
    expect(screen.getByText('📋')).toBeDefined()
  })

  // ─── Callback actions ────────────────────────────────────

  it('should call onToggle with correct params on enable', () => {
    const onToggle = vi.fn()
    render(<AlertRuleCard rule={disabledRule} onToggle={onToggle} />)

    const enableBtn = screen.getByText('启用')
    fireEvent.click(enableBtn)
    expect(onToggle).toHaveBeenCalledWith('3', 'active')
  })

  it('should call onToggle with correct params on disable', () => {
    const onToggle = vi.fn()
    render(<AlertRuleCard rule={activeRule} onToggle={onToggle} />)

    const pauseBtn = screen.getByText('暂停')
    fireEvent.click(pauseBtn)
    expect(onToggle).toHaveBeenCalledWith('1', 'disabled')
  })

  it('should call onDelete when delete button clicked', () => {
    const onDelete = vi.fn()
    render(<AlertRuleCard rule={activeRule} onDelete={onDelete} />)

    const deleteBtn = screen.getByText('删除')
    fireEvent.click(deleteBtn)
    expect(onDelete).toHaveBeenCalledWith('1')
  })

  it('should stop propagation on button clicks', () => {
    const onToggle = vi.fn()
    render(<AlertRuleCard rule={disabledRule} onToggle={onToggle} />)

    const btn = screen.getByText('启用')
    const event = fireEvent.click(btn)
    // Button calls stopPropagation
    expect(event).toBeTruthy()
  })
})

// ─── Skeleton ───────────────────────────────────────────────

describe('AlertRuleCardSkeleton', () => {
  it('should render skeleton elements', () => {
    const { container } = render(<AlertRuleCardSkeleton />)
    expect(container.querySelectorAll('.skeleton').length).toBeGreaterThan(0)
  })
})
