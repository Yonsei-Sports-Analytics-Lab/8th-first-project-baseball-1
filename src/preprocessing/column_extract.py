import pandas as pd
from pathlib import Path


'''
raw 데이터에서 분석에 필요한 컬럼 리스트만 추출한 후에 data/processed에 저장합니다.
- selected_columns: 필요한 컬럼(속성) 이름을 담은 list
- last_name: 성 string(해당 이름_regular/post_season.csv로 저장되었기 때문)
- regular: 정규 시즌인지 나타내는 bool
'''
def extract_column(selected_columns: list, raw_file_name: str):
    current_file = Path(__file__).resolve()
    target_path = current_file.parent.parent.parent / 'data' / 'raw' / raw_file_name
    loaded_data = pd.read_csv((target_path))
    target_data = loaded_data[selected_columns]

    # 저장 path 설정
    flag = True
    version = 0
    file_name = ''
    while flag:
        file_name = raw_file_name.replace('.csv', f'_v{str(version)}.csv')
        target_path = current_file.parent.parent.parent / 'data' / 'processed' / file_name

        # 이미 파일이 존재하면 다음 버젼으로 저장
        if target_path.exists():
            version += 1
        else:
            target_data.to_csv(target_path, index=False, encoding='utf-8-sig')
            print(f"{target_path}에 해당 데이터를 저장했습니다.")
            flag = False
            
    return file_name

if __name__ == "__main__":
    # 단독으로 실행할 때의 테스트 코드
    selected_columns = [
        'game_date', 'batter', 'pitch_type', 'release_speed',
        'balls', 'strikes', 'outs_when_up', 'on_1b', 'on_2b', 'on_3b', 'stand',
        'pitch_number', 'events', 'bat_score', 'fld_score'
    ]
    test_file = 'kershaw_2024-2025_regular_season.csv'
    extract_column(selected_columns, test_file)
