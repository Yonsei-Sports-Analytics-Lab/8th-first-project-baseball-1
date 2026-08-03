# 📂 Raw Data (원본 데이터)

이 폴더는 분석에 사용될 **가공되지 않은 원본 데이터(Raw Data)**를 보관하는 곳입니다. 
데이터의 무결성을 보장하기 위해, **이 폴더에 위치한 파일은 어떠한 경우에도 직접 수정해서는 안 됩니다.** 데이터 정제 및 변환 결과물은 반드시 `data/processed/` 폴더에 저장해 주세요.

## 📥 데이터 수집 및 세팅 방법

src.collection.pitcher_crawl 모듈을 활용하면 됩니다. 아래 명령어를 사용하세요:<br>
```
from src.collection.pitcher_crawl import pitcher_crawl

raw_file_name = pitcher_crawl(last_name, first_name, from_year, to_year)
```