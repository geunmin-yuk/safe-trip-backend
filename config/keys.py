import os

# Render에서는 환경변수로, 로컬에서는 직접 입력
KAKAO_MOBILITY_API_KEY = os.environ.get('KAKAO_MOBILITY_API_KEY', 'your-local-kakao-key')
PUBLIC_DATA_PORTAL_KEY = os.environ.get('PUBLIC_DATA_PORTAL_KEY', 'your-local-public-data-key')

# 공공데이터포털 (국립중앙의료원, 심평원) 디코딩 키
PUBLIC_DATA_PORTAL_KEY = "6v6IQyG1guNocw2V4NbdewPkO91sax01PdIeRHw5UQLHMvo0tWWxIIzNMklVNwMeEeZ7BEoWk3ev4luhIDFB3A=="
# 행정안전부 긴급재난문자 API 키
MOIS_DISASTER_API_KEY = "8U6MLHG0NM766FN8"
# 카카오 모빌리티 REST API 키
KAKAO_MOBILITY_API_KEY = "a8538108a48354ab22f696ff56b0f135"