import requests
import json

# --- 설정 부분 ---
# 당신의 공공데이터포털 API 키를 여기에 붙여넣으세요.
API_KEY = "6v6IQyG1guNocw2V4NbdewPkO91sax01PdIeRHw5UQLHMvo0tWWxIIzNMklVNwMeEeZ7BEoWk3ev4luhIDFB3A=="
# 테스트할 위치 (충남대학교)
LATITUDE = 36.3667  # 위도
LONGITUDE = 127.3444 # 경도
# ----------------

def test_ers_api(lat, lon):
    """응급실 API를 테스트합니다."""
    print("--- 1. 응급실 API 테스트 시작 (반경 5km) ---")
    url = "http://apis.data.go.kr/B552657/ErmctInfoInqireService/getEgytLcinfoInqire"
    params = {
        'serviceKey': API_KEY,
        'WGS84_LON': str(lon),
        'WGS84_LAT': str(lat),
        'radius': '5000',
        'pageNo': '1',
        'numOfRows': '10',
        '_type': 'json'
    }
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        print(json.dumps(data, indent=2, ensure_ascii=False))
        print("--- 응급실 API 테스트 성공 ---\n")
    except Exception as e:
        print(f"!!! 응급실 API 테스트 실패: {e} !!!\n")

def test_aeds_api(lat, lon):
    """AED API를 테스트합니다."""
    print("--- 2. AED API 테스트 시작 (반경 1km) ---")
    url = "http://apis.data.go.kr/B552657/AEDInfoInqireService/getAedLcinfoInqire"
    params = {
        'serviceKey': API_KEY,
        'WGS84_LON': str(lon),
        'WGS84_LAT': str(lat),
        'radius': '1000',
        'pageNo': '1',
        'numOfRows': '10',
        '_type': 'json'
    }
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        print(json.dumps(data, indent=2, ensure_ascii=False))
        print("--- AED API 테스트 성공 ---")
    except Exception as e:
        print(f"!!! AED API 테스트 실패: {e} !!!")

# --- 메인 실행 코드 ---
if __name__ == '__main__':
    test_ers_api(LATITUDE, LONGITUDE)
    test_aeds_api(LATITUDE, LONGITUDE)