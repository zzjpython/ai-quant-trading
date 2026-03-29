export type StrategyType = 
  | 'trend_following'
  | 'mean_reversion'
  | 'arbitrage'
  | 'market_making'
  | 'event_driven'
  | 'ml_predictive';

export type ModelType =
  | 'lstm'
  | 'transformer'
  | 'xgboost'
  | 'random_forest'
  | 'graph_neural_network'
  | 'ensemble';

export interface StrategyConfig {
  id: string;
  name: string;
  type: StrategyType;
  modelType?: ModelType;
  enabled: boolean;
  parameters: Record<string, any>;
  riskParameters: RiskParameters;
  tradingHours?: TradingHours;
  maxPositionSize: number;
  maxDailyLoss: number;
  minConfidence: number;
}

export interface RiskParameters {
  maxDrawdown: number; // 最大回撤限制
  stopLoss: number; // 止损比例
  takeProfit: number; // 止盈比例
  maxPositionConcentration: number; // 最大仓位集中度
  maxLeverage: number; // 最大杠杆
  varLimit: number; // VaR限制
}

export interface TradingHours {
  start: string; // HH:MM格式
  end: string; // HH:MM格式
  timezone: string;
  excludeWeekends: boolean;
}

export interface StrategyPerformance {
  strategyId: string;
  period: {
    start: Date;
    end: Date;
  };
  returns: number;
  sharpeRatio: number;
  sortinoRatio: number;
  maxDrawdown: number;
  winRate: number;
  profitFactor: number;
  totalTrades: number;
  winningTrades: number;
  losingTrades: number;
  averageWin: number;
  averageLoss: number;
  volatility: number;
}

export interface ModelMetrics {
  modelId: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1Score: number;
  mse?: number;
  mae?: number;
  r2?: number;
  trainingTime: number;
  inferenceTime: number;
  lastTrainingDate: Date;
}

export interface BacktestResult {
  id: string;
  strategyId: string;
  period: {
    start: Date;
    end: Date;
  };
  initialCapital: number;
  finalCapital: number;
  totalReturn: number;
  annualizedReturn: number;
  sharpeRatio: number;
  maxDrawdown: number;
  winRate: number;
  totalTrades: number;
  trades: TradeSignal[];
  equityCurve: EquityPoint[];
  metrics: StrategyPerformance;
}

export interface EquityPoint {
  timestamp: Date;
  equity: number;
  drawdown: number;
}