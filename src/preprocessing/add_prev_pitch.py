import pandas as pd
from pathlib import Path

"""
지정된 데이터 파일에서 이전 투구 구종(prev_pitch) 원핫 인코딩 컬럼을 추가합니다.
- pitch_number가 2 이상인 경우, 직전 투구(바로 윗 row)의 구종을 확인하여 
    해당하는 prev_pitch_{pitch_type} 컬럼 값을 1로 설정합니다.

- file_name: 확장자를 포함한 파일명 (예: 'verlander_regular_season_v0_reversed.csv')
- overwrite: 원본 파일을 덮어쓸지 여부 (기본값 False)
"""
def add_prev_pitch_feature(file_name: str, overwrite: bool = False):
    current_file = Path(__file__).resolve()
    base_dir = current_file.parent.parent.parent
    
    input_path = base_dir / 'data' / 'processed' / file_name
    
    if not input_path.exists():
        print(f"해당 경로에 파일이 존재하지 않습니다: {input_path}")
        return
        
    print(f"[{file_name}] 파일을 읽어옵니다...")
    df = pd.read_csv(input_path)
    
    if 'pitch_type' not in df.columns or 'pitch_number' not in df.columns:
        print("에러: 'pitch_type' 또는 'pitch_number' 컬럼이 존재하지 않습니다.")
        return
        
    # 1. 고유 구종 추출 및 0으로 초기화된 컬럼 일괄 생성
    unique_pitch_types = df['pitch_type'].dropna().unique()
    for pt in unique_pitch_types:
        df[f'prev_pitch_{pt}'] = 0
        
    print("이전 구종(prev_pitch) 특성을 생성하고 있습니다...")
    
    # 2. Vectorized 로직으로 직전 row의 구종(prev_pitch) 파악
    # shift(1)을 사용하면 현재 row 기준 바로 직전 row의 값을 빠르고 한 번에 가져올 수 있음
    df['prev_pt_temp'] = df['pitch_type'].shift(1)
    
    # pitch_number가 2 이상인 조건 (타석 내에서 두 번째 투구 이상일 때만 이전 구종이 존재)
    mask = df['pitch_number'] >= 2
    
    # 3. 각 구종별로 조건에 맞는 row의 값을 1로 변경
    for pt in unique_pitch_types:
        # pitch_number >= 2 이고, 직전 구종이 pt인 row들을 찾아 한 번에 1로 변경
        condition = mask & (df['prev_pt_temp'] == pt)
        df.loc[condition, f'prev_pitch_{pt}'] = 1
        
    # 4. 이전 투구 결과 (Ball vs Strike/Foul) 파악
    df['prev_result_ball'] = 0
    df['prev_result_strike'] = 0
    
    df['prev_balls_temp'] = df['balls'].shift(1)
    
    # 현재 balls가 이전 balls보다 크면 이전 투구가 볼이었음을 의미함
    ball_condition = mask & (df['balls'] > df['prev_balls_temp'])
    # pitch_number >= 2인데 볼이 아닌 나머지 경우는 모두 스트라이크/파울(스트라이크 취급)
    strike_condition = mask & (~ball_condition)
    
    df.loc[ball_condition, 'prev_result_ball'] = 1
    df.loc[strike_condition, 'prev_result_strike'] = 1
        
    # 처리에 사용한 임시 컬럼 삭제
    df.drop(columns=['prev_pt_temp', 'prev_balls_temp'], inplace=True)
    
    # 불필요한 인덱스 컬럼(Unnamed: 0 등) 제거
    unnamed_cols = [col for col in df.columns if 'Unnamed:' in col]
    if unnamed_cols:
        df.drop(columns=unnamed_cols, inplace=True)

    output_name = ''
    if overwrite:
        output_path = input_path
    else:
        if file_name.endswith('.csv'):
            output_name = file_name.replace('.csv', '_prev.csv')
        else:
            output_name = file_name + '_prev.csv'
        output_path = base_dir / 'data' / 'processed' / output_name
        
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"이전 투구 속성 추가 작업이 완료되었습니다. 결과가 저장된 경로: {output_path}")
    return output_name

if __name__ == "__main__":
    # 단독 테스트 코드
    # 앞서 만든 _reversed.csv 파일 등을 테스트로 사용하기 좋습니다.
    test_file = 'verlander_regular_season_v0.csv'
    add_prev_pitch_feature(test_file, overwrite=False)
