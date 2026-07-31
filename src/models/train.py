import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
import numpy as np
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping
from tensorflow.keras.preprocessing.sequence import pad_sequences
from sklearn.utils import class_weight
from sklearn.utils.class_weight import compute_class_weight
from src.models.lstm_classifier import build_lstm_model
from pathlib import Path
import pandas as pd
from datetime import datetime
# from src.preprocessing.data_loader import load_data  <- 전처리된 데이터를 불러오는 함수라 가정
# from src.utils.training_utils import compute_sample_weights <- 가중치 계산 함수라 가정


'''
lstm 학습 함수
입력 데이터 차원: (경기 수, 투구 수, input 속성 개수)
정답 데이터 차원: (경기 수, 투구 수, output 속성 개수)
- train_name: train dataset 파일 이름(확장자 포함)
- test_anem: test dataset 파일 이름(확장자 포함)
- custom_weight: 특정 구종에 대한 loss 가중치를 넣고 싶은 경우 True. default 상태는 False
- weight_list: custom_weight가 True인 경우 넣을 가중치 딕셔너리. key값은 구종, value는 넣고 싶은 가중치를 넣으면 됨
- 주의할 점: Train 데이터와 Test 데이터의 구종 종류는 같아야 하며, 
'''
def lstm_train(train_name:str, test_name:str, load_model_name = None, custom_weight = False, weight_dict = None):
    if weight_dict is None:
        weight_dict = {}
    
    # 0. 학습 시간 기록
    now_time = datetime.now()
    custom_str = now_time.strftime("%y%m%d_%H-%M")

    # 1. 데이터 로드 (X_train, Y_train, X_test, Y_test 등)
    # Train, Test csv 읽기
    train_path = Path(__file__).resolve().parent.parent.parent / 'data' / 'processed' / train_name
    train_df = pd.read_csv(train_path)
    test_path = Path(__file__).resolve().parent.parent.parent / 'data' / 'processed' / test_name
    test_df = pd.read_csv(test_path)

    # Train, Test 데이터 속 구종 종류 확인
    print('Train 데이터와 Test 데이터 속 구종 종류를 확인하겠습니다.\n두 데이터의 구종 종류가 다를 경우 프로그램을 종료합니다.')

    # Train 데이터 속 구종 종류 확인
    if (train_df['pitch_type'].isnull().values.any()):
        print("구종에 nan이 발견되었습니다.\n프로그램을 종료합니다.")
        return None
    train_pitch_type_np = train_df['pitch_type'].unique()

    # Test 데이터 속 구종 종류 확인
    if (test_df['pitch_type'].isnull().values.any()):
        print("Test 데이터에 nan이 발견되어 제거합니다.")
        test_df = test_df.dropna(subset=['pitch_type'])
    test_pitch_type_np = test_df['pitch_type'].unique()

    if (set(train_pitch_type_np) == set(test_pitch_type_np)):
        print(f"두 데이터셋의 구종이 동일합니다.\n발견된 구종: {train_pitch_type_np}")
    else:
        print(f"두 데이터셋의 구종이 다릅니다.\nTrain: {train_pitch_type_np}\nTest: {test_pitch_type_np}\n프로그램을 종료합니다.")
        return None

    pitch_type_np = train_pitch_type_np
    pitch_type_num = train_df['pitch_type'].nunique()

    # Input, Output에 넣을 차원의 속성 정의
    pitch_type_attributes = ['pitch_'+pitch_type_np[i] for i in range(pitch_type_num)]
    prev_type_attributes = ['prev_pitch_'+pitch_type_np[i] for i in range(pitch_type_num)]
    prev_attributes = prev_type_attributes + ['prev_result_ball', 'prev_result_strike']
    batter_attributes = ['batter_side'] + ['OPS%_'+pitch_type_np[i] for i in range(pitch_type_num)]
    input_dimensions = ['pressure', 'ball_weight', 'strike_weight', 'outs_ratio', 'runner_on_1b', 'runner_on_2b', 'runner_on_3b'] + prev_attributes + batter_attributes
    output_dimensions = pitch_type_attributes

    # 게임 날짜별로 grouping
    train_grouped = train_df.groupby('game_date')
    train_input_samples = [group[input_dimensions].to_numpy() for _, group in train_grouped]
    train_output_samples = [group[output_dimensions].to_numpy() for _, group in train_grouped]
    test_grouped = test_df.groupby('game_date')
    test_input_samples = [group[input_dimensions].to_numpy() for _, group in test_grouped]
    test_output_samples = [group[output_dimensions].to_numpy() for _, group in test_grouped]

    # 데이터셋 생성
    # 경기당 투구수가 다르기 때문에 고정된 크기를 위해 padding을 진행
    # X: 입력값, Y: 정답 레이블
    X_train = pad_sequences(train_input_samples, dtype='float32', padding='post', value=0.0)
    Y_train = pad_sequences(train_output_samples, dtype='float32', padding='post', value=0.0)
    X_test = pad_sequences(test_input_samples, dtype='float32', padding='post', value=0.0)
    Y_test = pad_sequences(test_output_samples, dtype='float32', padding='post', value=0.0)
    
    time_steps = X_train.shape[1]
    n_features = X_train.shape[2]
    n_classes = pitch_type_num # 이 값도 상수나 설정값으로 주입
    
    # 2. 가중치(Sample Weights) 계산
    y_train_flat = np.argmax(Y_train, axis=-1).flatten()  # 3D를 1D로 평탄화 (클래스 인덱스 추출)

    # 패딩된 데이터(합이 0)가 아닌 실제 데이터만 추출하기 위한 마스크 생성
    mask = np.sum(Y_train, axis=-1).flatten() > 0
    y_train_real = y_train_flat[mask]

    classes = np.unique(y_train_real)
    weights = compute_class_weight(class_weight='balanced', classes=classes, y=y_train_real)

    if custom_weight:
        try:
            weights_list = [weight_dict[i] for i in pitch_type_np]
        except Exception as e:
            print(f"가중치 입력이 잘못되었습니다: {e}\n프로그램을 종료합니다.")
            return None
    else:
        weights_list = [1.0 for i in range(pitch_type_num)]

    for i in range(pitch_type_num):
        weights[i] = weights[i] * weights_list[i]

    # 가중치 clipping(최대값 설정)
    clipped_weights = np.clip(weights, 0, 10.0)

    # 딕셔너리 형태로 변환 {구종_인덱스: 가중치}
    class_weights_dict = dict(zip(classes, clipped_weights))

    # Y_train과 동일한 (경기 수, 투구 수) 형태의 가중치 행렬 생성
    sample_weights = np.ones(Y_train.shape[:2]) # (n_matches, n_pitches)
    sample_weights_test = np.ones(Y_test.shape[:2]) # (n_matches, n_pitches)

    for i in range(n_classes):
        # i번째 구종이 있는 위치에 해당 가중치 부여
        sample_weights[np.argmax(Y_train, axis=-1) == i] = class_weights_dict[i]
    for i in range(n_classes):
        # i번째 구종이 있는 위치에 해당 가중치 부여
        sample_weights_test[np.argmax(Y_test, axis=-1) == i] = class_weights_dict[i]

    # 패딩 데이터 처리
    sample_weights[np.sum(Y_train, axis=-1) == 0] = 0.0
    sample_weights_test[np.sum(Y_test, axis=-1) == 0] = 0.0

    # 3. 모델 생성 또는 불러오기
    if load_model_name is None:
        print("새로운 모델을 생성하여 처음부터 학습합니다.")
        model = build_lstm_model(time_steps, n_features, n_classes)
    else:
        print(f"기존 모델({load_model_name})을 불러와서 이어서 학습합니다.")
        from tensorflow.keras.models import load_model
        load_path = Path(__file__).resolve().parent.parent.parent / 'data' / 'models' / load_model_name
        model = load_model(load_path)

    model.summary()

    # 4. 콜백 설정
    model_path = Path(__file__).resolve().parent.parent.parent / 'data' / 'models' / f"{train_name.replace('.csv','')}_{custom_str}.keras"
    checkpoint = ModelCheckpoint(
        filepath=model_path, # 저장할 파일명
        monitor='val_loss',                # 기준 지표
        save_best_only=True,               # 가장 좋은 것만 덮어쓰기
        verbose=1
    )
    early_stopping = EarlyStopping(
        monitor='val_loss',
        patience=50,
        restore_best_weights=True
    )

    # 5. 모델 학습
    history = model.fit(
        X_train, Y_train,
        epochs=200,
        batch_size=16,
        validation_data=(X_test, Y_test, sample_weights_test),
        sample_weight=sample_weights,
        callbacks=[checkpoint, early_stopping]
    )
    

if __name__ == '__main__':
    #lstm_train('kershaw_features_regular_season_~2024.csv', 'kershaw_features_regular_season_2025.csv')
    lstm_train('kershaw_features_regular_season_~2024.csv', 'kershaw_features_regular_season_2025.csv', 'kershaw_features_regular_season_~2024_260731_16-50.keras')