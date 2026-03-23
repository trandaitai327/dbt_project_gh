# ============================================================
# CUSTOMER SEGMENTATION WITH RFM + KMEANS
# Refactored to production-style single-file pipeline
# ============================================================

# ======================
# 1. IMPORTS
# ======================
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import pytz
from dateutil.relativedelta import relativedelta
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import os
import warnings
warnings.filterwarnings('ignore')

from sqlalchemy import create_engine

# ======================
# 2. GLOBAL CONFIG
# ======================

# Display
# plt.style.use("seaborn-v0_8-darkgrid")
# sns.set_palette("husl")
# pd.set_option("display.max_columns", None)

# Database
DB_URL = os.environ.get("DWH_DATABASE_URL", "")
SOURCE_QUERY = "select * from test.khsx_dim_sales_order"

# Modeling
K = 8
RANDOM_STATE = 42
N_INIT = 10
MAX_ITER = 300


# Force data type
FLOAT_COLS = [
    'frequency',
    'monetary',
    'recency',
    'frequency_model',
    'monetary_model',
    'recency_inverted',
    'recency_norm',
    'frequency_norm',
    'monetary_norm'
]

def ensure_float_columns(df, cols):
    for c in cols:
        if c in df.columns:
            df[c] = df[c].astype("float64")
    return df



BASE_DIR = os.path.dirname(os.path.abspath(__file__))  
# # = /home/devops/e2e-data-platform/src/jobs
PROJECT_ROOT = os.path.dirname(os.path.dirname(BASE_DIR))  
# = /home/devops/e2e-data-platform

DBT_PROJECT_PATH = os.path.join(PROJECT_ROOT, "dbt_project")

# SEEDS_PATH = os.path.join(DBT_PROJECT_PATH, "seeds")
# OUTPUT_PATH = os.path.join(SEEDS_PATH, "stg_customer_segmentation.csv")


# def ensure_dir(path): 
#     if not os.path.exists(path): 
#         os.makedirs(path)


# ======================
# 3. DATE UTILS
# ======================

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


# ======================
# 4. IO
# ======================
def get_engine():
    if not DB_URL:
        raise RuntimeError("DWH_DATABASE_URL environment variable is not set")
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




# ======================
# 5. BUILD SNAPSHOT
# ======================
def build_customer_snapshot(
    df_orders: pd.DataFrame,
    analysis_date: pd.Timestamp,
    run_date: pd.Timestamp,
    evaluation_start_date: pd.Timestamp,
    evaluation_end_date: pd.Timestamp,
    ) -> pd.DataFrame:
    """
    Build RFM snapshot từ khsx_dim_sales_orders đã được filter theo window
    """

    # base aggregation
    g = (
        df_orders.groupby("customer_key")
        .agg(
            first_order_date=("customer_date", "min"),
            last_order_date=("customer_date", "max"),            
            frequency=("customer_order_id", "nunique"),
            monetary=("qty_adj", "sum")
        )
        .reset_index()
    )

    # add column recency
    effective_last_order_date = g["last_order_date"].clip(upper=analysis_date)
    g["recency"] = (analysis_date - effective_last_order_date).dt.days
    g["recency"] = g["recency"].clip(lower=0)

    # add tier column
    p90 = g["frequency"].quantile(0.9)
    g["tier"] = "SMALL"
    g.loc[g["frequency"] >= p90, "tier"] = "LARGE"
    
    # Add snapshot metadata
    g["analysis_date"] = analysis_date
    g["last_modified_date"] = run_date
    g["evaluation_start_date"] = evaluation_start_date
    g["evaluation_end_date"] = evaluation_end_date

    return g


# ======================
# 6. FEATURE ENGINEERING
# ======================

def cap_outliers_by_tier(rfm_df: pd.DataFrame) -> pd.DataFrame:

    rfm_df = rfm_df.copy()

    rfm_df["frequency_model"] = rfm_df["frequency"]
    rfm_df["monetary_model"] = rfm_df["monetary"]    

    for tier, q in [("SMALL", 0.99), ("LARGE", 0.97)]:
        mask = rfm_df["tier"] == tier

        cap_f = rfm_df.loc[mask, "frequency_model"].quantile(q)
        cap_m = rfm_df.loc[mask, "monetary_model"].quantile(q)

        rfm_df.loc[mask, "frequency_model"] = rfm_df.loc[mask, "frequency_model"].clip(upper=cap_f)
        rfm_df.loc[mask, "monetary_model"] = rfm_df.loc[mask, "monetary_model"].clip(upper=cap_m)

    return rfm_df


def scale_rfm(rfm_df: pd.DataFrame):

    rfm_df = rfm_df.copy()

    # Invert recency
    rfm_df["recency_inverted"] = rfm_df["recency"].max() - rfm_df["recency"]

    scaler = StandardScaler()
    rfm_scaled = scaler.fit_transform(
        rfm_df[["recency_inverted", "frequency_model", "monetary_model"]]
    )

    rfm_scaled_df = pd.DataFrame(
        rfm_scaled,
        columns=["recency_norm", "frequency_norm", "monetary_norm"],
        index=rfm_df.index,
    )

    rfm_df = pd.concat([rfm_df, rfm_scaled_df], axis=1)

    return rfm_df, rfm_scaled


