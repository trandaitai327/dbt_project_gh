# Chiến Lược Tích Hợp Great Expectations vào E2E Data Platform

## Tổng Quan

Tài liệu này phân tích chiến lược tích hợp [Great Expectations (GX)](https://docs.greatexpectations.io/docs/core/introduction/) vào data platform hiện tại của doanh nghiệp, dựa trên đánh giá hiện trạng và nhu cầu data governance.

---

## PHẦN 1: CÓ NÊN TÍCH HỢP GREAT EXPECTATIONS KHÔNG?

### 1.1 Phân Tích Hiện Trạng

#### Điểm Mạnh Hiện Tại

- ✅ **dbt tests cơ bản**: Đã có unique, not_null, relationships tests trong [`dbt_project/models/marts/schema.yml`](../models/marts/schema.yml)
- ✅ **dbt_utils**: Sử dụng các generic tests nâng cao (expression_is_true, not_accepted_values)
- ✅ **Documentation**: Có nhiều tài liệu phân tích data quality issues (validation issues, bugs, inconsistencies)

#### Điểm Yếu Hiện Tại

- ❌ **Thiếu automated data profiling**: Không có tool tự động phát hiện anomalies
- ❌ **Thiếu data quality monitoring**: Chỉ có tests khi chạy dbt, không có continuous monitoring
- ❌ **Thiếu data quality metrics**: Không có dashboard theo dõi data quality trends
- ❌ **Manual validation**: Nhiều vấn đề được phát hiện thủ công và document trong markdown files
- ❌ **Thiếu expectations cho business rules**: Các business rules phức tạp (leadtime validation, inventory calculations) chưa được automate

#### Vấn Đề Cụ Thể Đã Phát Hiện

Từ các tài liệu phân tích:

- [`agg_inventory_period_validation_issue.md`](agg_inventory_period_validation_issue.md): Validation issues với công thức tính tồn kho
- [`sp_insert_daily_stock_bug_analysis.md`](sp_insert_daily_stock_bug_analysis.md): Bug trong stored procedure (cộng thay vì trừ)
- [`leadtime_workcenter_critical.md`](leadtime_workcenter_critical.md): Thiếu validation cho edge cases (negative leadtime, outliers)

### 1.2 So Sánh: dbt Tests vs Great Expectations

| Tiêu Chí | dbt Tests | Great Expectations |
|----------|-----------|-------------------|
| **Phạm vi** | Schema-level tests (unique, not_null, relationships) | Schema + Data quality + Business rules |
| **Data Profiling** | Không có | Có (automatic profiling) |
| **Anomaly Detection** | Không có | Có (statistical thresholds) |
| **Monitoring** | Chỉ khi chạy dbt | Continuous monitoring với checkpoints |
| **Expectations Library** | Hạn chế | 300+ built-in expectations |
| **Integration** | Tích hợp sẵn với dbt | Cần tích hợp riêng |
| **Documentation** | Schema docs | Data docs tự động |
| **Alerting** | Qua Airflow task failure | Built-in notification system |

### 1.3 Kết Luận: CÓ NÊN TÍCH HỢP

#### Lý Do Nên Tích Hợp

1. **Bổ Sung cho dbt Tests**
   - dbt tests tốt cho schema validation
   - GX tốt cho data quality và business rules validation
   - **Kết hợp cả 2**: dbt cho structure, GX cho content

2. **Giải Quyết Vấn Đề Hiện Tại**
   - Automated anomaly detection cho các edge cases đã phát hiện
   - Continuous monitoring thay vì chỉ test khi chạy pipeline
   - Data quality metrics và trends tracking

3. **Phù Hợp Với Data Governance Roadmap**
   - Đáp ứng yêu cầu data quality framework (Phase 2 trong roadmap)
   - Open source (phù hợp với tiêu chí)
   - Có thể tích hợp với Airflow (đã có sẵn)

4. **ROI Dương**
   - Giảm thời gian phát hiện data issues (từ manual → automated)
   - Tăng confidence trong data quality
   - Hỗ trợ compliance và audit requirements

#### Lưu Ý

- **Không thay thế dbt tests**: Giữ cả 2, bổ sung cho nhau
- **Learning curve**: Team cần học GX concepts và expectations
- **Maintenance overhead**: Thêm một tool cần maintain

---

## PHẦN 2: TÍCH HỢP NHƯ THẾ NÀO?

### 2.1 Kiến Trúc Tích Hợp

```mermaid
graph TB
    subgraph "Data Sources"
        MSSQL[MSSQL Source]
        Airbyte[Airbyte]
        Spark[Spark Jobs]
    end
    
    subgraph "Data Warehouse"
        Postgres[(PostgreSQL)]
    end
    
    subgraph "Transformation Layer"
        DBT[dbt Transform]
        DBTTests[dbt Tests]
    end
    
    subgraph "Data Quality Layer"
        GX[Great Expectations]
        GXCheckpoints[GX Checkpoints]
        GXProfiling[GX Profiling]
    end
    
    subgraph "Orchestration"
        Airflow[Apache Airflow]
        DAG1[flow_productivity DAG]
        DAG2[Other DAGs]
    end
    
    subgraph "Monitoring"
        GXDocs[GX Data Docs]
        Alerts[Telegram Alerts]
    end
    
    MSSQL --> Airbyte
    Airbyte --> Postgres
    Spark --> Postgres
    Postgres --> DBT
    DBT --> DBTTests
    DBT --> Postgres
    Postgres --> GX
    GX --> GXCheckpoints
    GX --> GXProfiling
    Airflow --> DAG1
    Airflow --> DAG2
    DAG1 --> DBT
    DAG1 --> GX
    DAG2 --> GX
    GX --> GXDocs
    GX --> Alerts
```

### 2.2 Các Điểm Tích Hợp

#### 2.2.1 Tích Hợp với Airflow DAGs

**Vị trí trong pipeline:**

```
Airbyte Extract → dbt Transform → **GX Validation** → Power BI Refresh
```

**Implementation:**

- Thêm GX checkpoint task sau dbt run
- Thêm GX checkpoint task sau dbt test
- Fail DAG nếu GX validation fails

**File cần chỉnh sửa:**

- `src/dags/flow_produtivity.py`
- Các DAGs khác trong `src/dags/`

#### 2.2.2 Tích Hợp với dbt

**Approach 1: Separate GX Checkpoints (Khuyến nghị)**

- GX chạy độc lập sau dbt
- Dễ maintain và debug
- Clear separation of concerns

**Approach 2: GX trong dbt Macros**

- Gọi GX từ dbt macros
- Tighter integration
- Phức tạp hơn

#### 2.2.3 Data Sources

**PostgreSQL Datasource:**

- Kết nối trực tiếp với PostgreSQL warehouse
- Validate data sau transformation
- Validate data trong staging và marts layers

**Spark Datasource (tùy chọn):**

- Validate data từ Spark jobs
- Cần GX Spark integration

### 2.3 Implementation Plan

#### Phase 1: Setup Cơ Bản (Tuần 1-2)

1. **Install Great Expectations**
   ```bash
   # Thêm vào containers/airflow/requirements.txt
   great-expectations>=0.18.0
   ```

2. **Initialize GX Project**
   ```bash
   # Trong dbt_project/ hoặc tạo thư mục riêng
   great_expectations init
   ```

3. **Cấu Trúc Thư Mục**
   ```
   dbt_project/
   ├── great_expectations/
   │   ├── great_expectations.yml
   │   ├── expectations/
   │   │   ├── staging/
   │   │   └── marts/
   │   ├── checkpoints/
   │   ├── plugins/
   │   └── data_docs/
   ```

4. **Configure Datasource**
   - PostgreSQL connection
   - Schema mapping (test, core schemas)

#### Phase 2: Tạo Expectations (Tuần 3-4)

1. **Staging Layer Expectations**
   - Validate raw data từ Airbyte
   - Check data types, nulls, ranges

2. **Marts Layer Expectations**
   - Business rules validation
   - Referential integrity
   - Calculated fields validation

3. **Critical Expectations (Ưu tiên)**
   - **Inventory calculations**: Validate `ending_qty = begin_qty + stock_in - stock_out`
   - **Leadtime validation**: No negative leadtime, outlier detection
   - **Date consistency**: Date keys consistency
   - **Quantity validation**: No negative quantities (trừ khi business rule cho phép)

#### Phase 3: Tích Hợp với Airflow (Tuần 5-6)

1. **Tạo GX Airflow Operator**
   ```python
   # src/plugins/gx_operator.py
   from airflow.operators.python import PythonOperator
   from great_expectations.checkpoint import Checkpoint
   
   def run_gx_checkpoint(checkpoint_name, context):
       checkpoint = Checkpoint(checkpoint_name)
       result = checkpoint.run()
       if not result.success:
           raise AirflowException("GX validation failed")
   ```

2. **Cập Nhật DAGs**
   - Thêm GX task sau dbt run
   - Configure failure handling
   - Integrate với Telegram alerts

3. **Test Integration**
   - Test với staging data
   - Test failure scenarios
   - Test alerting

#### Phase 4: Data Docs & Monitoring (Tuần 7-8)

1. **Setup Data Docs**
   - Configure HTML site
   - Host trên Airflow webserver hoặc separate server

2. **Monitoring Dashboard**
   - GX metrics trong Airflow
   - Data quality trends
   - Alert configuration

### 2.4 Expectations Strategy

#### 2.4.1 Expectations cho Staging Layer

**File: `great_expectations/expectations/staging/expectations.json`**

```python
# Ví dụ: stg_daily_stock expectations
{
    "expectation_type": "expect_table_row_count_to_be_between",
    "kwargs": {
        "min_value": 1000,
        "max_value": 1000000
    }
},
{
    "expectation_type": "expect_column_values_to_not_be_null",
    "kwargs": {
        "column": "trans_date"
    }
},
{
    "expectation_type": "expect_column_values_to_be_in_set",
    "kwargs": {
        "column": "warehouse_code",
        "value_set": ["103", "1031", "1032", "1033", "106", "108", "112"]
    }
}
```

#### 2.4.2 Expectations cho Marts Layer

**File: `great_expectations/expectations/marts/expectations.json`**

```python
# Ví dụ: fact_daily_stock business rules
{
    "expectation_type": "expect_column_pair_values_A_to_be_greater_than_B",
    "kwargs": {
        "column_A": "ending_qty",
        "column_B": "begin_qty + stock_in_qty - stock_out_qty",
        "or_equal": true
    }
},
{
    "expectation_type": "expect_column_values_to_be_between",
    "kwargs": {
        "column": "leadtime_hours",
        "min_value": 0,
        "max_value": 720  # 30 days
    }
}
```

#### 2.4.3 Anomaly Detection

```python
# Sử dụng GX automatic profiling
{
    "expectation_type": "expect_column_mean_to_be_between",
    "kwargs": {
        "column": "daily_efficiency",
        "min_value": 0.7,
        "max_value": 1.2
    }
},
{
    "expectation_type": "expect_column_stdev_to_be_between",
    "kwargs": {
        "column": "leadtime_hours",
        "min_value": 0,
        "max_value": 100
    }
}
```

### 2.5 Checkpoints Configuration

**File: `great_expectations/checkpoints/staging_checkpoint.yml`**

```yaml
name: staging_validation
config_version: 1.0
template_name: null
module_name: great_expectations.checkpoint
class_name: Checkpoint
run_name_template: "%Y%m%d-%H%M%S-staging"
expectation_suite_name: staging_suite
batch_request:
  datasource_name: postgres_datasource
  data_connector_name: default_runtime_data_connector
  data_asset_name: staging_tables
action_list:
  - name: store_validation_result
    action:
      class_name: StoreValidationResultAction
  - name: store_evaluation_params
    action:
      class_name: StoreEvaluationParametersAction
  - name: update_data_docs
    action:
      class_name: UpdateDataDocsAction
  - name: send_telegram_on_failure
    action:
      class_name: TelegramNotificationAction
      telegram_webhook: ${TELEGRAM_WEBHOOK}
```

---

## PHẦN 3: PHÁT TRIỂN VÀ DUY TRÌ NHƯ THẾ NÀO?

### 3.1 Team Structure & Roles

#### Data Engineer (Primary Owner)

- **Trách nhiệm:**
  - Setup và maintain GX infrastructure
  - Tạo và update expectations
  - Monitor data quality metrics
  - Troubleshoot validation failures

#### Data Analyst

- **Trách nhiệm:**
  - Define business rules cho expectations
  - Review data quality reports
  - Tune expectation thresholds

#### DevOps

- **Trách nhiệm:**
  - Maintain GX trong Docker containers
  - Monitor GX performance
  - Backup GX configurations

### 3.2 Development Workflow

#### 3.2.1 Tạo Expectations Mới

**Process:**

1. **Identify Need**: Phát hiện data quality issue hoặc business rule cần validate
2. **Design Expectation**: Chọn expectation type phù hợp
3. **Test Locally**: Test với sample data
4. **Code Review**: Review expectation config
5. **Deploy**: Merge vào main branch
6. **Monitor**: Theo dõi validation results

**Template:**

```markdown
## New Expectation Request

**Table/Model**: `fact_daily_stock`
**Business Rule**: `ending_qty = begin_qty + stock_in_qty - stock_out_qty`
**Expectation Type**: `expect_column_pair_values_A_to_be_greater_than_B`
**Priority**: High
**Owner**: @data-engineer
```

#### 3.2.2 Update Expectations

**Khi nào cần update:**

- Business rules thay đổi
- Data patterns thay đổi (legitimate)
- False positives quá nhiều
- Performance issues

**Process:**

1. Analyze validation failures
2. Determine if expectation needs adjustment
3. Update threshold hoặc logic
4. Test với historical data
5. Deploy và monitor

### 3.3 Maintenance Best Practices

#### 3.3.1 Regular Reviews

**Weekly:**

- Review validation failures
- Check data quality trends
- Update expectations nếu cần

**Monthly:**

- Review expectation coverage
- Analyze false positive rate
- Optimize slow expectations
- Update documentation

**Quarterly:**

- Review GX version updates
- Assess ROI của GX integration
- Plan improvements

#### 3.3.2 Performance Optimization

**Best Practices:**

1. **Batch Expectations**: Group related expectations
2. **Sampling**: Use sampling cho large tables
3. **Indexing**: Ensure proper indexes trên columns được validate
4. **Caching**: Cache validation results khi có thể

**Monitoring:**

- Track validation execution time
- Identify slow expectations
- Optimize hoặc remove unnecessary expectations

#### 3.3.3 Documentation

**Maintain:**

- Expectation catalog (what, why, when)
- Business rules documentation
- Troubleshooting guides
- Runbooks cho common issues

**Location:**

- `dbt_project/docs/great_expectations/`
- Inline comments trong expectation configs
- Data docs site

### 3.4 Version Control & CI/CD

#### 3.4.1 Git Workflow

**Branch Strategy:**

```
main (production expectations)
  ├── develop (development)
  ├── feature/gx-new-expectation-*
  └── hotfix/gx-fix-*
```

**Files to Version:**

- `great_expectations/expectations/**/*.json`
- `great_expectations/checkpoints/**/*.yml`
- `great_expectations/great_expectations.yml`

**Files to Ignore:**

- `great_expectations/data_docs/**` (generated)
- `great_expectations/.ge_store_backend_id` (local)

#### 3.4.2 CI/CD Integration

**Pre-commit:**

- Validate expectation JSON syntax
- Check expectation naming conventions

**Pre-deploy:**

- Test expectations với sample data
- Validate checkpoint configurations

**Post-deploy:**

- Run smoke tests
- Monitor first validation runs

### 3.5 Monitoring & Alerting

#### 3.5.1 Metrics to Track

1. **Validation Success Rate**
   - % validations passing
   - Trend over time

2. **Failure Rate by Expectation**
   - Which expectations fail most
   - False positive rate

3. **Execution Performance**
   - Average validation time
   - Slowest expectations

4. **Data Quality Trends**
   - Data quality score over time
   - Anomaly detection alerts

#### 3.5.2 Alerting Strategy

**Critical Alerts (Immediate):**

- Business-critical expectations fail
- Data corruption detected
- Complete validation failure

**Warning Alerts (Daily Summary):**

- High failure rate (>10%)
- New anomalies detected
- Performance degradation

**Integration:**

- Telegram (đã có sẵn)
- Airflow task failure notifications
- GX Data Docs updates

### 3.6 Training & Knowledge Sharing

#### 3.6.1 Training Plan

**Week 1: GX Fundamentals**

- GX concepts và terminology
- Expectations library overview
- Hands-on: Create simple expectations

**Week 2: Advanced Topics**

- Custom expectations
- Checkpoints và actions
- Integration patterns

**Week 3: Best Practices**

- Performance optimization
- Troubleshooting
- Maintenance workflows

#### 3.6.2 Knowledge Base

**Documentation:**

- GX cookbook (common patterns)
- Troubleshooting guide
- FAQ

**Examples:**

- Reference expectations cho common use cases
- Integration examples
- Performance tuning examples

### 3.7 Cost-Benefit Analysis

#### Costs

- **Setup Time**: 2-3 months initial setup
- **Maintenance**: ~2-4 hours/week ongoing
- **Learning Curve**: Team training required
- **Infrastructure**: Minimal (runs in existing containers)

#### Benefits

- **Time Saved**: Automated detection vs manual investigation
- **Quality Improvement**: Catch issues earlier
- **Compliance**: Audit trail và documentation
- **Confidence**: Increased trust in data

#### ROI Estimate

- **Break-even**: ~6 months
- **Long-term**: Significant time savings và quality improvements

---

## KẾT LUẬN VÀ KHUYẾN NGHỊ

### Khuyến Nghị

1. **Nên tích hợp Great Expectations** với approach incremental:
   - Start với critical expectations
   - Expand gradually
   - Learn và iterate

2. **Giữ dbt tests** cho schema validation:
   - GX bổ sung, không thay thế
   - Clear separation: dbt = structure, GX = quality

3. **Focus on Business Rules**:
   - Prioritize expectations cho business-critical rules
   - Inventory calculations, leadtime validation, etc.

4. **Invest in Training**:
   - Team cần hiểu GX concepts
   - Best practices và patterns

### Next Steps

1. **Week 1**: Setup GX infrastructure
2. **Week 2-3**: Create first set of expectations (staging layer)
3. **Week 4**: Integrate với Airflow
4. **Week 5-6**: Expand to marts layer
5. **Week 7-8**: Setup monitoring và documentation

### Success Metrics

- **Coverage**: 80%+ critical tables có expectations
- **Detection Time**: Reduce từ days → hours
- **False Positive Rate**: <5%
- **Team Adoption**: All data engineers trained

---

**Tài liệu tham khảo:**

- [Great Expectations Documentation](https://docs.greatexpectations.io/docs/core/introduction/)
- [GX Airflow Integration Guide](https://docs.greatexpectations.io/docs/deployment_patterns/how_to_use_great_expectations_with_airflow)
- [GX Expectations Gallery](https://greatexpectations.io/expectations/)

**Ngày tạo**: 2026-02-11

**Phiên bản**: 1.0

**Tác giả**: Data Platform Team
