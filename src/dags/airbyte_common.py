"""
AUTO-GENERATED FILE - Được sinh bởi Dashboard Config App.

Mapping Airbyte connections dùng trong các DAG, dựa trên bảng dbo.airbyte_ingestion_tables trong DWH.

WARNING:
- Không nên chỉnh sửa file này bằng tay; hãy dùng Dashboard Config App để regenerate.
"""

from dataclasses import dataclass
from typing import Dict, Optional


# Airbyte connection (to Airbyte server) configured in Airflow Connections UI
DEFAULT_AIRBYTE_CONN_ID: str = "airbyte_connection"


@dataclass(frozen=True)
class AirbyteConnection:
    """
    Cấu hình 1 Airbyte connection.

    Attributes:
        id:       UUID của connection trong Airbyte.
        ui_name:  Tên hiển thị trong UI của Airbyte (nên giữ đúng hoặc gần giống).
        description: Mô tả ngắn gọn business context để dễ bảo trì.
    """

    id: str
    ui_name: str
    description: Optional[str] = None


# Mapping các Airbyte connections được dùng trong các DAG.
# - Key:   airbyte_connection_key (thường trùng với connection_name trong Airbyte).
# - Value: AirbyteConnection với id (UUID) và tên hiển thị.
AIRBYTE_CONNECTIONS: Dict[str, AirbyteConnection] = {
    "cdc__mssql__bag__2026": AirbyteConnection(
        id="bca73e6c-ae2b-46e1-a950-b7e8beb74024",
        ui_name="cdc__mssql__bag__2026",
        description=None,
    ),
    "cdc__mssql__bag_header": AirbyteConnection(
        id="8f70e616-32b0-4e97-a822-83825bea4c8e",
        ui_name="cdc__mssql__bag_header",
        description=None,
    ),
    "cdc__mssql__bag_history": AirbyteConnection(
        id="3a2928de-f929-4dae-9066-aa5f4dfee0c3",
        ui_name="cdc__mssql__bag_history",
        description=None,
    ),
    "cdc__mssql__bag_missing_comp": AirbyteConnection(
        id="febc197a-30e4-4ea0-b379-2ed09beb7ad2",
        ui_name="cdc__mssql__bag_missing_comp",
        description=None,
    ),
    "cdc__mssql__catalog": AirbyteConnection(
        id="9806d6b0-f5eb-4966-9a37-174658eba933",
        ui_name="cdc__mssql__catalog",
        description=None,
    ),
    "cdc__mssql__effic": AirbyteConnection(
        id="e148202c-5e66-4050-a8bf-1912131f4cc5",
        ui_name="cdc__mssql__effic",
        description=None,
    ),
    "cdc__mssql__evictiongold": AirbyteConnection(
        id="320fcfa4-a409-488a-9923-cf2101dc1c5f",
        ui_name="cdc__mssql__evictiongold",
        description=None,
    ),
    "cdc__mssql__follow_customer_order": AirbyteConnection(
        id="e5dd67c1-6534-4f77-8301-afff508813d2",
        ui_name="cdc__mssql__follow_customer_order",
        description=None,
    ),
    "cdc__mssql__invoice": AirbyteConnection(
        id="fb9ab6c2-3c08-4498-ade6-cbea70675643",
        ui_name="cdc__mssql__invoice",
        description=None,
    ),
    "cdc__mssql__item": AirbyteConnection(
        id="36d47333-d070-4108-b6b0-0fa57aabfad6",
        ui_name="cdc__mssql__item",
        description=None,
    ),
    "cdc__mssql__journal": AirbyteConnection(
        id="c4ee7dae-22e9-4e68-aebf-fcdfac3b7538",
        ui_name="cdc__mssql__journal",
        description=None,
    ),
    "cdc__mssql__journal__2026": AirbyteConnection(
        id="fa78fd80-9f3f-493e-8cea-5a329bcc1bac",
        ui_name="cdc__mssql__journal__2026",
        description=None,
    ),
    "cdc__mssql__mistake_history": AirbyteConnection(
        id="0ee91a47-7736-4ae4-89f8-8661dbc57891",
        ui_name="cdc__mssql__mistake_history",
        description=None,
    ),
    "cdc__mssql__mpdope": AirbyteConnection(
        id="54e3580d-c76a-4031-9da0-62dd78a2bd1f",
        ui_name="cdc__mssql__mpdope",
        description=None,
    ),
    "cdc__mssql__order": AirbyteConnection(
        id="67fe4fd9-ffdc-423e-8f64-4c7f35fe795c",
        ui_name="cdc__mssql__order",
        description=None,
    ),
    "cdc__mssql__packing": AirbyteConnection(
        id="ba9793bc-3718-4600-ac5e-5840836b91ca",
        ui_name="cdc__mssql__packing",
        description=None,
    ),
    "cdc__mssql__packing__2026": AirbyteConnection(
        id="0ef8fb7d-5b54-468f-8260-4a7666142015",
        ui_name="cdc__mssql__packing__2026",
        description=None,
    ),
    "cdc__mssql__pricefp": AirbyteConnection(
        id="d06e564f-79ca-4cdf-bc23-ff18841df30e",
        ui_name="cdc__mssql__pricefp",
        description=None,
    ),
    "file__dim_departments": AirbyteConnection(
        id="c080eb60-c39c-4810-b3f6-316c689aa71e",
        ui_name="file__dim_departments",
        description=None,
    ),
    "file__khsx_wc_group_to_production_line": AirbyteConnection(
        id="0e02f6e2-4525-4649-bad0-76934c294267",
        ui_name="file__khsx_wc_group_to_production_line",
        description=None,
    ),
    "file__wc_group_proto": AirbyteConnection(
        id="f8fd6151-e25f-4a7a-8990-3eae25d9dbbb",
        ui_name="file__wc_group_proto",
        description=None,
    ),
    "file__wc_group_sample": AirbyteConnection(
        id="634667f7-148b-4a91-92da-1236cd26aba8",
        ui_name="file__wc_group_sample",
        description=None,
    ),
    "file__wc_name_group_sort": AirbyteConnection(
        id="a366f587-5085-4d9f-b577-e179d0cd7fc8",
        ui_name="file__wc_name_group_sort",
        description=None,
    ),
    "file__wc_quan_ly_tien_do": AirbyteConnection(
        id="f3872ca3-7cfd-4f78-ae78-d4859c80bf8e",
        ui_name="file__wc_quan_ly_tien_do",
        description=None,
    ),
    "full__mssql__bag__2024": AirbyteConnection(
        id="db4e7e3e-5013-4302-9097-fe670de757c9",
        ui_name="full__mssql__bag__2024",
        description=None,
    ),
    "full__mssql__bag__2025": AirbyteConnection(
        id="3c897ff7-cf7b-4dc2-ae50-370ca6bbaf58",
        ui_name="full__mssql__bag__2025",
        description=None,
    ),
    "full__mssql__customer": AirbyteConnection(
        id="43128e98-10fb-4fa5-ab43-7038aea5f765",
        ui_name="full__mssql__customer",
        description=None,
    ),
    "full__mssql__employee": AirbyteConnection(
        id="93f2ce0e-3e54-4bac-93b0-139d0d31f254",
        ui_name="full__mssql__employee",
        description=None,
    ),
    "full__mssql__item_type": AirbyteConnection(
        id="070b1c99-a512-4789-862f-3a880dbaa6b7",
        ui_name="full__mssql__item_type",
        description=None,
    ),
    "full__mssql__lop": AirbyteConnection(
        id="b15efe8b-ee74-4af5-bff3-99bc93670f76",
        ui_name="full__mssql__lop",
        description=None,
    ),
    "full__mssql__mistake": AirbyteConnection(
        id="bd3a4f65-57d1-4dcb-a0ec-e8d57a9a6312",
        ui_name="full__mssql__mistake",
        description=None,
    ),
    "full__mssql__mpdmat": AirbyteConnection(
        id="3373d0a2-db87-4492-a666-2edb5dc02ce6",
        ui_name="full__mssql__mpdmat",
        description=None,
    ),
    "full__mssql__productivity": AirbyteConnection(
        id="d8de53a8-edf3-47e5-baa5-a35cc67911ae",
        ui_name="full__mssql__productivity",
        description=None,
    ),
    "mssql__daily_in": AirbyteConnection(
        id="942adb28-439f-4047-9caf-0a96030b5583",
        ui_name="mssql__daily_in",
        description=None,
    ),
    "mssql__daily_out": AirbyteConnection(
        id="c0ab8cac-4754-4113-93b2-aecb93bc6418",
        ui_name="mssql__daily_out",
        description=None,
    ),
    "mssql__daily_stock": AirbyteConnection(
        id="4ab096ff-2683-4adc-a90c-91e0565f5a10",
        ui_name="mssql__daily_stock",
        description=None,
    ),
    "mssql__hrm__employee": AirbyteConnection(
        id="5424328c-afb7-4197-897a-15ca11645a23",
        ui_name="mssql__hrm__employee",
        description=None,
    ),
    "mssql__hrm_employee_checkinout": AirbyteConnection(
        id="90d392d7-d634-47b4-8fa2-7da1a90f755f",
        ui_name="mssql__hrm_employee_checkinout",
        description=None,
    ),
    "mssql__hrm__production_line_transfer": AirbyteConnection(
        id="bbc8d798-c11c-4b86-81db-84c3713e3ef4",
        ui_name="mssql__hrm__production_line_transfer",
        description=None,
    ),
    "mssql__hrm__view_employee": AirbyteConnection(
        id="a69d6491-7c9e-43a1-8db8-a3b632fe1d10",
        ui_name="mssql__hrm__view_employee",
        description=None,
    ),
    "mssql__hr_org": AirbyteConnection(
        id="d80de820-47f2-4575-bd0c-7b9a456beec9",
        ui_name="mssql__hr_org",
        description=None,
    ),
}


def get_airbyte_connection(key: str) -> AirbyteConnection:
    """
    Helper để lấy config AirbyteConnection theo key.

    - Giúp tránh phải import trực tiếp UUID trong DAG.
    - Nếu key không tồn tại sẽ raise KeyError với message rõ ràng.
    """
    try:
        return AIRBYTE_CONNECTIONS[key]
    except KeyError as exc:
        raise KeyError(
            f"Airbyte connection key '{key}' chưa được khai báo trong airbyte_common.AIRBYTE_CONNECTIONS."
        ) from exc

