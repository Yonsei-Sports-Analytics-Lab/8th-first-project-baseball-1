import os
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
import multiprocessing

from src.collection.pitcher_crawl import pitcher_crawl
from src.preprocessing.data_pipeline import run_pipeline
from src.preprocessing.shuffle_data import split_train_test
from src.models.train import lstm_train
from src.visualization.learning_curve import plot_learning_curves
from src.visualization.heatmap import plot_heatmap

class DummyHistory:
    """Keras History 객체의 pickle 에러 방지를 위한 래퍼 클래스"""
    def __init__(self, history_dict):
        self.history = history_dict

def main():
    # 1. .env 환경변수 로드
    load_dotenv()
    
    last_name = os.getenv('PITCHER_LAST_NAME')
    first_name = os.getenv('PITCHER_FIRST_NAME')
    try:
        from_year = int(os.getenv('FROM_YEAR'))
        to_year = int(os.getenv('TO_YEAR'))
    except (TypeError, ValueError):
        print("환경 변수에서 연도 정보를 불러오는 데 실패했습니다. .env 파일에 숫자로 올바르게 설정해주세요.")
        return

    if not all([last_name, first_name, from_year, to_year]):
        print(".env 파일에 필요한 환경변수(PITCHER_LAST_NAME, PITCHER_FIRST_NAME, FROM_YEAR, TO_YEAR)가 모두 설정되지 않았습니다.")
        return

    # 2. 데이터 크롤링
    print(f"\n[{first_name} {last_name} 선수의 데이터 수집을 시작합니다]")
    raw_file_name = pitcher_crawl(last_name, first_name, from_year, to_year, regular=True)
    if not raw_file_name:
        print("데이터 수집 실패")
        return

    # 3. 데이터 전처리
    print(f"\n[데이터 전처리를 시작합니다: {raw_file_name}]")
    processed_file_name = run_pipeline(raw_file_name, OVERWRITE=True)
    if not processed_file_name:
        print("전처리 실패")
        return

    # 4. Train / Test Split
    print(f"\n[데이터셋 분리 (Train / Test)]")
    train_file_name, test_file_name = split_train_test(processed_file_name)
    if not train_file_name or not test_file_name:
        print("데이터셋 분리 실패")
        return

    # 5. 모델 학습
    print("\n[모델 학습을 시작합니다]")
    result = lstm_train(train_file_name, test_file_name)
    if not result:
        print("모델 학습 실패")
        return
    model_name, history = result

    # 6. 시각화 (Learning Curve & Heatmap 동시 실행)
    print("\n[시각화를 진행합니다]")
    
    # multiprocessing 사용 시 Keras 모델이 포함된 History 객체는 피클링(Pickling) 오류를 유발할 수 있으므로 dict만 넘김
    hist_obj = DummyHistory(history.history)
    
    p1 = multiprocessing.Process(target=plot_learning_curves, args=(hist_obj,))
    p2 = multiprocessing.Process(target=plot_heatmap, args=(model_name, test_file_name))
    
    p1.start()
    p2.start()
    
    p1.join()
    p2.join()

    print("\n[모든 파이프라인이 성공적으로 완료되었습니다!]")

if __name__ == '__main__':
    multiprocessing.freeze_support()
    main()
