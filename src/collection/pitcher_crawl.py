from pybaseball import playerid_lookup
from pybaseball import statcast_pitcher
from pybaseball import statcast
from pybaseball import schedule_and_record
import pandas as pd
from pathlib import Path


'''
투수의 성, 이름, 가져오고 싶은 연도를 입력
pybaseball 라이브러리를 통해 선수 데이터 크롤링 후 csv 파일로 저장
- last_name: 성 (ex. 'verlander')
- first_name: 이름 (ex. 'justin')
- from_year: 가져올 데이터의 시작 연도 (ex. 2015)
- to_year: 가져올 데이터의 마지막 연도 (ex. 2025)
'''
def pitcher_crawl(last_name: str, first_name: str, from_year: int, to_year: int, regular=True):

    # 만약 to_year가 from_year보다 작다면 오류 발생
    if (to_year < from_year):
        print("연도 입력이 잘못되었습니다. 크롤링을 종료합니다.")
        return None

    # 선수 이름을 통해 mlb id 찾기
    try:
        player_info = playerid_lookup(last_name, first_name)
        jv_id = player_info['key_mlbam'].values[0]
    except:
        print('선수 이름이 올바르지 않습니다. 크롤링을 종료합니다.')
        return None

    # from_year 연도의 개막일과 to_year 연도의 정규시즌/포스트시즌 마지막 경기 확인
    all_data_list = []
    for year in range(from_year, to_year + 1):
        start = f'{year}-03-01'
        end = f'{year}-11-15'
        try:
            year_data = statcast_pitcher(start, end, jv_id)
            all_data_list.append(year_data)
            print(f"{year}년 데이터 로드 완료")
        except:
            print(f"{year}년 데이터가 없습니다.")

    # 전체 데이터 합치기
    total_jv_data = pd.concat(all_data_list, ignore_index=True)

    # 정규 시즌 또는 포스트시즌 데이터만 따로 뽑기
    current_file = Path(__file__).resolve()
    file_name = ''
    if regular:
        file_name = f'{last_name}_{str(from_year)}-{str(to_year)}_regular_season.csv'
        pitcher_data = total_jv_data[total_jv_data['game_type'] == 'R']
    else:
        file_name = f'{last_name}_{str(from_year)}-{str(to_year)}_post_season.csv'
        pitcher_data = total_jv_data[total_jv_data['game_type'].isin(['F', 'D', 'L', 'W'])]

    target_path = current_file.parent.parent.parent / 'data' / 'raw' / file_name
    target_path.parent.mkdir(parents=True, exist_ok=True)
    pitcher_data.to_csv(target_path, index=False, encoding='utf-8-sig')
    return file_name

if __name__ == '__main__':
    last_name = 'kershaw'
    first_name = 'clayton'
    from_year = 2024
    to_year = 2025
    regular = True
    pitcher_crawl(last_name, first_name, from_year, to_year, regular)