import pandas as pd
from pathlib import Path
from tensorflow.keras.preprocessing.sequence import pad_sequences

def load_data(data_name:str):
    data_path = Path(__file__).resolve().parent.parent.parent / 'data' / 'processed' / data_name
    data_df = pd.read_csv(data_path)

    # 데이터 속 구종 종류 확인
    if (data_df['pitch_type'].isnull().values.any()):
        print(f"{data_name} 데이터셋의 구종에 nan이 발견되었습니다.\n프로그램을 종료합니다.")
        return (None, None, None)

    pitch_type_np = data_df['pitch_type'].unique()
    pitch_type_num = data_df['pitch_type'].nunique()

    # Input, Output에 넣을 차원의 속성 정의
    pitch_type_attributes = ['pitch_'+pitch_type_np[i] for i in range(pitch_type_num)]
    prev_type_attributes = ['prev_pitch_'+pitch_type_np[i] for i in range(pitch_type_num)]
    prev_attributes = prev_type_attributes + ['prev_result_ball', 'prev_result_strike']
    batter_attributes = ['batter_side'] + ['OPS%_'+pitch_type_np[i] for i in range(pitch_type_num)]
    input_dimensions = ['pressure', 'ball_weight', 'strike_weight', 'out_weight', 'runner_on_1b', 'runner_on_2b', 'runner_on_3b'] + prev_attributes + batter_attributes
    output_dimensions = pitch_type_attributes

    # 게임 날짜별로 grouping
    train_grouped = data_df.groupby('game_date')
    train_input_samples = [group[input_dimensions].to_numpy() for _, group in train_grouped]
    train_output_samples = [group[output_dimensions].to_numpy() for _, group in train_grouped]

    # 데이터셋 생성
    # 경기당 투구수가 다르기 때문에 고정된 크기를 위해 padding을 진행
    # X: 입력값, Y: 정답 레이블
    X_train = pad_sequences(train_input_samples, dtype='float32', padding='post', value=0.0)
    Y_train = pad_sequences(train_output_samples, dtype='float32', padding='post', value=0.0)

    return (pitch_type_np, X_train, Y_train)

if __name__ == '__main__':
    load_data('kershaw_features_regular_season_~2024.csv')