from flask import Flask, jsonify, request
from flask_cors import CORS
from api.medical_data import get_aeds_near, get_ers_near
from api.navigation import get_travel_time
from api.score import calculate_score
import requests
import json
import os  # 배포용 추가
from config.keys import KAKAO_MOBILITY_API_KEY, PUBLIC_DATA_PORTAL_KEY

app = Flask(__name__)
CORS(app)

def search_popular_spots(keyword):
    """한국관광공사 API로 키워드에 맞는 인기 관광지 목록을 가져옵니다."""
    print(f"\n=== Phase 1: 인기 관광지 검색 시작 ===")
    print(f"검색어: {keyword}")
    
    try:
        # 한국관광공사 API 호출
        url = "http://apis.data.go.kr/B551011/KorService2/searchKeyword"
        params = {
            'serviceKey': PUBLIC_DATA_PORTAL_KEY,
            'keyword': keyword,
            'MobileOS': 'ETC',
            'MobileApp': 'SafeTrip',
            'arrange': 'P',  # P: 인기순 정렬
            'numOfRows': 10,  # 더 많은 결과를 가져와서 필터링
            'pageNo': 1,
            '_type': 'json'
        }
        
        print(f"API 호출 URL: {url}")
        print(f"파라미터: {params}")
        
        response = requests.get(url, params=params, timeout=10)
        print(f"응답 상태 코드: {response.status_code}")
        
        # JSON 파싱 시도
        try:
            data = response.json()
            print(f"JSON 파싱 성공")
        except json.JSONDecodeError:
            print("❌ JSON 파싱 실패! 원본 응답:")
            print(response.text[:500])  # 처음 500자만 출력
            
            # XML 응답인 경우 처리
            if "xml" in response.text.lower() or "<" in response.text[:10]:
                print("XML 형식으로 응답이 왔습니다. JSON으로 재요청합니다.")
                params['_type'] = 'json'
                response = requests.get(url, params=params, timeout=10)
                data = response.json()
            else:
                return []

        # API 응답 구조 확인
        if 'response' not in data:
            print(f"⚠️ 예상과 다른 응답 구조: {list(data.keys())}")
            return []
        
        spots = []
        body = data.get('response', {}).get('body', {})
        items = body.get('items', {})
        
        print(f"전체 검색 결과 수: {body.get('totalCount', 0)}개")
        
        if items and items.get('item'):
            item_list = items['item']
            if not isinstance(item_list, list):
                item_list = [item_list]
            
            print(f"받아온 항목 수: {len(item_list)}개")
            
            # 중복 제거 및 상위 5개 선택
            seen_titles = set()
            for item in item_list:
                title = item.get('title', '').replace('<b>', '').replace('</b>', '').strip()
                addr = item.get('addr1', '')
                
                # 제목과 주소가 있고, 중복되지 않은 경우만 추가
                if title and addr and title not in seen_titles:
                    spots.append({
                        "title": title,
                        "address": addr,
                        "tel": item.get('tel', ''),  # 전화번호 추가
                        "firstimage": item.get('firstimage', '')  # 이미지 URL 추가
                    })
                    seen_titles.add(title)
                    
                    if len(spots) >= 5:  # 최대 5개까지만
                        break
            
            print(f"✅ 최종 선택된 관광지: {len(spots)}개")
            for i, spot in enumerate(spots, 1):
                print(f"  {i}. {spot['title']}")
        else:
            print("⚠️ 검색 결과가 없습니다.")
            
            # 대체 검색어로 재시도
            if len(spots) == 0 and not keyword.endswith('관광'):
                print(f"'{keyword} 관광'으로 재검색 시도...")
                return search_popular_spots(f"{keyword} 관광")
        
        return spots
        
    except requests.exceptions.Timeout:
        print("❌ API 요청 시간 초과")
        return []
    except requests.exceptions.ConnectionError:
        print("❌ API 서버 연결 실패")
        return []
    except Exception as e:
        print(f"❌ 예상치 못한 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        return []

@app.route('/api/popular-spots')
def get_popular_spots():
    """Phase 1: 인기 관광지 검색 엔드포인트"""
    query = request.args.get('query')
    if not query:
        return jsonify({"error": "검색어가 필요합니다."}), 400
    
    print(f"\n📍 인기 관광지 검색 요청: {query}")
    spots = search_popular_spots(query)
    
    # 검색 결과가 없을 때 기본 추천
    if len(spots) == 0:
        print("검색 결과가 없어 기본 추천을 제공합니다.")
        # 서울의 대표 관광지를 하드코딩으로 제공 (백업용)
        if "서울" in query or "강남" in query:
            spots = [
                {"title": "코엑스", "address": "서울특별시 강남구 영동대로 513"},
                {"title": "봉은사", "address": "서울특별시 강남구 봉은사로 531"},
                {"title": "선릉", "address": "서울특별시 강남구 선릉로100길 1"},
            ]
        elif "부산" in query or "해운대" in query:
            spots = [
                {"title": "해운대해수욕장", "address": "부산광역시 해운대구 해운대해변로 264"},
                {"title": "동백섬", "address": "부산광역시 해운대구 동백로 116"},
                {"title": "부산아쿠아리움", "address": "부산광역시 해운대구 해운대해변로 266"},
            ]
    
    return jsonify(spots)

def geocode(query):
    """Kakao API를 사용하여 장소명을 좌표로 변환"""
    print(f"\n📍 좌표 변환 요청: {query}")
    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    headers = {"Authorization": f"KakaoAK {KAKAO_MOBILITY_API_KEY}"}
    params = {"query": query}
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        if data.get('documents'):
            location = data['documents'][0]
            lat, lon = float(location['y']), float(location['x'])
            print(f"✅ 좌표 변환 성공: ({lat}, {lon})")
            return lat, lon
        else:
            print(f"⚠️ 좌표를 찾을 수 없음")
    except Exception as e:
        print(f"❌ Geocoding 오류: {e}")
    
    return None, None

@app.route('/api/score')
def get_score_for_location():
    """안심 점수 계산 엔드포인트"""
    query = request.args.get('query')
    lat = request.args.get('lat')
    lon = request.args.get('lon')
    
    print(f"\n=== 안심 점수 계산 시작 ===")
    
    # Phase 3: 좌표가 직접 전달된 경우 (현재 위치)
    if lat and lon:
        start_lat = float(lat)
        start_lon = float(lon)
        query = "현재 위치"
        print(f"현재 위치 사용: ({start_lat}, {start_lon})")
    elif query:
        start_lat, start_lon = geocode(query)
        if start_lat is None:
            return jsonify({"error": "장소를 찾을 수 없습니다."}), 404
    else:
        return jsonify({"error": "검색어나 좌표가 필요합니다."}), 400

    # Phase 2: AED 상세 정보 수집
    print("\n📍 AED 정보 수집 중...")
    aed_list = []
    aed_info = get_aeds_near(start_lat, start_lon)
    nearby_aed_count = 0
    
    try:
        items = aed_info.get('response', {}).get('body', {}).get('items', {}).get('item')
        if items:
            if not isinstance(items, list):
                items = [items]
            
            for item in items:
                distance = float(item.get('distance', 999))
                if distance <= 0.3:  # 300m 이내
                    nearby_aed_count += 1
                    aed_list.append({
                        'name': item.get('buildPlace', 'AED 설치장소'),
                        'lat': float(item.get('wgs84Lat')),
                        'lon': float(item.get('wgs84Lon'))
                    })
            print(f"✅ 300m 내 AED: {nearby_aed_count}개")
    except Exception as e:
        print(f"❌ AED 데이터 파싱 오류: {e}")

    # Phase 2: 응급실 상세 정보 수집
    print("\n📍 응급실 정보 수집 중...")
    er_list = []
    nearby_ers_data = get_ers_near(start_lat, start_lon)
    er_name = "정보 없음"
    er_lat, er_lon = None, None
    
    try:
        items_data = nearby_ers_data.get('response', {}).get('body', {}).get('items')
        if isinstance(items_data, dict) and items_data.get('item'):
            er_items = items_data['item']
            if not isinstance(er_items, list):
                er_items = [er_items]
            
            if er_items:
                nearest_er_info = er_items[0]
                er_lat = float(nearest_er_info['YPos'])
                er_lon = float(nearest_er_info['XPos'])
                er_name = nearest_er_info['yadmNm']
                print(f"✅ 가장 가까운 응급실: {er_name}")
            
            # 주변 응급실 목록 (최대 5개)
            for er in er_items[:5]:
                er_list.append({
                    'name': er.get('yadmNm', '의료기관'),
                    'lat': float(er.get('YPos')),
                    'lon': float(er.get('XPos'))
                })
    except Exception as e:
        print(f"❌ 응급실 데이터 파싱 오류: {e}")

    # 이동 시간 계산
    travel_time = -1
    if er_lat is not None:
        print(f"\n📍 응급실까지 이동 시간 계산 중...")
        travel_info = get_travel_time(start_lon, start_lat, er_lon, er_lat)
        travel_time = travel_info.get('duration', -1)
        if travel_time > 0:
            print(f"✅ 이동 시간: {travel_time}초 ({travel_time//60}분 {travel_time%60}초)")
    
    # 안심 점수 계산
    score = calculate_score(travel_time, nearby_aed_count)
    print(f"\n🎯 최종 안심 점수: {score}점")

    return jsonify({
        "searched_location": query,
        "safety_score": score,
        "location_lat": start_lat,
        "location_lon": start_lon,
        "nearest_er": er_name,
        "travel_time_seconds": travel_time,
        "nearby_aeds_total": nearby_aed_count,
        "aeds": aed_list,
        "ers": er_list
    })

@app.route('/api/test')
def test_api():
    """API 테스트용 엔드포인트"""
    return jsonify({
        "status": "ok",
        "message": "안심여행 스텝 API가 정상 작동 중입니다!",
        "services": {
            "tour_api": "한국관광공사 API",
            "kakao_api": "카카오 지도 API",
            "medical_api": "응급의료 API"
        }
    })

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 안심여행 스텝 백엔드 서버 시작!")
    print("="*50)
    print("\n📌 Phase 1: 한국관광 데이터랩 연동 ✅")
    print("📌 Phase 2: 지도 시각화 ✅")
    print("📌 Phase 3: 현재 위치 기능 ✅")
    print("="*50 + "\n")
    
    # 배포 환경 감지
    is_production = os.environ.get('ENVIRONMENT') == 'production'
    port = int(os.environ.get('PORT', 5000))
    
    if is_production:
        print("🌐 프로덕션 모드로 실행 중...")
        app.run(host='0.0.0.0', port=port, debug=False)
    else:
        print("💻 개발 모드로 실행 중...")
        print(f"테스트: http://127.0.0.1:{port}/api/test")
        app.run(host='0.0.0.0', port=port, debug=True)