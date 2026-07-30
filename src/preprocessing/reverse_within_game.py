import pandas as pd
from pathlib import Path

"""
지정된 데이터 파일에서 같은 'game_date'를 가진 데이터(row)들의 순서를 역순으로 뒤집습니다.
(game_date 단위의 거시적인 순서는 유지하면서, 해당 날짜 안에서의 투구 순서만 바꿉니다.)

- file_name: 확장자를 포함한 파일명 (예: 'verlander_regular_season_v0.csv')
- overwrite: 원본 파일을 덮어쓸지 여부 (기본값 False)
- 만약 overwrite가 False인 경우 _reversed를 붙인 파일명으로 저장합니다.
"""
def reverse_game_pitches(file_name: str, overwrite: bool = False):
    current_file = Path(__file__).resolve()
    base_dir = current_file.parent.parent.parent
    
    input_path = base_dir / 'data' / 'processed' / file_name
    
    if not input_path.exists():
        print(f"해당 경로에 파일이 존재하지 않습니다: {input_path}")
        return
        
    print(f"[{file_name}] 파일을 읽어옵니다...")
    df = pd.read_csv(input_path)
    
    if 'game_date' not in df.columns:
        print("에러: 'game_date' 컬럼이 존재하지 않습니다.")
        return
        
    print("같은 'game_date' 내의 데이터 순서를 역순으로 변경합니다...")
    
    # 1. game_date 단위로 그룹을 묶고, 그룹 내에서 원래 행들의 역순 위치(인덱스)를 계산합니다.
    df['reverse_group_idx'] = df.groupby('game_date').cumcount(ascending=False)
    
    # 2. 첫 번째 기준: game_date 오름차순 (과거 날짜부터)
    #    두 번째 기준: reverse_group_idx 오름차순 (그룹 내부 역순 정렬)
    reversed_df = df.sort_values(by=['game_date', 'reverse_group_idx'], ascending=[True, True])
    
    # 임시 컬럼 삭제 및 인덱스 초기화
    reversed_df = reversed_df.drop(columns=['reverse_group_idx']).reset_index(drop=True)
    
    # 불필요한 인덱스 컬럼(Unnamed: 0 등) 제거
    unnamed_cols = [col for col in reversed_df.columns if 'Unnamed:' in col]
    if unnamed_cols:
        reversed_df.drop(columns=unnamed_cols, inplace=True)


    output_name = ''
    if overwrite:
        output_path = input_path
    else:
        if file_name.endswith('.csv'):
            output_name = file_name.replace('.csv', '_reversed.csv')
        else:
            output_name = file_name + '_reversed.csv'
        output_path = base_dir / 'data' / 'processed' / output_name
        
    reversed_df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"투구 순서 맞추기 작업이 완료되었습니다. 결과가 저장된 경로: {output_path}")
    return output_name

if __name__ == "__main__":
    # 단독으로 실행할 때의 테스트 코드
    # 기본적으로 원본을 덮어쓰지 않고 _reversed.csv로 생성하도록 테스트
    test_file = 'verlander_regular_season_v0.csv'
    reverse_game_pitches(test_file, overwrite=False)
