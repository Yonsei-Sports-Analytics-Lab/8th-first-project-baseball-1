import pandas as pd
from pathlib import Path

pitch_type_dict = {
    # 패스트볼 계열
    "FF": "포심 패스트볼",
    "SI": "싱커",
    "FC": "커터",
    "FT": "투심 패스트볼",
    "FA": "일반 패스트볼",
    
    # 브레이킹 볼 계열
    "SL": "슬라이더",
    "CU": "커브볼",
    "ST": "스위퍼",
    "KC": "너클 커브",
    "SV": "슬러브",
    
    # 오프스피드 계열
    "CH": "체인지업",
    "FS": "스플리터",
    "FO": "포크볼",
    "KN": "너클볼",
    "EP": "이푸스",
    
    # 기타 상황 및 예외 판정
    "PO": "피치아웃",
    "IN": "고의사구",
    "AB": "자동 볼",
    "AS": "자동 스트라이크",
    "UN": "미분류 구종",
    "XX": "확인 불가 구종"
}

def merge_pitch_type(file_name: str, merge_tuples= None, overwrite: bool = False):
    """
    data/raw 폴더에 있는 파일에서 pitch_type을 읽어 고유값을 출력하고,
    두 번째 인풋(source_pitch)에 해당하는 구종을 모두 첫 번째 인풋(target_pitch)으로 덮어씁니다.
    """
    root_dir = Path(__file__).resolve().parent.parent.parent
    file_path = root_dir / 'data' / 'processed' / file_name
    
    if not file_path.exists():
        print(f"오류: 파일을 찾을 수 없습니다 -> {file_path}")
        return file_name

    print(f"[{file_name}] 파일을 읽어오는 중...")
    df = pd.read_csv(file_path)
    
    # 1. 현재 'pitch_type' 고유값 출력
    if 'pitch_type' in df.columns:
        unique_pitches = df['pitch_type'].unique()
        temp_output = [(str(i) + ': ' + pitch_type_dict[i]) for i in unique_pitches]
        print(f"\n현재 'pitch_type'의 종류: {temp_output}")
    else:
        print("경고: 파일에 'pitch_type' 컬럼이 존재하지 않습니다.")
        return None
        
    # 2. 값 대체하기 (인자가 없으면 사용자에게 직접 입력받음)
    target_pitch = ''
    source_pitch = ''
    if merge_tuples is None:
        merge_tuples = []
        print('구종 입력을 직접 받습니다. 대소문자 구분에 주의하여 입력해주십시오.')
        while True:
            target_temp = input("\n남길 구종 (첫 번째 input, 예: SL)\n입력을 그만두려면 X를 입력하시오: ").strip()
            if target_temp.lower() == 'x':
                break
            source_temp = input(f"'{target_pitch}'(으)로 덮어쓸 구종 (두 번째 input, 예: ST): ").strip()
            merge_tuples.append((target_temp, source_temp))
        if len(merge_tuples) == 0:
            print("입력값이 없습니다. 프로그램을 종료합니다.")
            return None

    for target_pitch, source_pitch in merge_tuples:
        print(f"\n'{source_pitch}' 구종을 모두 '{target_pitch}'(으)로 대체합니다...")
        
        # 조건에 맞는 행 찾아 값 변경 (벡터화 연산)
        df.loc[df['pitch_type'] == source_pitch, 'pitch_type'] = target_pitch
    
    # 3. 변경 후 고유값 다시 출력하여 확인
    new_unique_pitches = df['pitch_type'].unique()
    print(f"변경 후 'pitch_type'의 종류: {new_unique_pitches}\n")
    
    # 4. 저장 (overwrite 분기)
    output_name = file_name
    if overwrite:
        save_path = file_path
        print(f"기존 파일에 덮어씁니다: {save_path.name}")
    else:
        output_name = file_name.replace('.csv','_merged.csv')
        save_path = file_path.parent / output_name
        print(f"새로운 파일로 저장합니다: {save_path.name}")
        
    df.to_csv(save_path, index=False)
    
    return output_name

if __name__ == '__main__':
    merge_pitch_type('sample_data_step2.csv', overwrite=False)
