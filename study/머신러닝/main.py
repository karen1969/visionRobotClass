import os
import zipfile
import requests


# 데이터 다운로드
def dataDowload():
    # 데이터 저장 경로
    DATA_DIR = "data"
    ZIP_PATH = os.path.join(DATA_DIR, "pedestrians.zip")
    EXTRACT_DIR = os.path.join(DATA_DIR, "pedestrian_traffic_data")

    os.makedirs(DATA_DIR, exist_ok=True)

    # UCI 공식 파일 다운로드 주소
    URL = (
        "https://archive.ics.uci.edu/static/public/"
        "536/pedestrian+in+traffic+dataset.zip"
    )

    print("데이터 다운로드 시작...")

    response = requests.get(URL, timeout=120)
    response.raise_for_status()

    with open(ZIP_PATH, "wb") as f:
        f.write(response.content)

    print("다운로드 완료!")

    # ZIP 압축 해제
    with zipfile.ZipFile(ZIP_PATH, "r") as zip_ref:
        zip_ref.extractall(DATA_DIR)

    # tracks.csv 위치 검색
    tracks_path = None

    for root, dirs, files in os.walk(DATA_DIR):
        if "tracks.csv" in files:
            tracks_path = os.path.join(root, "tracks.csv")
            break

    if tracks_path is None:
        raise FileNotFoundError(
            "tracks.csv를 찾을 수 없습니다. "
            "UCI 다운로드 페이지에서 파일을 확인하세요."
        )

    print("tracks.csv:", tracks_path)



#데이터 로딩 및 탐색적 데이터 분석(EDA)
def eda():
    import pandas as pd
    import numpy as np

    COLS = [
        "oid", "timestamp", "x", "y",
        "body_roll", "body_pitch", "body_yaw",
        "head_roll", "head_pitch", "head_yaw",
        "other_oid", "other_class", "other_x", "other_y"
    ]

    df = pd.read_csv(
        tracks_path,
        header=None,
        names=COLS,
        na_values=["None", "none", ""],
        skipinitialspace=True
    )

    # 첫 번째 행이 헤더로 들어온 경우 제거
    df["oid"] = pd.to_numeric(df["oid"], errors="coerce")
    df = df.dropna(subset=["oid", "timestamp", "x", "y"])

    df["oid"] = df["oid"].astype(int)

    # 시간순 정렬
    df = df.sort_values(
        ["oid", "timestamp"]
    ).reset_index(drop=True)

    print("\n===== 데이터 크기 =====")
    print(df.shape)

    print("\n===== 데이터 정보 =====")
    print(df.info())

    print("\n===== 데이터 샘플 =====")
    print(df[["oid", "timestamp", "x", "y"]].head(10))

    print("\n===== 보행자별 데이터 개수 =====")
    print(df.groupby("oid").size())

    print("\n===== 결측치 확인 =====")
    print(df.isnull().sum())

if __name__ == "__main__" :
     dataDowload()    