import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import TimeSeriesSplit
import mlflow
import mlflow.pytorch
from datetime import datetime
import json
import os
from pathlib import Path

class LSTMModel(nn.Module):
    """LSTM模型用于价格预测"""
    
    def __init__(self, input_size, hidden_size, num_layers, output_size, dropout=0.2):
        super(LSTMModel, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0,
            bidirectional=True
        )
        
        self.fc = nn.Sequential(
            nn.Linear(hidden_size * 2, hidden_size),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_size, output_size)
        )
        
        self.attention = nn.Sequential(
            nn.Linear(hidden_size * 2, 1),
            nn.Softmax(dim=1)
        )
    
    def forward(self, x):
        # x shape: (batch_size, seq_len, input_size)
        lstm_out, (hidden, cell) = self.lstm(x)
        
        # 注意力机制
        attention_weights = self.attention(lstm_out)
        context_vector = torch.sum(attention_weights * lstm_out, dim=1)
        
        # 全连接层
        output = self.fc(context_vector)
        return output

class MarketDataset:
    """市场数据集"""
    
    def __init__(self, data_path, seq_length=60, forecast_horizon=5):
        self.seq_length = seq_length
        self.forecast_horizon = forecast_horizon
        self.data = self.load_data(data_path)
        self.scaler = StandardScaler()
        
    def load_data(self, data_path):
        """加载市场数据"""
        # 这里应该从数据库或API获取数据
        # 暂时使用模拟数据
        dates = pd.date_range(start='2023-01-01', end='2024-01-01', freq='H')
        n_samples = len(dates)
        
        # 模拟特征：价格、成交量、波动率等
        data = pd.DataFrame({
            'timestamp': dates,
            'price': np.cumsum(np.random.randn(n_samples) * 0.01) + 100,
            'volume': np.random.exponential(1000, n_samples),
            'volatility': np.random.uniform(0.01, 0.05, n_samples),
            'spread': np.random.uniform(0.001, 0.01, n_samples),
            'sentiment': np.random.uniform(-1, 1, n_samples)
        })
        
        data.set_index('timestamp', inplace=True)
        return data
    
    def prepare_features(self):
        """准备特征"""
        features = self.data.copy()
        
        # 技术指标
        features['price_ma_5'] = features['price'].rolling(5).mean()
        features['price_ma_20'] = features['price'].rolling(20).mean()
        features['price_std_20'] = features['price'].rolling(20).std()
        features['volume_ma_5'] = features['volume'].rolling(5).mean()
        
        # 价格变化
        features['price_return_1'] = features['price'].pct_change(1)
        features['price_return_5'] = features['price'].pct_change(5)
        features['price_return_20'] = features['price'].pct_change(20)
        
        # 波动率指标
        features['volatility_ma_20'] = features['volatility'].rolling(20).mean()
        
        # 填充缺失值
        features = features.fillna(method='ffill').fillna(method='bfill')
        
        return features
    
    def create_sequences(self):
        """创建序列数据"""
        features = self.prepare_features()
        
        # 标准化
        feature_cols = [col for col in features.columns if col != 'price']
        features_scaled = self.scaler.fit_transform(features[feature_cols])
        
        X, y = [], []
        for i in range(len(features) - self.seq_length - self.forecast_horizon):
            # 输入序列
            seq_x = features_scaled[i:i + self.seq_length]
            
            # 输出：未来N个时间点的价格变化
            future_prices = features['price'].iloc[i + self.seq_length:i + self.seq_length + self.forecast_horizon].values
            current_price = features['price'].iloc[i + self.seq_length - 1]
            price_changes = (future_prices - current_price) / current_price
            
            X.append(seq_x)
            y.append(price_changes)
        
        return np.array(X), np.array(y)

