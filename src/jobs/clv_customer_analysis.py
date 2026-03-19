# ============================================================
# BG-NBD + Gamma-Gamma CLV Modeling
# ============================================================
# Dùng dữ liệu mua hàng trong quá khứ để ước lượng giá trị mà mỗi khách hàng có thể mang lại trong tương lai (CLV)
# Trả lời 4 câu hỏi lớn:
    # 1. Khách đã mua bao nhiêu lần (quá khứ)?
    # 2. Họ có khả năng quay lại mua nữa không (tương lai)?
    # 3. Mỗi lần mua, sản lượng là bao nhiêu?
    # 4. Trong X ngày tới, tổng sản lượng kỳ vọng là bao nhiêu?

# Phương pháp:
# - Sử dụng mô hình BG-NBD để dự đoán số lần mua trong tương lai
# - Sử dụng mô hình Gamma-Gamma để dự đoán sản lượng đơn hàng trung bình
# - Kết hợp hai mô hình trên để tính Customer Lifetime Value (CLV)


# Note: Sử dụng dữ liệu mua hàng của 12 tháng liền trước ngày run script để train model
# ============================================================


# ------------------------------------------------------------
# 1. Import libraries
# ------------------------------------------------------------
import pandas as pd
import numpy as np
from lifetimes import BetaGeoFitter
from lifetimes import GammaGammaFitter
from lifetimes.utils import summary_data_from_transaction_data
from sqlalchemy import create_engine
from typing import Optional


# ------------------------------------------------------------
# 2. Date utils
# ------------------------------------------------------------

def infer_analysis_date_from_run_date(run_date: pd.Timestamp) -> pd.Timestamp:
    """
    run_date: ngày job chạy
    analysis_date = ngày đầu tiên của tháng run script

    analysis_date luôn <= run_date
    
    """
    if run_date is None:
        run_date = pd.Timestamp.today().normalize()
    else:
        run_date = pd.to_datetime(run_date)

    analysis_date = run_date.replace(day=1).normalize()

    return analysis_date


def end_of_day(ts: pd.Timestamp) -> pd.Timestamp:
    return ts + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)


def build_evaluation_window(analysis_date: str):
    """
    analysis_date: luôn là ngày 01 của tháng chạy job
    kỳ đánh giá (evaluation window): 12 tháng liền trước analysis_date
    """
    d = pd.to_datetime(analysis_date).normalize()

    if d.day != 1:
        raise ValueError("analysis_date must be first day of month")

    evaluation_start_date = (d - pd.DateOffset(months=12)).replace(day=1)
    evaluation_end_date = end_of_day(d - pd.Timedelta(days=1))

    return evaluation_start_date, evaluation_end_date



# ------------------------------------------------------------
# 3. IO
# ------------------------------------------------------------

DB_URL = "postgresql+psycopg2://postgres:postgres@172.17.90.120:5432/postgres"
SOURCE_QUERY = "select * from test.khsx_dim_sales_order"

def get_engine():
    return create_engine(DB_URL)

def load_source_data(engine) -> pd.DataFrame:
    df = pd.read_sql(SOURCE_QUERY, engine)
    return df

def get_engine():
    return create_engine(DB_URL)

def load_source_data(engine) -> pd.DataFrame:
    df = pd.read_sql(SOURCE_QUERY, engine)
    return df


def write_output_to_postgres(
    df: pd.DataFrame,
    engine,
    table_name: str,
    schema: str = "public",
    if_exists: str = "append",
):
    df.to_sql(
        name=table_name,
        con=engine,
        schema=schema,
        if_exists=if_exists,        # "append" | "replace" | "fail"
        index=False,
        method="multi",
        chunksize=1000,
    )



# ------------------------------------------------------------
# 3. Transform transaction data → customer summary
# ------------------------------------------------------------

# summary gồm:
# - frequency: số lần khách quay lại mua hàng (không tính lần đầu)
# - recency: thời gian từ lần mua đầu → lần mua gần nhất là bao lâu
# - T: thời gian từ lần mua đầu → thời điểm kết thúc quan sát
# - monetary_value: sản lượng đơn hàng trung bình


def build_summary(
    df_orders: pd.DataFrame,
    analysis_date: pd.Timestamp,
    run_date: pd.Timestamp,
    evaluation_start_date: Optional[pd.Timestamp] = None,
    evaluation_end_date: Optional[pd.Timestamp] = None
) -> pd.DataFrame:

    df = df_orders.copy()

    # aggregate vì mỗi customer_order_id nhiều hơn 1 line
    df_orders_agg = (
        df.groupby(
            ["customer_key", "customer_order_id"],
            as_index=False
        )
        .agg(
            customer_date=("customer_date", "min"),     # cover trường hợp 1 customer_order_id có nhiều hơn 1 customer_date
            monetary_value=("qty_adj", "sum")
        )
    )

    # Build lifetimes summary
    summary = summary_data_from_transaction_data(
        transactions=df_orders_agg,
        customer_id_col="customer_key",
        datetime_col="customer_date",
        monetary_value_col="monetary_value",
        observation_period_end=evaluation_end_date,
    ).reset_index()

    # Add snapshot metadata
    summary["analysis_date"] = analysis_date
    summary["last_modified_date"] = run_date
    summary["evaluation_start_date"] = evaluation_start_date
    summary["evaluation_end_date"] = evaluation_end_date


    return summary


# ------------------------------------------------------------
# 4. Train BG-NBD model (purchase frequency)
# ------------------------------------------------------------
# dự đoán số lần khách quay lại đặt hàng => bắt buộc frequency > 0 \
# (vì khách chỉ mua 1 lần duy nhất chưa đủ thông tin để suy ra hành vi lặp lại)

