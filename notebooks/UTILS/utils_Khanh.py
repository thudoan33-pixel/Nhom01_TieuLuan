import pandas as pd


def kiem_tra_thieu(df):
    so_luong = df.isna().sum()
    ty_le = so_luong / len(df) * 100

    ket_qua = pd.DataFrame({
        "So luong thieu": so_luong,
        "Ty le thieu (%)": ty_le.round(2)
    })

    return ket_qua[so_luong > 0]
def tinh_ty_le_tich_cuc(tich_cuc, tong):
    return tich_cuc / tong.where(tong > 0) * 100