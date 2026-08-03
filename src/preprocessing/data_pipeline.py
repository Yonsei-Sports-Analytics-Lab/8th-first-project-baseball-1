import pandas as pd
from pathlib import Path

# 모듈 임포트
from src.preprocessing.column_extract import extract_column
from src.preprocessing.reverse_within_game import reverse_game_pitches
from src.preprocessing.delete_nan import delete_nan_games
from src.preprocessing.merge_pitch_type import merge_pitch_type
from src.preprocessing.add_ops import add_ops_feature
from src.preprocessing.add_prev_pitch import add_prev_pitch_feature
from src.preprocessing.regularization import apply_regularization
from src.preprocessing.add_output import process_pitch_output

def run_pipeline(raw_file_name, OVERWRITE= True):
    print("="*50)
    print(f"데이터 전처리 진행할 선수: {raw_file_name.split('_')[0]}")
    print("="*50)
    
    # [Step 1] Column Extract
    print("\n[Step 1] Target 속성 추출중...")
    # 기본 추출 대상 컬럼 정의 (bat_score_diff를 만들기 위해 bat_score와 fld_score 추가 포함)
    selected_columns = [
        'game_date', 'batter', 'pitch_type', 'release_speed',
        'balls', 'strikes', 'outs_when_up', 'on_1b', 'on_2b', 'on_3b', 'stand',
        'pitch_number', 'events', 'bat_score', 'fld_score'
    ]
    
    # 원본 파일명 리턴
    file_name = extract_column(selected_columns, raw_file_name)
    print(f"-> 전처리 파일 이름: {file_name}")

    current_file = Path(__file__).resolve()
    processed_file_path = current_file.parent.parent.parent / 'data' / 'processed' / file_name
    
    # [Step 1.5] bat_score_diff 직접 계산 및 추가
    print("\n[Step 1.5] 'bat_score_diff' 속성 추가중...")
    try:
        df = pd.read_csv(processed_file_path)
        if 'bat_score' in df.columns and 'fld_score' in df.columns:
            df['bat_score_diff'] = df['bat_score'] - df['fld_score']
            df.to_csv(processed_file_path, index=False, encoding='utf-8-sig')
            print("-> 'bat_score_diff' 속성이 성공적으로 추가됐습니다.")
        else:
            print("-> 주의: 'bat_score' 또는 'fld_score' 속성이 없습니다. 'bat_score_diff' 속성을 추가하지 못했습니다.")
    except Exception as e:
        print(f"-> bat_score_diff 계산 중 에러 발생: {e}")

    # [Step 2] nan 구종을 포함한 경기 데이터 제거중
    print("\n[Step 2] nan 구종을 포함한 경기 데이터 제거중...")
    step2_name = delete_nan_games(file_name, overwrite=OVERWRITE)

    # [Step 3] 구종 통합중(필요시 진행)
    print("\n[Step 3] 구종 통합중...")
    step3_name = merge_pitch_type(step2_name, overwrite=OVERWRITE)
    
    # [Step 4] 같은 날짜 내 투구 순서 역순 처리
    print("\n[Step 4] 같은 날짜 내 투구 순서 역순 처리중...")
    step4_name = reverse_game_pitches(step3_name, overwrite=OVERWRITE)
    
    # [Step 5] 구종별 전년도 OPS 특성 추가
    print("\n[Step 5] 구종별 상대 타자의 전년도 OPS 속성값 추가중...")
    step5_name = add_ops_feature(step4_name, overwrite=OVERWRITE)
    
    # [Step 6] 이전 투구(구종, 결과) 특성 원핫 인코딩
    print("\n[Step 6] 이전 투구 내용 One-hot Encoding중...")
    step6_name = add_prev_pitch_feature(step5_name, overwrite=OVERWRITE)
    
    # [Step 7] 스케일링, 압박감(pressure), 주자(on_xb) 상황 정규화
    print("\n[Step 7] Pressure, 주자 상황, 카운트 정규화중...")
    step7_name = apply_regularization(step6_name, overwrite=OVERWRITE)

    # [Step 8] Y_train/test에 들어갈 output 속성값 추가
    print("\n[Step 8] output 속성값 추가중...")
    step8_name = process_pitch_output(step7_name, overwrite=OVERWRITE)
    
    print("\n" + "="*50)
    print("데이터 전처리 파이프라인이 성공적으로 진행되었습니다!")
    print(f"최종 저장 위치: data/processed/{step8_name}")
    print("="*50)

    return step8_name

if __name__ == "__main__":
    # 단독 테스트를 위한 코드
    run_pipeline('sample_data.csv', True)
