import tensorflow as tf
print(f"TensorFlow版本: {tf.__version__}")
print(f"Keras可用性测试: {hasattr(tf, 'keras')}")
print(f"LSTM层测试: {tf.keras.layers.LSTM is not None}")