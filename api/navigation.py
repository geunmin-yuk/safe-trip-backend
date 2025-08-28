import requests
from config.keys import KAKAO_MOBILITY_API_KEY

def get_travel_time(start_lon, start_lat, end_lon, end_lat):
    """카카오 모빌리티 API로 두 지점 간의 예상 이동 시간(초)을 가져옵니다."""
    url = "https://apis-navi.kakaomobility.com/v1/directions"
    headers = {"Authorization": f"KakaoAK {KAKAO_MOBILITY_API_KEY}"}
    params = {"origin": f"{start_lon},{start_lat}", "destination": f"{end_lon},{end_lat}"}
    
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        result_data = response.json()

        # 카카오 API가 성공(코드 0) 응답을 주었는지 직접 확인
        if result_data.get('routes') and result_data['routes'][0]['result_code'] == 0:
            duration_seconds = result_data['routes'][0]['summary']['duration']
            return {"status": "success", "duration": duration_seconds}
        else:
            # 성공이 아닐 경우(길을 못찾는 등), 카카오의 메시지를 기록
            error_msg = result_data.get('routes', [{}])[0].get('result_msg', 'Unknown Error')
            print(f"Kakao API Logical Error: {error_msg}")
            return {"status": "error", "message": error_msg, "duration": -1}
            
    except Exception as e:
        print(f"An unexpected network or code error occurred: {e}")
        return {"status": "error", "message": str(e), "duration": -1}