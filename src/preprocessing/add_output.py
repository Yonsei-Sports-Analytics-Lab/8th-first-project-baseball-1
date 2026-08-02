import pandas as pd
from pathlib import Path

"""
지정된 파일의 'pitch_type' 컬럼을 바탕으로 원핫 인코딩된 'pitch_{구종}' 컬럼들을 추가합니다.
"""
def process_pitch_output(file_name: str, overwrite: bool = False):
    # 1. 경로 설정 및 파일 읽기
    root_dir = Path(__file__).resolve().parent.parent.parent
    file_path = root_dir / 'data' / 'processed' / file_name
    
    print(f"[{file_name}] 파일을 읽어오는 중...")
    df = pd.read_csv(file_path)
    
    # 결측치 방어 코드 (pitch_type이 nan이면 제외)
    if df['pitch_type'].isnull().any():
        print("pitch_type에 결측치가 존재하여 해당 행을 제거합니다.")
        df = df.dropna(subset=['pitch_type'])
        
    # 2. 총 구종 가짓수(unique) 구하기
    unique_pitch_types = df['pitch_type'].unique()
    print(f"발견된 구종 리스트: {unique_pitch_types}")
    
    # 3. 각 구종별로 속성 만들고 0.0으로 초기화 후 1.0 부여
    for p_type in unique_pitch_types:
        col_name = f'pitch_{p_type}'
        
        # 일단 모두 0.0으로 초기화
        df[col_name] = 0.0
        
        # pitch_type이 현재 구종(p_type)과 일치하는 행들만 찾아서 1.0으로 수정
        df.loc[df['pitch_type'] == p_type, col_name] = 1.0
        
    # 4. 저장 (overwrite 여부에 따라 분기)
    output_name = file_name
    if overwrite:
        save_path = file_path
    else:
        # 덮어쓰지 않을 경우 '_output' 접미사를 붙여서 새 파일로 저장
        output_name = file_name.replace('.csv', '_output.csv')
        save_path = file_path.parent / output_name
        
    df.to_csv(save_path, index=False)
    print(f"완료! {len(unique_pitch_types)}개의 새로운 'pitch_구종' 컬럼이 추가되었습니다.")
    
    return output_name

if __name__ == '__main__':
    process_pitch_output('sample_data_step7.csv', False)
    pass
