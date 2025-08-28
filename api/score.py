# api/score.py 수정 버전

def calculate_score(travel_time, nearby_aed_count, hospital_grade=None, visitor_density=None):
    """
    Phase 4: 고도화된 안심 점수 계산
    
    Parameters:
    - travel_time: 가장 가까운 응급실까지 시간(초)
    - nearby_aed_count: 100m 내 AED 개수
    - hospital_grade: 병원 등급 (상급종합병원=3, 종합병원=2, 병원=1)
    - visitor_density: 방문객 밀도 (높음=3, 중간=2, 낮음=1)
    """
    
    # 기본 점수 계산
    base_score = 50
    
    # 1. 응급실 접근성 점수 (최대 30점)
    if travel_time > 0:
        if travel_time <= 180:  # 3분 이내
            er_score = 30
        elif travel_time <= 300:  # 5분 이내
            er_score = 25
        elif travel_time <= 600:  # 10분 이내
            er_score = 20
        elif travel_time <= 900:  # 15분 이내
            er_score = 15
        else:
            er_score = max(0, 30 - (travel_time / 60))
    else:
        er_score = 10
    
    # 2. AED 접근성 점수 (최대 20점)
    aed_score = min(20, nearby_aed_count * 5)
    
    # 3. Phase 4: 병원 등급 가산점 (최대 10점)
    grade_bonus = 0
    if hospital_grade:
        grade_bonus = hospital_grade * 3  # 상급종합=9, 종합=6, 일반=3
    
    # 4. Phase 4: 혼잡도 감점 (최대 -10점)
    density_penalty = 0
    if visitor_density:
        if visitor_density >= 3:  # 매우 혼잡
            density_penalty = -10
        elif visitor_density >= 2:  # 보통 혼잡
            density_penalty = -5
        else:  # 한적함
            density_penalty = 0
    
    # 최종 점수 계산
    total_score = base_score + er_score + aed_score + grade_bonus + density_penalty
    
    # 점수를 0-100 범위로 제한
    return max(0, min(100, int(total_score)))