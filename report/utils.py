"""Hàm tiện ích thu thập dữ liệu đánh giá game từ Steam.

Đề tài: Yếu tố giá bán và đặc điểm sản phẩm ảnh hưởng đến mức độ hài lòng
của người chơi trên Steam.

Nhóm: 01
"""
import json
import random
import time

import requests

# Hai địa chỉ API. Địa chỉ cũ đã bị Steam đánh dấu "deprecated" nhưng vẫn có
# thể còn chạy; địa chỉ mới là IUserReviewsService/GetAppReviews.
URL_CU = "https://store.steampowered.com/appreviews/{appid}"
URL_MOI = "https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/"

# Các cột giữ lại cho mỗi đánh giá. KHÔNG có steamid và KHÔNG có nội dung
# đánh giá (bảo vệ quyền riêng tư, xem mục 2.4 của báo cáo).
CAC_COT = [
    "appid", "recommendationid", "language", "timestamp_created",
    "timestamp_updated", "voted_up", "votes_up", "votes_funny",
    "weighted_vote_score", "comment_count", "steam_purchase",
    "received_for_free", "written_during_early_access",
    "primarily_steam_deck", "author_num_games_owned", "author_num_reviews",
    "author_playtime_forever", "author_playtime_last_two_weeks",
    "author_playtime_at_review", "author_last_played",
    "review_length", "review_words", "ngay_cao",
]

CAC_COT_TOM_TAT = [
    "review_score", "review_score_desc", "total_positive",
    "total_negative", "total_reviews",
]


def goi_api(url, params, so_lan_thu=5, cho_co_ban=5.0, timeout=30):
    """Gọi API bằng GET, tự thử lại khi gặp lỗi tạm thời.

    - Thử lại (chờ tăng dần 5s, 10s, 20s...) khi: hết thời gian chờ, mất kết
      nối, HTTP 429 (bị giới hạn tốc độ), HTTP 5xx, hoặc phản hồi không phải JSON.
    - Nếu máy chủ gửi header Retry-After thì chờ đúng số giây đó.
    - Lỗi 4xx khác (trừ 429) là lỗi của yêu cầu, không thử lại, báo ngay.

    Trả về: dict (JSON đã giải mã). Ném RuntimeError nếu thử hết số lần.
    Người viết: Đoàn Anh Thư
    """
    loi_cuoi = "chưa có lỗi"
    for lan in range(1, so_lan_thu + 1):
        cho = cho_co_ban * 2 ** (lan - 1) + random.uniform(0, 1)
        try:
            r = requests.get(url, params=params, timeout=timeout)
        except (requests.Timeout, requests.ConnectionError) as e:
            loi_cuoi = f"lỗi mạng: {type(e).__name__}"
        else:
            if r.status_code == 200:
                try:
                    return r.json()
                except ValueError:
                    loi_cuoi = "phản hồi 200 nhưng không phải JSON"
            elif r.status_code == 429 or r.status_code >= 500:
                loi_cuoi = f"HTTP {r.status_code}"
                try:
                    cho = max(cho, float(r.headers["Retry-After"]))
                except (KeyError, ValueError):
                    pass
            else:
                raise RuntimeError(f"HTTP {r.status_code}: yêu cầu bị từ chối, không thử lại")
        if lan < so_lan_thu:
            print(f"   [thử lại {lan}/{so_lan_thu - 1}] {loi_cuoi} -> chờ {cho:.0f}s")
            time.sleep(cho)
    raise RuntimeError(f"Thất bại sau {so_lan_thu} lần thử ({loi_cuoi})")


def tao_tham_so(appid, cursor, endpoint, so_moi_trang=100):
    """Tạo (url, params) cho một trang đánh giá.

    endpoint = "cu"  : địa chỉ store.steampowered.com/appreviews/<appid>
    endpoint = "moi" : địa chỉ IUserReviewsService/GetAppReviews (input_json)
    Lấy đánh giá MỚI NHẤT (recent), mọi ngôn ngữ, mọi kiểu mua.
    Người viết: Đoàn Anh Thư
    """
    if endpoint == "cu":
        url = URL_CU.format(appid=appid)
        params = {
            "json": 1, "filter": "recent", "language": "all",
            "purchase_type": "all", "num_per_page": so_moi_trang,
            "cursor": cursor,
        }
    else:
        # filter=1 là giá trị enum của "Recent" theo suy luận từ tài liệu;
        # PHẢI đối chiếu lại trên trang Steamworks IUserReviewsService.
        url = URL_MOI
        params = {"input_json": json.dumps({
            "appid": appid, "cursor": cursor, "filter": 1,
            "languages": ["all"], "purchase_type": 1,
            "num_per_page": so_moi_trang,
        })}
    return url, params