# ======================
# 7. MODELING - KMEANS
# ======================
def run_kmeans(rfm_df: pd.DataFrame, rfm_scaled: np.ndarray) -> pd.DataFrame:
    kmeans = KMeans(
        n_clusters=K,
        random_state=RANDOM_STATE,
        n_init=N_INIT,
        max_iter=MAX_ITER
    )

    rfm_df = rfm_df.copy()
    rfm_df["cluster_kmeans"] = kmeans.fit_predict(rfm_scaled)

    return rfm_df, kmeans



# ======================
# 8. BUSINESS SEGMENTATION
# ======================
class KMeansRFMSegmentAssigner:
    """
    - Build profile từng cluster
    - Rank R F M
    - Tính rfm_score
    - Gán segment theo rule business
    """

    def __init__(self):
        self.cluster_profile_ = None
        self.cluster_to_segment_ = None

    def fit(self, rfm_df: pd.DataFrame):
        """ 
        - Group theo cluster_kmeans
                - Tính:
                    + Số khách
                    + recency_mean
                    + frequency_mean
                    + monetary_mean
                - Tạo rank cho từng chiều:
                    + r_rank: recency nhỏ hơn => tốt hơn
                    + f_rank: frequency lớn hơn => tốt hơn
                    + m_rank: monetary lớn hơn => tốt hơn
                - Tính điểm tổng hợp:
                    rfm_score = r_rank + f_rank + m_rank

                Lưu kết quả vào:
                    self.cluster_profile_
        """

        profile = (
            rfm_df
            .groupby("cluster_kmeans")
            .agg(
                customers=("customer_key", "count"),
                recency_mean=("recency", "mean"),
                frequency_mean=("frequency", "mean"),
                monetary_mean=("monetary", "mean"),
            )
            .reset_index()
        )

        # Tạo rank cho từng chiều:
        # r_rank: recency nhỏ hơn => tốt hơn
        # f_rank: frequency lớn hơn => tốt hơn
        # m_rank: monetary lớn hơn => tốt hơn
        profile["r_rank"] = profile["recency_mean"].rank(ascending=True)
        profile["f_rank"] = profile["frequency_mean"].rank(ascending=False)
        profile["m_rank"] = profile["monetary_mean"].rank(ascending=False)

        # Điểm tổng hợp: càng nhỏ càng tốt
        profile["rfm_score"] = profile["r_rank"] + profile["f_rank"] + profile["m_rank"]

        profile["customer_segment"] = profile.apply(self._assign_segment_rule, axis=1)

        self.cluster_profile_ = profile
        self.cluster_to_segment_ = dict(zip(profile["cluster_kmeans"], profile["customer_segment"]))

        return self


    def transform(self, rfm_df: pd.DataFrame):
        """ 
        - Gán segment cho từng khách hàng dựa trên cluster_kmeans
        """
        rfm_df = rfm_df.copy()
        rfm_df["customer_segment"] = rfm_df["cluster_kmeans"].map(self.cluster_to_segment_)

        # join profile để lấy mean theo cluster
        profile_cols = self.cluster_profile_[
            ["cluster_kmeans", "recency_mean", "frequency_mean", "monetary_mean"]
        ]

        rfm_df = rfm_df.merge(
            profile_cols,
            on="cluster_kmeans",
            how="left"
        )

        return rfm_df

    def fit_transform(self, rfm_df: pd.DataFrame):
        return self.fit(rfm_df).transform(rfm_df)



# ======================
# 9. BUSINESS RULE
# ======================

    """ 
    Triết lý:
    --------
    - Dùng rfm_score như trục 1 chiều: tốt -> xấu
    - Nhưng vẫn có rule đặc biệt cho:
        + Key Accounts (khách cực kỳ quan trọng về tiền & tần suất)

    Ý nghĩa các segment:
    --------------------
    - Key Accounts: Nhóm khách chiến lược, mang lại doanh thu cực lớn, mua cực thường xuyên
    - Champions: Nhóm khách rất tốt, gần với Key Accounts
    - Loyal Customers: Nhóm khách mua đều, ổn định, giá trị tốt
    - Potential Loyalists: Nhóm khách còn mới / đang lên, có tiềm năng nuôi dưỡng
    - Need Attention: Nhóm khách có dấu hiệu giảm tương tác
    - At Risk: Nhóm khách có nguy cơ rời bỏ rất cao
    - Hibernating: Nhóm khách gần như đã mất

    Lưu ý:
    -------
    - Các ngưỡng rfm_score là NGƯỠNG THEO THỨ HẠNG, KHÔNG PHẢI NGƯỠNG TUYỆT ĐỐI.
    - Khi scale business thay đổi, logic phân tầng vẫn giữ được ý nghĩa.

    """

    def _assign_segment_rule(self, row: pd.Series) -> str:
    
        r_rank = row["r_rank"]
        f_rank = row["f_rank"]
        m_rank = row["m_rank"]
        score = row["rfm_score"]

        if m_rank == 1 and f_rank == 1:
            return "1. Key Accounts"

        if score <= 6:
            return "2. Champions"

        if score <= 9:
            return "3. Loyal Customers"

        if score <= 13:
            return "4. Potential Loyalists"

        if score <= 16:
            return "5. Need Attention"

        if score <= 19:
            return "6. At Risk"

        return "7. Hibernating"


