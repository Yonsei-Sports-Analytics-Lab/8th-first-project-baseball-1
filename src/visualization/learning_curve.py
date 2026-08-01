# 학습 곡선 확인 모듈

import matplotlib.pyplot as plt

'''
학습 곡선 확인 함수입니다.
lstm_train 함수(train.py)를 실행하고 return받은 history를 집어넣으면 됩니다
- history: 학습 기록물
'''
def plot_learning_curves(history):
    print('학습 곡선 출력중...')

    acc = history.history['accuracy']
    val_acc = history.history['val_accuracy']
    loss = history.history['loss']
    val_loss = history.history['val_loss']
    epochs = range(1, len(acc) + 1)

    plt.figure(figsize=(12, 5))

    # Accuracy 그래프
    plt.subplot(1, 2, 1)
    plt.plot(epochs, acc, 'b', label='Training Acc')
    plt.plot(epochs, val_acc, 'r', label='Validation Acc')
    plt.title('Training and Validation Accuracy')
    plt.legend()

    # Loss 그래프
    plt.subplot(1, 2, 2)
    plt.plot(epochs, loss, 'b', label='Training Loss')
    plt.plot(epochs, val_loss, 'r', label='Validation Loss')
    plt.title('Training and Validation Loss')
    plt.legend()

    plt.show()

if __name__ == '__main__':
    from src.models.train import lstm_train
    history = lstm_train('sample_data_train.csv', 'sample_data_test.csv')
    plot_learning_curves(history)