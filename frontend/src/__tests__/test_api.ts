/**
 * Tests for the API client — verifies URL construction, HTTP methods,
 * error handling, and ApiError.
 */
import { describe, it, expect, vi, beforeEach } from 'vitest'
import * as api from '../services/api'

const mockFetch = vi.fn()
global.fetch = mockFetch as unknown as typeof fetch

beforeEach(() => {
  mockFetch.mockReset()
  mockFetch.mockResolvedValue({
    ok: true,
    status: 200,
    json: async () => ({}),
    text: async () => '{}',
  })
})

// ─── Market / Quotes ────────────────────────────────────────

describe('getQuote', () => {
  it('should call /api/stocks/{symbol}', async () => {
    await api.getQuote('NVDA').catch(() => {})
    expect(mockFetch).toHaveBeenCalledWith(
      '/api/stocks/NVDA',
      expect.objectContaining({ headers: expect.any(Object) })
    )
  })
})

describe('getQuotes', () => {
  it('should call batch endpoint', async () => {
    await api.getQuotes(['NVDA', 'MU']).catch(() => {})
    expect(mockFetch).toHaveBeenCalledWith(
      '/api/stocks/batch?symbols=NVDA,MU',
      expect.objectContaining({ headers: expect.any(Object) })
    )
  })
})

// ─── Portfolio ──────────────────────────────────────────────

describe('getPortfolioSummary', () => {
  it('should call /api/portfolio/summary', async () => {
    await api.getPortfolioSummary().catch(() => {})
    expect(mockFetch).toHaveBeenCalledWith(
      '/api/portfolio/summary',
      expect.any(Object)
    )
  })
})

describe('getPositions', () => {
  it('should call /api/portfolio', async () => {
    await api.getPositions().catch(() => {})
    expect(mockFetch).toHaveBeenCalledWith(
      '/api/portfolio',
      expect.any(Object)
    )
  })
})

describe('addPosition', () => {
  it('should POST to /api/portfolio', async () => {
    const input = { symbol: 'NVDA', shares: 100, avgCost: 120 }
    await api.addPosition(input).catch(() => {})
    expect(mockFetch).toHaveBeenCalledWith(
      '/api/portfolio',
      expect.objectContaining({ method: 'POST' })
    )
  })
})

describe('updatePosition', () => {
  it('should PUT /api/portfolio/{id}', async () => {
    await api.updatePosition('1', { shares: 200 }).catch(() => {})
    expect(mockFetch).toHaveBeenCalledWith(
      '/api/portfolio/1',
      expect.objectContaining({ method: 'PUT' })
    )
  })
})

describe('deletePosition', () => {
  it('should DELETE /api/portfolio/{id}', async () => {
    await api.deletePosition('1')
    expect(mockFetch).toHaveBeenCalledWith(
      '/api/portfolio/1',
      expect.objectContaining({ method: 'DELETE' })
    )
  })
})

// ─── Alerts ─────────────────────────────────────────────────

describe('getAlertRules', () => {
  it('should call /api/alerts', async () => {
    await api.getAlertRules().catch(() => {})
    expect(mockFetch).toHaveBeenCalledWith('/api/alerts', expect.any(Object))
  })
})

describe('createAlertRule', () => {
  it('should POST to /api/alerts', async () => {
    const input = {
      symbol: 'NVDA', type: 'price' as const, condition: 'above',
      threshold: 150, message: 'Price alert',
    }
    await api.createAlertRule(input).catch(() => {})
    expect(mockFetch).toHaveBeenCalledWith(
      '/api/alerts',
      expect.objectContaining({ method: 'POST' })
    )
  })
})

describe('deleteAlertRule', () => {
  it('should DELETE /api/alerts/{id}', async () => {
    await api.deleteAlertRule('1').catch(() => {})
    expect(mockFetch).toHaveBeenCalledWith(
      '/api/alerts/1',
      expect.objectContaining({ method: 'DELETE' })
    )
  })
})

describe('toggleAlertRule', () => {
  it('should PATCH /api/alerts/{id}', async () => {
    await api.toggleAlertRule('1', 'disabled').catch(() => {})
    expect(mockFetch).toHaveBeenCalledWith(
      '/api/alerts/1',
      expect.objectContaining({ method: 'PATCH' })
    )
  })
})

// ─── Reports ────────────────────────────────────────────────

describe('getReports', () => {
  it('should call /api/reports', async () => {
    await api.getReports().catch(() => {})
    expect(mockFetch).toHaveBeenCalledWith('/api/reports', expect.any(Object))
  })
})

describe('generateReport', () => {
  it('should POST to /api/reports/generate', async () => {
    await api.generateReport('daily').catch(() => {})
    expect(mockFetch).toHaveBeenCalledWith(
      '/api/reports/generate',
      expect.objectContaining({ method: 'POST' })
    )
  })
})

// ─── ApiError ───────────────────────────────────────────────

describe('ApiError', () => {
  it('should set name and status', () => {
    const err = new api.ApiError('Not found', 404)
    expect(err.name).toBe('ApiError')
    expect(err.status).toBe(404)
    expect(err.message).toBe('Not found')
  })

  it('should be instance of Error', () => {
    const err = new api.ApiError('test', 500)
    expect(err).toBeInstanceOf(Error)
  })

  it('should be instance of ApiError', () => {
    const err = new api.ApiError('test', 500)
    expect(err).toBeInstanceOf(api.ApiError)
  })
})

// ─── Error handling ─────────────────────────────────────────

describe('request error handling', () => {
  it('should throw ApiError on non-ok response', async () => {
    mockFetch.mockResolvedValue({
      ok: false,
      status: 500,
      json: async () => ({}),
      text: async () => 'Internal Server Error',
    })
    await expect(api.getAlertRules()).rejects.toThrow(api.ApiError)
  })

  it('should throw ApiError on 404', async () => {
    mockFetch.mockResolvedValue({
      ok: false,
      status: 404,
      json: async () => ({}),
      text: async () => 'Not Found',
    })
    await expect(api.getReports()).rejects.toThrow(api.ApiError)
  })

  it('should include Content-Type header', async () => {
    await api.getQuote('NVDA').catch(() => {})
    expect(mockFetch).toHaveBeenCalledWith(
      expect.any(String),
      expect.objectContaining({
        headers: expect.objectContaining({ 'Content-Type': 'application/json' }),
      })
    )
  })
})