# ad-hoc: bổ sung recency_median, frequency_median, monetary_median để visualize trên BI
def enrich_with_segment_profile(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add segment-level median R, F, M to each customer row
    """

    segment_profile = (
        df.groupby("customer_segment")
          .agg(
              recency_median=("recency", "median"),
              frequency_median=("frequency", "median"),
              monetary_median=("monetary", "median"),
              segment_customer_count=("customer_key", "nunique")
          )
          .reset_index()
    )

    df = df.merge(segment_profile, on="customer_segment", how="left")

    return df



# ======================
# 10. MAIN PIPELINE
# ======================
def main():

    # ======================
    # Infer dates
    # ======================
    run_date = pd.Timestamp.now(tz="Asia/Ho_Chi_Minh").tz_localize(None).replace(microsecond=0)
    analysis_date = infer_analysis_date_from_run_date(run_date)
    evaluation_start_date, evaluation_end_date = build_evaluation_window(analysis_date)

    # ======================
    # Load data
    # ======================    
    engine = get_engine()
    df = load_source_data(engine)


    # ======================
    # Filter window
    # ======================

    df = df[df["customer_date"].between(evaluation_start_date, evaluation_end_date)].copy()

    # ======================
    # Build RFM snapshot
    # ======================
    rfm_df = build_customer_snapshot(
        df_orders=df,
        analysis_date=analysis_date,
        run_date=run_date,
        evaluation_start_date=evaluation_start_date,
        evaluation_end_date=evaluation_end_date,
    )

    # ======================
    # Feature engineering
    # ======================
    rfm_df = ensure_float_columns(rfm_df, FLOAT_COLS)

    rfm_df = cap_outliers_by_tier(rfm_df)
    rfm_df, rfm_scaled = scale_rfm(rfm_df)

    # ======================
    # KMeans
    # ======================
    rfm_df, kmeans = run_kmeans(rfm_df, rfm_scaled)

    # Merge cluster 4 -> 1 (giữ nguyên logic cũ)
    rfm_df["cluster_kmeans"] = rfm_df["cluster_kmeans"].replace({4: 1})

    # ======================
    # Business segmentation
    # ======================
    segment_assigner = KMeansRFMSegmentAssigner()
    segment_assigner.fit(rfm_df)
    rfm_df = segment_assigner.transform(rfm_df)

    rfm_df = enrich_with_segment_profile(rfm_df)


    # ======================
    # Select & Export
    # ======================
    rfm_df = rfm_df[
        [
            "customer_key",
            "first_order_date",
            "last_order_date",
            "recency",
            "frequency",
            "monetary",
            "recency_mean",
            "frequency_mean",
            "monetary_mean",
            "recency_median",
            "frequency_median",
            "monetary_median",
            "cluster_kmeans",
            "customer_segment",
            "analysis_date",
            "evaluation_start_date",
            "evaluation_end_date",
            "last_modified_date"
        ]
    ]

    # rfm_df = rfm_df.rename(
    #     columns={
    #         "recency_mean": "rfm_segment_recency_mean",                 # recency_mean của toàn bộ KH trong cùng segment
    #         "frequency_mean": "rfm_segment_frequency_mean",             # frequency_mean của toàn bộ KH trong cùng segment
    #         "monetary_mean": "rfm_segment_monetary_mean",               # monetary_mean của toàn bộ KH trong cùng segment           
    #         "recency_median": "rfm_segment_recency_median",             # recency_median của toàn bộ KH trong cùng segment
    #         "frequency_median": "rfm_segment_frequency_median",         # frequency_median của toàn bộ KH trong cùng segment
    #         "monetary_median": "rfm_segment_monetary_median"            # monetary_median của toàn bộ KH trong cùng segment
    #     })


    # ensure_dir(SEEDS_PATH)
    
    # print("BASE_DIR:", BASE_DIR)
    # print("PROJECT_ROOT:", PROJECT_ROOT)
    # print("DBT_PROJECT_PATH:", DBT_PROJECT_PATH)
    # print("SEEDS_PATH:", SEEDS_PATH)
    # print("SEEDS EXISTS:", os.path.exists(SEEDS_PATH))

    # rfm_df.to_csv(OUTPUT_PATH, mode='a', index=False, header=False, encoding="utf-8-sig")

    write_output_to_postgres(
        df=rfm_df,
        engine=engine,
        table_name="stg_rfm_customer_segment",
        schema="raw",
        if_exists="append",
    )



# ======================
# 11. ENTRYPOINT
# ======================
if __name__ == "__main__":
    main()