def train_bg_nbd(summary: pd.DataFrame) -> BetaGeoFitter:
    """  
    BG-NBD dùng:
    - Negative Binomial -> mô hình hóa số lần mua (tham số r, alpha)
    - Beta distribution -> mô hình hóa xác suất churn (tham số a, b)

    Mô hình:
    - Fit toàn bộ khách hàng cùng lúc
    - Học phân phối hành vi của toàn population trên 4 tham số r, alpha, a, b
    - Sau đó suy ra xác suất cho từng cá nhân 
    
    """

    summary_bg = summary[summary["frequency"] > 0]

    bgf = BetaGeoFitter(penalizer_coef=0.001) # gán hệ số phạt để ngăn model học quá “cực đoan” từ dữ liệu nhiễu
    bgf.fit(
        summary_bg["frequency"],
        summary_bg["recency"],
        summary_bg["t"]
    )
    return bgf


# ------------------------------------------------------------
# 5. Train Gamma-Gamma model (monetary value)
# ------------------------------------------------------------
# dự đoán sản lượng trung bình lỗi lần đặt hàng

def train_gamma_gamma(summary: pd.DataFrame) -> GammaGammaFitter:
    """
    Mô hình Gamma-Gamma:
    - Dùng Gamma distribution để mô hình hóa giá trị mua
    - Dùng Bayesian shrinkage:
        + Khách mua ít -> kéo về mean chung
        + Khách mua nhiều -> tin nhiều vào dữ liệu riêng

       
    Train Gamma-Gamma model
    
    Giả định:
    - Monetary value độc lập với frequency (người mua nhiều lần không nhất thiết có tổng sản lượng mua cao)
    - Monetary value ổn định theo thời gian (không có trend làm tăng/giảm mạnh sản lượng mua)

    """

    summary_gg = summary[
        (summary["frequency"] > 0) &
        (summary["monetary_value"] > 0)
    ]

    ggf = GammaGammaFitter(penalizer_coef=0.01)     # gán hệ số phạt = 0.01 do monetary biến động mạnh
    ggf.fit(
        summary_gg["frequency"],
        summary_gg["monetary_value"]
    )

    return ggf



# # ------------------------------------------------------------
# # 6. Predict CLV
# # ------------------------------------------------------------

# CLV = Số lần mua kỳ vọng x Sản lượng mua trung bình

def predict_clv(
    summary: pd.DataFrame,
    bgf: BetaGeoFitter,
    ggf: GammaGammaFitter,
    horizon_days: int = 180        # dự đoán trong 180 ngày kế tiếp
    # discount_rate: float = 0.01     # giả định tiền tương lai ít giá trị hơn tiền hiện tại
) -> pd.DataFrame:

    summary_clv = summary.copy()

    mask = (
        (summary_clv["frequency"] > 0) &
        (summary_clv["monetary_value"] > 0)
    )

    summary_clv.loc[mask, "predicted_purchases"] = bgf.predict(
        horizon_days,
        summary_clv.loc[mask, "frequency"],
        summary_clv.loc[mask, "recency"],
        summary_clv.loc[mask, "t"]
    )

    summary_clv.loc[mask, "expected_avg_value"] = (
        ggf.conditional_expected_average_profit(
            summary_clv.loc[mask, "frequency"],
            summary_clv.loc[mask, "monetary_value"]
        )
    )

    # fix predicted_purchases = infinity khi frequency = 1
    summary_clv.loc[summary_clv["frequency"] <= 1, "predicted_purchases"] = np.nan
    summary_clv["predicted_purchases"] = summary_clv["predicted_purchases"].replace(
            [np.inf, -np.inf],
            np.nan
    )

    summary_clv.loc[mask, "clv"] = (
        summary_clv.loc[mask, "predicted_purchases"] *
        summary_clv.loc[mask, "expected_avg_value"]
    )

    # bỏ cách tính này do customer_lifetime_value trả về CLV của entire lifetime
    # summary_clv.loc[mask, "clv"] = ggf.customer_lifetime_value(
    #     bgf,
    #     summary_clv.loc[mask, "frequency"],
    #     summary_clv.loc[mask, "recency"],
    #     summary_clv.loc[mask, "t"],
    #     summary_clv.loc[mask, "monetary_value"],
    #     time=horizon_days,
    #     # discount_rate=discount_rate,
    #     freq="D"
    # )

    return summary_clv


# ------------------------------------------------------------
# 9. Main pipeline
# ------------------------------------------------------------

def main():

    # Infer dates
    run_date = pd.Timestamp.now(tz="Asia/Ho_Chi_Minh").tz_localize(None).replace(microsecond=0)
    analysis_date = infer_analysis_date_from_run_date(run_date)
    evaluation_start_date, evaluation_end_date = build_evaluation_window(analysis_date)


    # Load data
    engine = get_engine()
    df = load_source_data(engine)


    # Filter window
    df = df[df["customer_date"].between(evaluation_start_date, evaluation_end_date)].copy()
    
    # Feature engineering 
    summary = build_summary(df, analysis_date, run_date, evaluation_start_date, evaluation_end_date)
    summary.columns = summary.columns.str.lower()

    # Train models
    bgf = train_bg_nbd(summary)
    ggf = train_gamma_gamma(summary)


    # Predict CLV
    clv_df = predict_clv(summary, bgf, ggf)
    clv_df = clv_df.reset_index()
    clv_df.drop(columns=["index"], inplace=True)


    write_output_to_postgres(
        df=clv_df,
        engine=engine,
        table_name="customer_clv_prediction",
        schema="raw",
        if_exists="append",
    )

# ------------------------------------------------------------
# 10. Entry point
# ------------------------------------------------------------

if __name__ == "__main__":
    main()