def lam_phang_danh_gia(rv, appid, ngay_cao):
    """Chuyển một đánh giá (dict lồng nhau) thành một dòng phẳng.

    Bỏ steamid; chỉ giữ độ dài của nội dung đánh giá, không giữ nội dung.
    Người viết: Đoàn Anh Thư
    """
    a = rv.get("author") or {}
    van_ban = rv.get("review") or ""
    return {
        "appid": appid,
        "recommendationid": rv.get("recommendationid"),
        "language": rv.get("language"),
        "timestamp_created": rv.get("timestamp_created"),
        "timestamp_updated": rv.get("timestamp_updated"),
        "voted_up": rv.get("voted_up"),
        "votes_up": rv.get("votes_up"),
        "votes_funny": rv.get("votes_funny"),
        "weighted_vote_score": rv.get("weighted_vote_score"),
        "comment_count": rv.get("comment_count"),
        "steam_purchase": rv.get("steam_purchase"),
        "received_for_free": rv.get("received_for_free"),
        "written_during_early_access": rv.get("written_during_early_access"),
        "primarily_steam_deck": rv.get("primarily_steam_deck"),
        "author_num_games_owned": a.get("num_games_owned"),
        "author_num_reviews": a.get("num_reviews"),
        "author_playtime_forever": a.get("playtime_forever"),
        "author_playtime_last_two_weeks": a.get("playtime_last_two_weeks"),
        "author_playtime_at_review": a.get("playtime_at_review"),
        "author_last_played": a.get("last_played"),
        "review_length": len(van_ban),
        "review_words": len(van_ban.split()),
        "ngay_cao": ngay_cao,
    }


def lay_danh_gia_mot_game(appid, endpoint, ngay_cao, toi_da=200,
                          so_moi_trang=100, nghi=1.2):
    """Lấy tối đa `toi_da` đánh giá mới nhất của một game, có phân trang.

    Phân trang bằng cursor: lần đầu cursor="*", các lần sau dùng cursor do
    máy chủ trả về. Dừng khi: hết đánh giá, cursor không đổi, đã đủ số lượng,
    hoặc đã lấy hết theo total_reviews của game.
    Giữa hai trang luôn nghỉ `nghi` giây (+ ngẫu nhiên tới 0,3s).

    Trả về: (danh_sach_dong, tom_tat_game, so_lan_goi)
    Người viết: Đoàn Anh Thư
    """
    cac_dong, da_thay, tom_tat = [], set(), {}
    cursor, so_goi = "*", 0
    while len(cac_dong) < toi_da:
        url, params = tao_tham_so(appid, cursor, endpoint, so_moi_trang)
        data = goi_api(url, params)
        so_goi += 1
        d = data.get("response", data)          # API mới bọc trong "response"
        if not tom_tat and d.get("query_summary"):
            qs = d["query_summary"]
            tom_tat = {k: qs.get(k) for k in CAC_COT_TOM_TAT}
        ds = d.get("reviews") or []
        if not ds:
            break
        for rv in ds:
            rid = rv.get("recommendationid")
            if rid in da_thay:                  # bỏ đánh giá trùng giữa các trang
                continue
            da_thay.add(rid)
            cac_dong.append(lam_phang_danh_gia(rv, appid, ngay_cao))
        tong = tom_tat.get("total_reviews")
        if tong is not None and len(cac_dong) >= tong:
            break
        cursor_moi = d.get("cursor")
        if not cursor_moi or cursor_moi == cursor:
            break
        cursor = cursor_moi
        time.sleep(nghi + random.uniform(0, 0.3))
    return cac_dong[:toi_da], tom_tat, so_goi


import pandas as pd


def kiem_tra_thieu(df):
    """Thống kê số lượng và tỷ lệ phần trăm giá trị thiếu theo cột.

    Người viết: Trần Thị Kim Khánh
    """
    so_luong = df.isna().sum()
    ty_le = so_luong / len(df) * 100

    ket_qua = pd.DataFrame({
        "So luong thieu": so_luong,
        "Ty le thieu (%)": ty_le.round(2)
    })

    return ket_qua[so_luong > 0]


def tinh_ty_le_tich_cuc(tich_cuc, tong):
    """Tính tỷ lệ đánh giá tích cực (%) khi tổng lượt đánh giá lớn hơn 0.

    Người viết: Trần Thị Kim Khánh
    """
    return tich_cuc / tong.where(tong > 0) * 100

def classify_price(price):
    """Phân loại game theo mức giá bán USD.

    Người viết: Lê Thanh Hằng
    """
    if price == 0:
        return 'Free'
    elif price < 5:
        return 'Under 5 USD'
    elif price <= 15:
        return '5-15 USD'
    else:
        return 'Over 15 USD'


def calculate_total_reviews(positive, negative):
    """Tính tổng số lượt đánh giá của game.

    Người viết: Lê Thanh Hằng
    """
    return positive + negative