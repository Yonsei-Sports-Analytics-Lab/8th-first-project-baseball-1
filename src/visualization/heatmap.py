# Heatmap 시각화
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns
import numpy as np
import matplotlib.pyplot as plt
from tensorflow.keras.models import load_model
from pathlib import Path
from src.utils.load_data import load_data


def plot_heatmap(model_name: str, test_name: str):
    print('히트맵 시각화를 시작합니다.')

    # 테스트 데이터셋 가져오기
    test_pitch_type_np, X_test, Y_test = load_data(test_name)

    # 모델 가져오기
    load_path = Path(__file__).resolve().parent.parent.parent / 'data' / 'models' / model_name
    model = load_model(load_path)

    # 마스킹 인덱스 구하기
    mask = np.sum(Y_test.reshape(-1, Y_test.shape[-1]), axis=-1) > 0

    # 1. 예측값 생성 (확률값으로 나옴)
    y_pred_prob = model.predict(X_test)

    # 2. 3차원 데이터를 1차원으로 펼치기 (Flatten)
    # (경기 수, 투구 수, 구종 수) -> (전체 투구 수, 구종 수)
    y_true_flat = np.argmax(Y_test, axis=-1).flatten()
    y_pred_flat = np.argmax(y_pred_prob, axis=-1).flatten()

    y_true_final = y_true_flat[mask]
    y_pred_final = y_pred_flat[mask]

    # 3. 구종 이름 설정
    target_names = test_pitch_type_np.tolist()

    # 정밀도, 재현율 등 상세 지표 출력
    print(classification_report(y_true_final, y_pred_final, target_names=target_names))

    # Confusion Matrix 시각화
    plt.figure(figsize=(10, 8))
    cm = confusion_matrix(y_true_final, y_pred_final)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=target_names, yticklabels=target_names)
    plt.xlabel('Predicted')
    plt.ylabel('Actual')
    plt.title('Pitch Type Confusion Matrix')
    plt.show()


if __name__ == '__main__':
    plot_heatmap('sample_model.keras', 'sample_data_test.csv')