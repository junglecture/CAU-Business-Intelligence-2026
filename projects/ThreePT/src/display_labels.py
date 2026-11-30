"""Korean display labels. Preserve original values for model inputs and audit."""
import pandas as pd

DESCRIPTORS = {
    'APARTMENT ONLY': '개별 세대의 난방·온수 문제',
    'ENTIRE BUILDING': '건물 전체의 난방·온수 문제',
    'Blocked - Construction': '공사로 인한 통행 방해',
    'Cave-in': '도로 함몰',
    'Crack Sealing': '도로 균열 메우기',
    'Crash Cushion Defect': '충격 흡수 시설 결함',
    'Defacement': '도로 시설물 훼손',
    'Defective Hardware': '도로 부속 시설 결함',
    'Depression Maintenance': '도로가 내려앉은 부분 보수',
    'Dumpster - Construction Waste': '공사 폐기물 수거함 관련 문제',
    'Failed Street Repair': '도로 보수 후 재손상',
    'Guard Rail - Street': '도로 가드레일 문제',
    'Hummock': '도로 표면 솟음',
    'Line/Marking - After Repaving': '재포장 후 도로 표시 문제',
    'Line/Marking - Faded': '도로 표시 지워짐',
    'Maintenance Cover': '점검용 덮개 관련 문제',
    'Plate Condition - Anti-Skid': '도로 덮개판 미끄럼 방지 문제',
    'Plate Condition - Noisy': '도로 덮개판 소음',
    'Plate Condition - Open': '도로 덮개판 열림',
    'Plate Condition - Shifted': '도로 덮개판 위치 이탈',
    'Pothole': '도로 파임(포트홀)',
    'Rough, Pitted or Cracked Roads': '도로 표면 불량·파임·균열',
    'Strip Paving': '도로 부분 포장 관련 문제',
    'Suspected Street Cut': '도로 굴착 의심',
    'Unsafe Worksite': '공사 현장 안전 문제',
    'Wear & Tear': '도로 마모·노후화',
}


def descriptor_label(value):
    if pd.isna(value):
        return '분류 정보 없음'
    return DESCRIPTORS.get(str(value), f'기타 신고 분류 · {value}')
