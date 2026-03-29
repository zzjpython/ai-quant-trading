export interface MarketData {
  timestamp: Date;
  marketId: string;
  question: string;
  outcomes: Outcome[];
  volume: number;
  liquidity: number;
  bestBid?: number;
  bestAsk?: number;
  lastPrice?: number;
  probability?: number;
  resolutionDate?: Date;
}

export interface Outcome {
  id: string;
  name: string;
  probability: number;
  price: number;
  volume: number;
}

export interface OrderBook {
  bids: Order[];
  asks: Order[];
  timestamp: Date;
}

export interface Order {
  price: number;
  amount: number;
  timestamp: Date;
}

export interface Trade {
  id: string;
  marketId: string;
  outcomeId: string;
  side: 'buy' | 'sell';
  price: number;
  amount: number;
  timestamp: Date;
  taker: string;
  maker?: string;
}

export interface MarketMetrics {
  volatility: number;
  spread: number;
  depth: number;
  volume24h: number;
  trades24h: number;
  uniqueTraders: number;
}