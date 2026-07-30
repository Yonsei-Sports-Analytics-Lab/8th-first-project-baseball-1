from src.preprocessing.add_ops import add_ops_feature

def main():
    # 처리할 데이터 파일명 지정 (data/processed/ 폴더 내에 존재해야 함)
    file_name = 'verlander_regular_season_v0.csv'
    
    print(f"[{file_name}] 파일에 대한 OPS 특성 추가 테스트를 시작합니다...")
    print("주의: 파일 내 타자 수에 따라 statcast 데이터를 크롤링하는 데 시간이 다소 걸릴 수 있습니다.")
    
    # 함수 실행
    add_ops_feature(file_name)
    
    print("\n테스트가 완료되었습니다. data/processed/ 폴더에서 생성된 _ops.csv 파일을 확인하세요.")

if __name__ == "__main__":
    main()
