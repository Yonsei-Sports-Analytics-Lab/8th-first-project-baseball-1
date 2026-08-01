import pandas as pd
from pathlib import Path
import random

def split_train_test(file_name: str, test_ratio: float = 0.2, random_state: int = 42):
    """
    game_date 기준으로 게임 단위로 그룹화한 뒤, 랜덤하게 섞어
    지정된 test_ratio 비율에 맞게 Train과 Test 데이터셋으로 분리하여 저장합니다.
    """
    root_dir = Path(__file__).resolve().parent.parent.parent
    file_path = root_dir / 'data' / 'processed' / file_name
    
    if not file_path.exists():
        print(f"오류: 파일을 찾을 수 없습니다 -> {file_path}")
        return None, None

    print(f"[{file_name}] 파일을 읽어오는 중...")
    df = pd.read_csv(file_path)
    
    if 'game_date' not in df.columns:
        print("오류: 파일에 'game_date' 컬럼이 존재하지 않습니다.")
        return None, None
        
    # 1. 고유한 game_date(경기 단위) 목록 추출
    unique_games = df['game_date'].unique().tolist()
    total_games = len(unique_games)
    
    # 2. 게임 단위로 무작위 셔플 (재현성을 위해 random_state 적용)
    if random_state is not None:
        random.seed(random_state)
    random.shuffle(unique_games)
    
    # 3. 비율에 맞춰 Test 셋과 Train 셋 경기 분할
    test_size = int(total_games * test_ratio)
    test_games = set(unique_games[:test_size])
    train_games = set(unique_games[test_size:])
    
    print(f"총 {total_games}경기 중 Train: {len(train_games)}경기, Test: {len(test_games)}경기로 분할합니다.")
    
    # 4. 각 날짜 목록(set)을 기준으로 원본 데이터프레임 분리
    # isin()을 사용하면 매우 빠르고 안전하게 분리할 수 있습니다.
    train_df = df[df['game_date'].isin(train_games)]
    test_df = df[df['game_date'].isin(test_games)]
    
    # 5. 분리된 데이터를 각각의 CSV 파일로 저장
    base_name = file_name.replace('.csv', '')
    train_filename = f"{base_name}_train.csv"
    test_filename = f"{base_name}_test.csv"
    
    train_path = file_path.parent / train_filename
    test_path = file_path.parent / test_filename
    
    print("파일 저장 중...")
    train_df.to_csv(train_path, index=False, encoding='utf-8-sig')
    test_df.to_csv(test_path, index=False, encoding='utf-8-sig')
    
    print(f"완료! \n -> Train: {train_filename}\n -> Test: {test_filename}")
    
    return train_filename, test_filename

if __name__ == '__main__':
    split_train_test('sample_data_step8.csv', test_ratio=0.2)
    pass
