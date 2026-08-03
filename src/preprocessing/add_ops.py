import pandas as pd
from pybaseball import statcast_batter
from pathlib import Path
import json
import os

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
    cache_path = base_dir / 'data' / 'processed' / 'ops_cache.json'
    
    if not input_path.exists():
        print(f"해당 경로에 파일이 존재하지 않습니다: {input_path}\n프로그램을 종료합니다.")
        return
        
    df = pd.read_csv(input_path)
    
    if 'game_date' not in df.columns or 'batter' not in df.columns or 'pitch_type' not in df.columns:
        print("Required columns (game_date, batter, pitch_type) are missing.")
        return
        
    # 로컬 JSON 캐시 로드
    local_cache = {}
    if cache_path.exists():
        try:
            with open(cache_path, 'r', encoding='utf-8') as f:
                local_cache = json.load(f)
        except Exception as e:
            print(f"캐시를 불러오는데 실패했습니다: {e}. 새로운 캐시 파일을 생성합니다.")
            local_cache = {}
            
    # 1. 모든 구종에 대한 컬럼을 미리 만들고 0으로 초기화
    unique_pitch_types = df['pitch_type'].dropna().unique()
    for pt in unique_pitch_types:
        df[f'OPS%_{pt}'] = 0.0
        
    df['game_date_dt'] = pd.to_datetime(df['game_date'])
    df['prev_year'] = df['game_date_dt'].dt.year - 1
    
    total_rows = len(df)
    print(f"총 {total_rows}개의 데이터 순회 및 로컬 JSON 기반 OPS 캐싱을 시작합니다...")
    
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
            
        b_id_str = str(int(batter_id))
        p_yr_str = str(int(prev_year))
        
        if b_id_str not in local_cache:
            local_cache[b_id_str] = {}
            
        # 캐시에 없거나 불러온 적이 없다면 API 호출
        if p_yr_str not in local_cache[b_id_str] or not local_cache[b_id_str][p_yr_str].get("_fetched", False):
            start_date = f'{prev_year}-03-01'
            end_date = f'{prev_year}-11-15'
            
            print(f"\n타자 ID: {b_id_str}, 연도: {p_yr_str}에 대한 캐시가 존재하지 않습니다.(Cache Miss)")
            
            try:
                batter_data = statcast_batter(start_date, end_date, int(batter_id))
                
                # 기본 구조 세팅 및 fetch 완료 마커 기록
                local_cache[b_id_str][p_yr_str] = {"_fetched": True}
                
                if not batter_data.empty:
                    # 정규시즌('R') 데이터만 필터링
                    if 'game_type' in batter_data.columns:
                        batter_data = batter_data[batter_data['game_type'] == 'R']
                        
                    ops_dict = calculate_ops(batter_data)
                    # 해당 타자의 '모든 구종' OPS를 딕셔너리에 저장
                    for pt, ops in ops_dict.items():
                        local_cache[b_id_str][p_yr_str][pt] = ops
                        
                # 새로운 타자를 가져왔을 때 중간중간 JSON에 저장 (중간에 끊기더라도 날아가지 않도록)
                with open(cache_path, 'w', encoding='utf-8') as f:
                    json.dump(local_cache, f, ensure_ascii=False, indent=2)
                    
            except Exception as e:
                print(f"타자: {batter_id}, 연도: {prev_year}에 대한 기록을 찾던 중 에러가 발생했습니다: {e}")
                # 에러 발생 시에도 빈 상태로 마킹하여 지속적인 재호출 방지
                local_cache[b_id_str][p_yr_str] = {"_fetched": True}
                
        # 로컬 캐시에서 가져와 '모든' 구종 컬럼에 채우기
        for pt in unique_pitch_types:
            ops_val = local_cache[b_id_str].get(p_yr_str, {}).get(pt, 0.0)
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
    add_ops_feature('verlander_regular_season_v0.csv', False)