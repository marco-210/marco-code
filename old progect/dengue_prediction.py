import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import RobustScaler
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, callbacks
import matplotlib.pyplot as plt
import shap

def load_data():
    """生成模拟数据集"""
    dates = pd.date_range(start='2010-01', end='2023-12', freq='M')
    countries = ['Thailand', 'Malaysia'] * (len(dates)//2)
    np.random.seed(42)
    
    data = pd.DataFrame({
        'date': dates,
        'country': countries,
        'temperature': np.random.normal(28, 2, len(dates)),
        'rainfall': np.random.gamma(3, 50, len(dates)),
        'mobility': np.random.uniform(0.5, 1.0, len(dates)),
        'cases': np.random.poisson(50, len(dates))
    })
    
    # 生成爆发标签
    data['3m_avg'] = data.groupby('country')['cases'].transform(
        lambda x: x.rolling(3).mean()
    )
    data['outbreak'] = (data['3m_avg'] > 60).astype(int)
    return data.dropna()
# === 数据预处理模块 ===
def preprocess_data(data, window_size=3):
    """时间序列窗口处理"""
    features = ['temperature', 'rainfall', 'mobility', 'cases']
    
    # 标准化
    scaler = RobustScaler()
    data[features] = scaler.fit_transform(data[features])
    
    # 生成序列数据
    X, y = [], []
    for country in data['country'].unique():
        country_data = data[data['country'] == country].sort_values('date')
        for i in range(len(country_data) - window_size):
            X.append(country_data[features].iloc[i:i+window_size].values)
            y.append(country_data['outbreak'].iloc[i+window_size])
    
    return np.array(X), np.array(y), scaler

# === 模型构建 ===
def build_lstm_model(input_shape):
    model = keras.Sequential([
        layers.LSTM(64, return_sequences=True, input_shape=input_shape),
        layers.Dropout(0.3),
        layers.LSTM(32),
        layers.Dense(1, activation='sigmoid')
    ])
    
    model.compile(
        optimizer='adam',
        loss='binary_crossentropy',
        metrics=['accuracy', 
                tf.keras.metrics.Precision(name='precision'),
                tf.keras.metrics.Recall(name='recall')]
    )
    return model

# === 可视化模块 ===
def plot_training_history(history):
    """绘制训练曲线"""
    plt.figure(figsize=(12, 4))
    
    plt.subplot(1, 2, 1)
    plt.plot(history.history['loss'], label='Train Loss')
    plt.plot(history.history['val_loss'], label='Validation Loss')
    plt.title('Training History - Loss')
    plt.legend()
    
    plt.subplot(1, 2, 2)
    plt.plot(history.history['recall'], label='Train Recall')
    plt.plot(history.history['val_recall'], label='Validation Recall')
    plt.title('Training History - Recall')
    plt.legend()
    
    plt.tight_layout()
    plt.savefig('training_history.png')
    plt.close()

# === 主程序 ===
def main():
    # 1. 加载数据
    print("正在加载数据...")
    data = load_data()
    
    # 2. 预处理
    print("正在预处理数据...")
    X, y, scaler = preprocess_data(data)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42)
    
    # 3. 构建模型
    print("正在构建模型...")
    model = build_lstm_model((X_train.shape[1], X_train.shape[2]))
    model.summary()
    
    # 4. 训练模型
    print("开始训练...")
    callbacks = [
        EarlyStopping(patience=5, restore_best_weights=True),
        ModelCheckpoint('best_model.h5', save_best_only=True)
    ]
    
    history = model.fit(
        X_train, y_train,
        epochs=50,
        batch_size=32,
        validation_split=0.2,
        callbacks=callbacks,
        verbose=1
    )
    
    # 5. 评估模型
    print("评估模型...")
    model.evaluate(X_test, y_test)
    
    # 6. 可视化
    plot_training_history(history)
    
    # 7. 解释模型（SHAP）
    print("生成解释...")
    explainer = shap.DeepExplainer(model, X_train[:100])
    shap_values = explainer.shap_values(X_test[:10])
    
    plt.figure()
    shap.summary_plot(shap_values, X_test[:10], 
                     feature_names=['温度', '降雨量', '人口流动', '病例数'])
    plt.savefig('feature_importance.png')
    
    print("=== 执行完成 ===")
    print("生成文件：")
    print("- training_history.png: 训练过程曲线")
    print("- feature_importance.png: 特征重要性分析")
    print("- best_model.h5: 最佳模型权重")

if __name__ == "_main_":
    print(f"TensorFlow版本验证: {tf._version_}")
    print(f"Keras模块验证: {keras._version_}")
    main()