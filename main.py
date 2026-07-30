# 메인 실행 공간
from src.preprocessing.column_extract import extract_column
from src.collection.pitcher_crawl import pitcher_crawl


pitcher_crawl('verlander', 'justin', 2024, 2025, True)

selected_columns = [
    'game_date', 'batter', 'pitch_type', 'release_speed',
    'balls', 'strikes', 'outs_when_up', 'on_1b', 'on_2b', 'on_3b', 'stand',
    'pitch_number', 'events'
]

extract_column(selected_columns, 'verlander', True)

