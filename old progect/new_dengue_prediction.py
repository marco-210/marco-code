# === 基础依赖导入 ===
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import shap
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import RobustScaler

# === TensorFlow标准导入 ===
import tensorflow as tf
from tensorflow.keras import models, layers, callbacks

# === 数据生成模块 ===
def generate_simulated_data():
    """生成标准化模拟数据集"""
    dates = pd.date_range(start='2010-01', end='2023-12', freq='M')
    countries = ['Thailand', 'Malaysia'] * (len(dates)//2)
    
    # 生成特征数据
    data = pd.DataFrame({
        'date': dates,
        'country': countries,
        'temperature': np.random.normal(28, 2, len(dates)),
        'rainfall': np.random.gamma(3, 50, len(dates)),
        'mobility': np.random.uniform(0.5, 1.0, len(dates)),
        'cases': np.random.poisson(50, len(dates))
    })
    
    # 生成爆发标签（过去3个月平均病例>60）
    data['3m_avg'] = data.groupby('country')['cases'].transform(
        lambda x: x.rolling(window=3).mean()
    )
    data['outbreak'] = (data['3m_avg'] > 60).astype(int)
    return data.dropna()

# === 数据预处理模块 ===
def prepare_sequences(data, window_size=3):
    """时间序列窗口处理"""
    features = ['temperature', 'rainfall', 'mobility', 'cases']
    
    # 数据标准化
    scaler = RobustScaler()
    scaled_data = scaler.fit_transform(data[features])
    
    # 构建序列数据
    sequences, labels = [], []
    for country in data['country'].unique():
        country_data = data[data['country'] == country]
        country_scaled = scaled_data[data['country'] == country]
        
        for i in range(len(country_scaled) - window_size):
            sequences.append(country_scaled[i:i+window_size])
            labels.append(country_data['outbreak'].iloc[i+window_size])
    
    return np.array(sequences), np.array(labels), scaler

# === 模型构建模块 ===
def build_lstm_model(input_shape):
    """构建LSTM神经网络架构"""
    model = models.Sequential([
        layers.LSTM(64, return_sequences=True, input_shape=input_shape),
        layers.Dropout(0.3),
        layers.LSTM(32),
        layers.Dense(1, activation='sigmoid')
    ])
    
    model.compile(
        optimizer='adam',
        loss='binary_crossentropy',
        metrics=[
            'accuracy',
            tf.keras.metrics.Precision(name='precision'),
            tf.keras.metrics.Recall(name='recall')
        ]
    )
    return model

# === 可视化模块 ===
def visualize_training(history):
    """绘制训练过程曲线"""
    plt.figure(figsize=(12, 5))
    
    # 损失曲线
    plt.subplot(1, 2, 1)
    plt.plot(history.history['loss'], label='Training Loss')
    plt.plot(history.history['val_loss'], label='Validation Loss')
    plt.title('Loss Curves')
    plt.xlabel('Epoch')
    plt.legend()
    
    # Recall曲线
    plt.subplot(1, 2, 2)
    plt.plot(history.history['recall'], label='Training Recall')
    plt.plot(history.history['val_recall'], label='Validation Recall')
    plt.title('Recall Curves')
    plt.xlabel('Epoch')
    plt.legend()
    
    plt.tight_layout()
    plt.savefig('training_curves.png')
    plt.close()

# === 主程序 ===
def main():
    print("=== 数据准备阶段 ===")
    data = generate_simulated_data()
    X, y, scaler = prepare_sequences(data)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    print("\n=== 模型构建阶段 ===")
    model = build_lstm_model((X_train.shape[1], X_train.shape[2]))
    model.summary()
    
    print("\n=== 模型训练阶段 ===")
    history = model.fit(
        X_train, y_train,
        epochs=50,
        batch_size=32,
        validation_split=0.2,
        callbacks=[
            callbacks.EarlyStopping(patience=5, restore_best_weights=True),
            callbacks.ModelCheckpoint('best_model.h5', save_best_only=True)
        ],
        verbose=1
    )
    
    print("\n=== 模型评估阶段 ===")
    loss, accuracy, precision, recall = model.evaluate(X_test, y_test)
    print(f"测试集评估结果：准确率={accuracy:.2f}, 精确率={precision:.2f}, 召回率={recall:.2f}")
    
    visualize_training(history)
    
    print("\n=== 特征重要性分析 ===")
    explainer = shap.DeepExplainer(model, X_train[:100])
    shap_values = explainer.shap_values(X_test[:10])
    
    plt.figure(figsize=(10, 6))
    shap.summary_plot(shap_values, X_test[:10], 
                     feature_names=['温度', '降雨量', '人口流动', '历史病例'])
    plt.savefig('feature_importance.png')

if __name__ == "_main_":
    main()
    print("\n=== 系统运行完成 ===")
    print("生成文件清单：")
    print("- training_curves.png : 训练过程可视化")
    print("- feature_importance.png : 特征影响分析")
    print("- best_model.h5 : 最优模型权重")