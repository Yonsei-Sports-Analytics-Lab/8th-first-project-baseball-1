from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, Masking
from tensorflow.keras.optimizers import Adam

def build_lstm_model(time_steps, n_features, n_classes, learning_rate=0.001):
    """
    LSTM 모델을 생성하고 컴파일하여 반환하는 함수
    """
    model = Sequential([
        Masking(mask_value=0.0, input_shape=(time_steps, n_features)),
        LSTM(64, activation='tanh', return_sequences=True),
        Dropout(0.2),
        LSTM(32, activation='tanh', return_sequences=True),
        Dropout(0.2),
        Dense(n_classes, activation='softmax')
    ])
    
    model.compile(
        optimizer=Adam(learning_rate=learning_rate), 
        loss='categorical_crossentropy', 
        metrics=['accuracy']
    )
    
    return model