import { useEffect, useRef, useState, useCallback } from 'react';

// ─── Types ───────────────────────────────────────────────────

export interface WSQuoteUpdate {
  symbol: string;
  price: number;
  change: number;
  changePercent: number;
  volume: number;
  timestamp: string;
}

export interface WSMarketStatus {
  type: 'market_status';
  status: 'open' | 'closed' | 'pre-market' | 'after-hours';
  message: string;
}

export type WSMessage =
  | { type: 'quote_update'; data: WSQuoteUpdate }
  | { type: 'market_status'; data: WSMarketStatus }
  | { type: 'alert_triggered'; data: { alertId: string; message: string } }
  | { type: 'news_alert'; data: { id: string; title: string } };

interface UseWebSocketOptions {
  symbols?: string[];
  onQuoteUpdate?: (quote: WSQuoteUpdate) => void;
  onMarketStatus?: (status: WSMarketStatus) => void;
  onAlertTriggered?: (data: { alertId: string; message: string }) => void;
  onNewsAlert?: (data: { id: string; title: string }) => void;
}

interface UseWebSocketReturn {
  connected: boolean;
  quotes: Record<string, WSQuoteUpdate>;
  marketStatus: 'open' | 'closed' | 'pre-market' | 'after-hours' | null;
  lastMessage: WSMessage | null;
  reconnect: () => void;
}

const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8001/ws/market';
const RECONNECT_BASE_MS = 2000;
const RECONNECT_MAX_MS = 30000;

// ─── Hook ────────────────────────────────────────────────────

export function useWebSocket(options: UseWebSocketOptions = {}): UseWebSocketReturn {
  const {
    symbols,
    onQuoteUpdate,
    onMarketStatus,
    onAlertTriggered,
    onNewsAlert,
  } = options;

  const [connected, setConnected] = useState(false);
  const [quotes, setQuotes] = useState<Record<string, WSQuoteUpdate>>({});
  const [marketStatus, setMarketStatus] = useState<
    'open' | 'closed' | 'pre-market' | 'after-hours' | null
  >(null);
  const [lastMessage, setLastMessage] = useState<WSMessage | null>(null);

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimerRef = useRef<ReturnType<typeof setTimeout>>();
  const reconnectAttemptsRef = useRef(0);
  const optionsRef = useRef(options);

  // Keep options ref in sync
  optionsRef.current = options;

  const connect = useCallback(() => {
    // Clean up existing connection
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }

    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;

    ws.onopen = () => {
      setConnected(true);
      reconnectAttemptsRef.current = 0;

      // Subscribe to symbols
      if (optionsRef.current.symbols?.length) {
        ws.send(
          JSON.stringify({
            action: 'subscribe',
            symbols: optionsRef.current.symbols,
          })
        );
      }
    };

    ws.onmessage = (event) => {
      try {
        const msg: WSMessage = JSON.parse(event.data);
        setLastMessage(msg);

        switch (msg.type) {
          case 'quote_update':
            setQuotes((prev) => ({
              ...prev,
              [msg.data.symbol]: msg.data,
            }));
            optionsRef.current.onQuoteUpdate?.(msg.data);
            break;

          case 'market_status':
            setMarketStatus(msg.data.status);
            optionsRef.current.onMarketStatus?.(msg.data);
            break;

          case 'alert_triggered':
            optionsRef.current.onAlertTriggered?.(msg.data);
            break;

          case 'news_alert':
            optionsRef.current.onNewsAlert?.(msg.data);
            break;
        }
      } catch (e) {
        console.warn('[WS] Failed to parse message:', e);
      }
    };

    ws.onclose = () => {
      setConnected(false);

      // Exponential backoff reconnect
      const attempt = reconnectAttemptsRef.current++;
      const delay = Math.min(
        RECONNECT_BASE_MS * Math.pow(2, attempt),
        RECONNECT_MAX_MS
      );

      reconnectTimerRef.current = setTimeout(() => {
        connect();
      }, delay);
    };

    ws.onerror = () => {
      // onclose will fire after onerror
    };
  }, []);

  const reconnect = useCallback(() => {
    reconnectAttemptsRef.current = 0;
    if (reconnectTimerRef.current) {
      clearTimeout(reconnectTimerRef.current);
    }
    connect();
  }, [connect]);

  useEffect(() => {
    connect();

    return () => {
      if (reconnectTimerRef.current) {
        clearTimeout(reconnectTimerRef.current);
      }
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
    };
  }, [connect]);

  useEffect(() => {
    if (connected && wsRef.current && symbols?.length) {
      wsRef.current.send(
        JSON.stringify({
          action: 'subscribe',
          symbols,
        })
      );
    }
  }, [connected, symbols]);

  return {
    connected,
    quotes,
    marketStatus,
    lastMessage,
    reconnect,
  };
}
