import pandas as pd
from pathlib import Path

"""
지정된 데이터 파일에 대해 상황별 정규화(Regularization) 특성들을 추가합니다.
- pressure: 1 - (min(abs(bat_score_diff), 3)/3)
- ball_weight: balls / 4
- strike_weight: strikes / 3
- out_weight: outs_when_up / 3
- runner_on_1~3b: on_1b~3b가 존재하는지 여부에 따라 0 또는 1로 변환

- file_name: 확장자를 포함한 파일명
- overwrite: 원본 파일을 덮어쓸지 여부 (기본값 False)
"""
def apply_regularization(file_name: str, overwrite: bool = False):
    current_file = Path(__file__).resolve()
    base_dir = current_file.parent.parent.parent
    
    input_path = base_dir / 'data' / 'processed' / file_name
    
    if not input_path.exists():
        print(f"해당 경로에 파일이 존재하지 않습니다: {input_path}")
        return
        
    print(f"[{file_name}] 파일을 읽어옵니다...")
    df = pd.read_csv(input_path)
    
    # 1. 'bat_score_diff'를 이용한 'pressure' 칼럼 추가
    if 'bat_score_diff' in df.columns:
        # abs()로 절댓값을 구하고, clip(upper=3)으로 최대값을 3으로 제한(min(val, 3)과 동일)
        df['pressure'] = 1.0 - (df['bat_score_diff'].abs().clip(upper=3) / 3.0)
    else:
        print("경고: 'bat_score_diff' 컬럼이 존재하지 않아 'pressure' 속성을 생성할 수 없습니다.")
        
    # 2. 카운트(볼, 스트라이크, 아웃) 정규화 속성 추가
    if 'balls' in df.columns:
        df['ball_weight'] = df['balls'] / 3.0
    if 'strikes' in df.columns:
        df['strike_weight'] = df['strikes'] / 2.0
    if 'outs_when_up' in df.columns:
        df['out_weight'] = df['outs_when_up'] / 2.0
        
    # 3. 주자 상황 원핫 인코딩
    df['runner_on_1b'] = 0
    df['runner_on_2b'] = 0
    df['runner_on_3b'] = 0

    # 좌/우타자 저장
    df['batter_side'] = (df['stand'] == 'R').astype(int)
    
    if 'on_1b' in df.columns:
        df.loc[df['on_1b'].notna(), 'runner_on_1b'] = 1
    if 'on_2b' in df.columns:
        df.loc[df['on_2b'].notna(), 'runner_on_2b'] = 1
    if 'on_3b' in df.columns:
        df.loc[df['on_3b'].notna(), 'runner_on_3b'] = 1
        
    # 불필요한 인덱스 컬럼(Unnamed: 0 등) 제거
    unnamed_cols = [col for col in df.columns if 'Unnamed:' in col]
    if unnamed_cols:
        df.drop(columns=unnamed_cols, inplace=True)
        
    # 4. 파일 저장
    output_name = file_name
    if overwrite:
        output_path = input_path
    else:
        if file_name.endswith('.csv'):
            output_name = file_name.replace('.csv', '_reg.csv')
        else:
            output_name = file_name + '_reg.csv'
        output_path = base_dir / 'data' / 'processed' / output_name
        
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"속성값 정규화 작업이 완료되었습니다. 결과가 저장된 경로: {output_path}")
    return output_name

if __name__ == "__main__":
    apply_regularization('sample_data_step6.csv', overwrite=False)
