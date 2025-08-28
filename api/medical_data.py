import requests
from config.keys import PUBLIC_DATA_PORTAL_KEY

def get_aeds_near(lat, lon):
    """국립중앙의료원 API로 주변 AED 정보 조회"""
    url = "http://apis.data.go.kr/B552657/AEDInfoInqireService/getAedLcinfoInqire"
    params = {
        'serviceKey': PUBLIC_DATA_PORTAL_KEY,
        'WGS84_LON': str(lon),
        'WGS84_LAT': str(lat),
        'radius': '300',  # ⚠️ 반드시 10 → 100으로 수정!
        'pageNo': '1',
        'numOfRows': '999',
        '_type': 'json'
    }
    # ... 나머지 코드 동일
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching AED data: {e}")
        return None

def get_ers_near(lat, lon):
    """HIRA API로 주변 종합병원 이상급 의료기관 정보 조회 (거리순)"""
    url = "http://apis.data.go.kr/B551182/hospInfoServicev2/getHospBasisList"
    params = {
        'serviceKey': PUBLIC_DATA_PORTAL_KEY,
        'xPos': str(lon),
        'yPos': str(lat),
        'radius': '5000',
        'clCd': '11',  # 종합병원
        'pageNo': '1',
        'numOfRows': '10',
        '_type': 'json'
    }
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching HIRA ER data: {e}")
        return None