import pandas as pd
from pathlib import Path


'''
raw 데이터에서 분석에 필요한 컬럼 리스트만 추출한 후에 data/processed에 저장합니다.
- selected_columns: 필요한 컬럼(속성) 이름을 담은 list
- last_name: 성 string(해당 이름_regular/post_season.csv로 저장되었기 때문)
- regular: 정규 시즌인지 나타내는 bool
'''
def extract_column(selected_columns: list, last_name, regular=True):
    current_file = Path(__file__).resolve()
    if regular:
        target_path = current_file.parent.parent.parent / 'data' / 'raw' / f'{last_name}_regular_season.csv'
    else:
        target_path = current_file.parent.parent.parent / 'data' / 'raw' / f'{last_name}_post_season.csv'
    loaded_data = pd.read_csv((target_path))
    target_data = loaded_data[selected_columns]

    # 저장 path 설정
    flag = True
    version = 0
    while flag:
        if regular:
            file_name = f'{last_name}_regular_season_v{str(version)}.csv'
        else:
            file_name = f'{last_name}_post_season_v{str(version)}.csv'
        target_path = current_file.parent.parent.parent / 'data' / 'processed' / file_name

        # 이미 파일이 존재하면 다음 버젼으로 저장
        if target_path.exists():
            version += 1
        else:
            target_data.to_csv(target_path, index=False, encoding='utf-8-sig')
            print(f"{target_path}에 해당 데이터를 저장했습니다.")
            flag = False
            
    return file_name