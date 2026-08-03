# 🧹 Data Preprocessing (데이터 전처리 모듈)

이 폴더는 수집된 원본 데이터를 정제하고, 딥러닝/머신러닝 모델의 입력(Input)으로 사용할 수 있도록 **피처 엔지니어링 및 변환(Transform)을 수행하는 코드**를 관리합니다.

## ⚠️ 작성 규칙
* **모듈화:** 결측치 처리, 스케일링, 파생 변수 생성 등은 각각 독립적인 함수로 나누어 작성해 주세요. (예: `clean_missing_values()`, `scale_features()`)
* **데이터 분리:** 전처리가 완료된 학습용 데이터 세트는 `../../data/processed/` 경로에 저장되도록 합니다.
* **입력 형태 변환:** 시계열 기반의 예측을 위해 데이터를 3차원 배열 형태로 묶거나, 시퀀스 길이를 맞추는 로직이 이곳에 포함되어야 합니다.

## 📄 파일 구성
* `add_ops.py`: 구종을 확인한 후 상대 타자의 전년도 해당 구종 상대 OPS를 계산해 추가하는 모듈
* `add_output.py`: output(Y_test & Y_train)에 들어갈 차원을 추가하는 모듈
* `add_prev_pitch.py`: 특정 row에 이전 투구의 결과(볼/스트라이크, 던진 구종 등)를 추가하는 모듈
* `column_extract.py`: raw 데이터 중 전처리 및 LSTM 입/출력에 사용되는 속성을 뽑아내는 모듈
* `data_pipeline.py`: 전체 전처리 파이프라인 모듈
* `delete_nan.py`: pitch_type 속성값이 nan인 row들을 지우는 모듈
* `merge_pitch_type.py`: 구종을 합치는 모듈. 슬라이더와 스위퍼를 같은 브레이킹 볼로 취급하는 등 구종을 단순화하는 데 유용합니다.
* `regularization.py`: 카운트(볼, 스트라이크, 아웃), 압박(점수차가 적을수록 1에 근접), 주자 유무 one-hot encoding을 진행하는 모듈
* `reverse_within_game.py`: 경기일자 및 투구 순서를 오른차순으로 정렬하는 모듈
* `shuffle_data.py`: 데이터 파일을 특정 비율로 섞어 Train용 데이터와 Test용 데이터로 나누는 모듈

## 🚀 실행 방법
* 전처리할 python 코드에 'from src.preprocessing.data_pipeline import run_pipeline'을 넣습니다
* run__pipeline(file_name)을 코드에 넣은 후 실행합니다 {file_name: raw 데이터 파일 이름(확장자 포함)}