def train_model(config):
    """训练模型"""
    
    # 设置MLflow
    mlflow.set_tracking_uri("http://localhost:5000")
    mlflow.set_experiment("quant-trading-lstm")
    
    with mlflow.start_run():
        # 记录参数
        mlflow.log_params(config)
        
        # 创建数据集
        dataset = MarketDataset(
            data_path="data/market_data.csv",
            seq_length=config['seq_length'],
            forecast_horizon=config['forecast_horizon']
        )
        
        X, y = dataset.create_sequences()
        
        # 划分训练集和测试集
        tscv = TimeSeriesSplit(n_splits=5)
        for train_idx, val_idx in tscv.split(X):
            X_train, X_val = X[train_idx], X[val_idx]
            y_train, y_val = y[train_idx], y[val_idx]
            
            # 转换为PyTorch张量
            X_train_tensor = torch.FloatTensor(X_train)
            y_train_tensor = torch.FloatTensor(y_train)
            X_val_tensor = torch.FloatTensor(X_val)
            y_val_tensor = torch.FloatTensor(y_val)
            
            # 创建数据加载器
            train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
            val_dataset = TensorDataset(X_val_tensor, y_val_tensor)
            
            train_loader = DataLoader(
                train_dataset,
                batch_size=config['batch_size'],
                shuffle=True
            )
            
            val_loader = DataLoader(
                val_dataset,
                batch_size=config['batch_size'],
                shuffle=False
            )
            
            # 创建模型
            input_size = X_train.shape[2]
            model = LSTMModel(
                input_size=input_size,
                hidden_size=config['hidden_size'],
                num_layers=config['num_layers'],
                output_size=config['forecast_horizon'],
                dropout=config['dropout']
            )
            
            # 定义损失函数和优化器
            criterion = nn.MSELoss()
            optimizer = optim.Adam(
                model.parameters(),
                lr=config['learning_rate'],
                weight_decay=config['weight_decay']
            )
            
            scheduler = optim.lr_scheduler.ReduceLROnPlateau(
                optimizer,
                mode='min',
                factor=0.5,
                patience=10,
                verbose=True
            )
            
            # 训练循环
            best_val_loss = float('inf')
            for epoch in range(config['epochs']):
                # 训练阶段
                model.train()
                train_loss = 0
                for batch_x, batch_y in train_loader:
                    optimizer.zero_grad()
                    outputs = model(batch_x)
                    loss = criterion(outputs, batch_y)
                    loss.backward()
                    torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
                    optimizer.step()
                    train_loss += loss.item()
                
                avg_train_loss = train_loss / len(train_loader)
                
                # 验证阶段
                model.eval()
                val_loss = 0
                with torch.no_grad():
                    for batch_x, batch_y in val_loader:
                        outputs = model(batch_x)
                        loss = criterion(outputs, batch_y)
                        val_loss += loss.item()
                
                avg_val_loss = val_loss / len(val_loader)
                scheduler.step(avg_val_loss)
                
                # 记录指标
                mlflow.log_metric("train_loss", avg_train_loss, step=epoch)
                mlflow.log_metric("val_loss", avg_val_loss, step=epoch)
                
                print(f"Epoch {epoch+1}/{config['epochs']}, "
                      f"Train Loss: {avg_train_loss:.6f}, "
                      f"Val Loss: {avg_val_loss:.6f}")
                
                # 保存最佳模型
                if avg_val_loss < best_val_loss:
                    best_val_loss = avg_val_loss
                    torch.save({
                        'epoch': epoch,
                        'model_state_dict': model.state_dict(),
                        'optimizer_state_dict': optimizer.state_dict(),
                        'train_loss': avg_train_loss,
                        'val_loss': avg_val_loss,
                        'scaler': dataset.scaler,
                        'config': config
                    }, f"models/lstm_best_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pth")
                    
                    mlflow.log_metric("best_val_loss", best_val_loss)
            
            # 保存最终模型到MLflow
            mlflow.pytorch.log_model(model, "model")
            
            # 保存scaler
            scaler_path = "models/scaler.pkl"
            import joblib
            joblib.dump(dataset.scaler, scaler_path)
            mlflow.log_artifact(scaler_path)
            
            print(f"训练完成，最佳验证损失: {best_val_loss:.6f}")
            
            return model, dataset.scaler

if __name__ == "__main__":
    # 配置参数
    config = {
        'seq_length': 60,
        'forecast_horizon': 5,
        'hidden_size': 128,
        'num_layers': 2,
        'dropout': 0.2,
        'batch_size': 32,
        'learning_rate': 0.001,
        'weight_decay': 1e-5,
        'epochs': 100
    }
    
    # 创建模型目录
    Path("models").mkdir(exist_ok=True)
    
    # 训练模型
    model, scaler = train_model(config)
    
    print("模型训练完成并保存到MLflow")