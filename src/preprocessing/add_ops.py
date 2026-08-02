import pandas as pd
from pybaseball import statcast_batter
from pathlib import Path

# 전역(Global) 캐시 딕셔너리: (batter_id, prev_year, pitch_type) -> ops
GLOBAL_OPS_CACHE = {}

def calculate_ops(df_batter):
    if df_batter.empty:
        return {}
        
    pa_df = df_batter[df_batter['events'].notna()]
        
    hits = ['single', 'double', 'triple', 'home_run']
    ab_events = hits + ['strikeout', 'field_out', 'grounded_into_double_play', 'force_out', 'fielders_choice', 'field_error', 'fielders_choice_out', 'double_play', 'triple_play', 'strikeout_double_play']
    bb_events = ['walk', 'intent_walk']
    hbp_events = ['hit_by_pitch']
    sf_events = ['sac_fly']

    ops_dict = {}
    for pt, group in pa_df.groupby('pitch_type'):
        events = group['events']
        
        h = events.isin(hits).sum()
        ab = events.isin(ab_events).sum()
        bb = events.isin(bb_events).sum()
        hbp = events.isin(hbp_events).sum()
        sf = events.isin(sf_events).sum()
        
        tb = (events == 'single').sum() * 1 + \
             (events == 'double').sum() * 2 + \
             (events == 'triple').sum() * 3 + \
             (events == 'home_run').sum() * 4
             
        obp_denom = ab + bb + hbp + sf
        obp = (h + bb + hbp) / obp_denom if obp_denom > 0 else 0
        slg = tb / ab if ab > 0 else 0
        
        ops_dict[pt] = obp + slg
        
    return ops_dict


"""
데이터 주소를 받은 후, 구종을 읽어 'OPS%_구종' 칼럼을 추가합니다
이후, 각 상대 타자를 확인해 직전 년도 해당 구종에 대한 OPS를 구해 위 속성값에 추가합니다.
- file_name: 확장자까지 포함한 파일명 (예: 'verlander_regular_season_v0.csv')
"""
def add_ops_feature(file_name: str, overwrite: bool = False):
    current_file = Path(__file__).resolve()
    base_dir = current_file.parent.parent.parent
    
    input_path = base_dir / 'data' / 'processed' / file_name
    
    if not input_path.exists():
        print(f"해당 경로에 파일이 존재하지 않습니다: {input_path}\n프로그램을 종료합니다.")
        return
        
    df = pd.read_csv(input_path)
    
    if 'game_date' not in df.columns or 'batter' not in df.columns or 'pitch_type' not in df.columns:
        print("Required columns (game_date, batter, pitch_type) are missing.")
        return
        
    # 1. 모든 구종에 대한 컬럼을 미리 만들고 0으로 초기화
    unique_pitch_types = df['pitch_type'].dropna().unique()
    for pt in unique_pitch_types:
        df[f'OPS%_{pt}'] = 0.0
        
    df['game_date_dt'] = pd.to_datetime(df['game_date'])
    df['prev_year'] = df['game_date_dt'].dt.year - 1
    
    global GLOBAL_OPS_CACHE
    
    # 이미 API 호출을 수행한 타자-연도 기록 (중복 호출 방지)
    fetched_batter_years = set()
    
    total_rows = len(df)
    print(f"총 {total_rows}개의 데이터 순회 및 OPS 캐싱을 시작합니다...")
    
    # 2. 각 row를 순회하며 글로벌 캐시를 확인하고 값을 채움 (Lazy Fetching)
    for idx, row in df.iterrows():
        # 진행상황 실시간 출력 (진행률 덮어쓰기)
        if idx % 50 == 0 or idx == total_rows - 1:
            print(f"진행 상황: {idx + 1} / {total_rows} ({(idx + 1) / total_rows * 100:.1f}%)", end='\r')
            
        batter_id = row['batter']
        prev_year = row['prev_year']
        pitch_type = row['pitch_type']
        
        if pd.isna(batter_id) or pd.isna(pitch_type):
            continue
            
        # 캐시에 없고, API로 불러온 적도 없다면 직접 계산(API 호출) 수행
        if (batter_id, prev_year) not in fetched_batter_years:
            start_date = f'{prev_year}-03-01'
            end_date = f'{prev_year}-11-15'
            
            try:
                batter_data = statcast_batter(start_date, end_date, int(batter_id))
                fetched_batter_years.add((batter_id, prev_year))
                
                if not batter_data.empty:
                    # 정규시즌('R') 데이터만 필터링
                    if 'game_type' in batter_data.columns:
                        batter_data = batter_data[batter_data['game_type'] == 'R']
                        
                    ops_dict = calculate_ops(batter_data)
                    # 해당 타자의 '모든 구종' OPS를 한꺼번에 글로벌 캐시에 저장
                    for pt, ops in ops_dict.items():
                        GLOBAL_OPS_CACHE[(batter_id, prev_year, pt)] = ops
            except Exception as e:
                print(f"Error fetching data for batter {batter_id} in {prev_year}: {e}")
                fetched_batter_years.add((batter_id, prev_year))
                
        # 글로벌 캐시에서 가져와 '모든' 구종 컬럼에 채우기
        for pt in unique_pitch_types:
            ops_val = GLOBAL_OPS_CACHE.get((batter_id, prev_year, pt), 0.0)
            df.at[idx, f'OPS%_{pt}'] = ops_val
            
    print() # 진행률 출력 후 줄바꿈
    df.drop(columns=['game_date_dt', 'prev_year'], inplace=True, errors='ignore')
    
    # 불필요한 인덱스 컬럼(Unnamed: 0 등) 제거
    unnamed_cols = [col for col in df.columns if 'Unnamed:' in col]
    if unnamed_cols:
        df.drop(columns=unnamed_cols, inplace=True)
    
    # Save the result
    output_name = file_name
    if overwrite:
        output_path = input_path
    else:
        if file_name.endswith('.csv'):
            output_name = file_name.replace('.csv', '_ops.csv')
        else:
            output_name = file_name + '_ops.csv'
        output_path = base_dir / 'data' / 'processed' / output_name
    
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"상대 타자의 OPS 속성 추가 작업이 완료되었습니다. 결과가 저장된 경로: {output_path}")
    return output_name

if __name__ == '__main__':
    add_ops_feature('sample_data_step4.csv', False)