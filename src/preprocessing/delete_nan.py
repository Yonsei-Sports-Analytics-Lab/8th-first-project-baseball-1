import pandas as pd
from pathlib import Path

def delete_nan_games(file_name: str, overwrite: bool = False):
    """
    'pitch_type'이 결측치(NaN)인 투구가 하나라도 포함된 게임(game_date)을 찾아
    해당 게임 전체의 데이터를 삭제합니다.
    """
    root_dir = Path(__file__).resolve().parent.parent.parent
    file_path = root_dir / 'data' / 'processed' / file_name
    
    if not file_path.exists():
        print(f"오류: 파일을 찾을 수 없습니다 -> {file_path}")
        return file_name

    print(f"[{file_name}] 파일을 읽어오는 중...")
    df = pd.read_csv(file_path)
    
    if 'pitch_type' not in df.columns or 'game_date' not in df.columns:
        print("경고: 파일에 'pitch_type' 혹은 'game_date' 컬럼이 존재하지 않습니다.")
        return file_name

    initial_row_count = len(df)
    
    # 1. pitch_type이 결측치(NaN)인 행들의 game_date를 추출하여 Set(집합)으로 변환
    nan_pitch_rows = df[df['pitch_type'].isnull()]
    nan_game_dates = set(nan_pitch_rows['game_date'].unique())
    
    if not nan_game_dates:
        print("결측치(NaN)가 포함된 게임이 없습니다. 삭제할 데이터가 없습니다.")
        return file_name
        
    print(f"pitch_type 결측치가 포함된 게임 날짜({len(nan_game_dates)}개 발견):")
    print(nan_game_dates)
    
    # 2. 해당 game_date들에 포함된 모든 행(row) 삭제
    # isin()을 사용하여 결측치 날짜 목록에 없는(~) 행들만 남깁니다.
    df = df[~df['game_date'].isin(nan_game_dates)]
    
    deleted_row_count = initial_row_count - len(df)
    print(f"\n-> 위 날짜들에 해당하는 경기 전체 투구 데이터 총 {deleted_row_count}개가 삭제되었습니다.")
    
    # 3. 저장 로직
    output_name = file_name
    if overwrite:
        save_path = file_path
        print(f"기존 파일에 덮어씁니다: {save_path.name}")
    else:
        output_name = file_name.replace('.csv','_nonan.csv')
        save_path = file_path.parent / output_name
        print(f"새로운 파일로 저장합니다: {save_path.name}")
        
    df.to_csv(save_path, index=False)
    
    return output_name

if __name__ == '__main__':
    delete_nan_games('sample_data_step1.csv', False)
    pass
