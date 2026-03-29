export type OrderType = 'market' | 'limit' | 'stop' | 'stop_limit';
export type OrderSide = 'buy' | 'sell';
export type OrderStatus = 'pending' | 'open' | 'filled' | 'cancelled' | 'rejected';

export interface Order {
  id: string;
  userId: string;
  marketId: string;
  outcomeId: string;
  side: OrderSide;
  type: OrderType;
  price?: number;
  amount: number;
  filledAmount: number;
  status: OrderStatus;
  createdAt: Date;
  updatedAt: Date;
  expiresAt?: Date;
  clientOrderId?: string;
}

export interface TradeSignal {
  id: string;
  strategyId: string;
  marketId: string;
  outcomeId: string;
  side: OrderSide;
  confidence: number; // 0-1
  expectedPrice: number;
  expectedReturn: number;
  riskScore: number; // 0-1, 越高风险越大
  timestamp: Date;
  metadata?: Record<string, any>;
}

export interface Position {
  id: string;
  userId: string;
  marketId: string;
  outcomeId: string;
  amount: number;
  averagePrice: number;
  unrealizedPnl: number;
  realizedPnl: number;
  createdAt: Date;
  updatedAt: Date;
}

export interface Portfolio {
  userId: string;
  totalValue: number;
  cash: number;
  positions: Position[];
  dailyPnl: number;
  totalPnl: number;
  sharpeRatio?: number;
  maxDrawdown?: number;
  volatility?: number;
}

export interface RiskMetrics {
  var95: number; // 95% VaR
  expectedShortfall: number;
  concentrationRisk: number; // 0-1
  liquidityRisk: number; // 0-1
  leverage: number;
  marginUsage: number; // 0-1
}