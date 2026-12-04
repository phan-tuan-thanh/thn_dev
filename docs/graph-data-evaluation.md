# Đánh giá lưu trữ & khai thác dữ liệu dạng Graph cho THN Phase 1 (M3 / N1)

> Nguồn tham chiếu: `index.html` (THN Phase 1 – Mô phỏng luồng nghiệp vụ M3, v1.16.7)  
> Ngày lập: 2026-12-04

---

## 1. Kết luận nhanh

**Có thể và rất phù hợp để lưu dữ liệu dạng Graph** cho phần lõi thực thể & quan hệ (khách hàng, khoản vay, TSBĐ, người liên quan, doanh nghiệp liên quan, tổ chức/người dùng, luồng phân giao & lịch sử phiên bản).

Tuy nhiên, kiến trúc tối ưu là **Hybrid (Graph + Document/Relational)** thay vì đưa 100% dữ liệu vào Graph:
- **Graph DB** lưu các thực thể (Nodes) và mối liên kết (Edges) phục vụ truy vấn đa bước, phát hiện rủi ro chéo, truy vết dòng dõi.
- **Document / Relational (JSONB)** lưu nội dung chi tiết dạng form phẳng, các trường văn bản dài (`gt_tn`, `giai_thich`, `dx_tiep_tuc`, `mo_ta_bat_loi`…) và snapshot toàn bộ biểu mẫu theo từng `Version`.

---

## 2. Ánh xạ mô hình dữ liệu hiện tại sang Graph

Trong `index.html`, dữ liệu hiện được tổ chức dạng object lồng nhau bên trong từng `customer`, nhưng bản chất nghiệp vụ là một đồ thị liên kết chặt chẽ:

### 2.1. Các Node (Thực thể) tự nhiên

| Nhóm | Node Label | Thuộc tính chính trong `index.html` |
|---|---|---|
| Tín dụng & Tài sản | `Customer` | `cif`, `name`, `type` (`CN`/`DN`), `debtGroup`, `dpd`, `debt`, `status` |
| | `Loan` (`kv[]`) | `so_tk`, `san_pham`, `du_no`, `ngay_gn`, `ngay_tt`, `dung_md` |
| | `Collateral` (`tsbd[]`) | `code` (`TS-0001`…), `loai`, `gia_tri`, `ltv`, `vi_tri`, `duong`, `rui_ro_ts` |
| | `OwnedAsset` (`tssh[]`) | `loai`, `gia_tri`, `mo_ta` |
| Mạng lưới liên quan (N1) | `RelatedPerson` (`lq[]`) | `ten`, `nam_sinh`, `cif`, `co_qhtd`, `nghe_nghiep`, `don_vi` |
| | `RelatedEnterprise` (`dnlq[]`) | `ten_dn`, `mst`, `cif_dn`, `co_qhtd`, `nganh_nghe`, `khieu_nai` |
| Vận hành & Lịch sử | `User` (`USERS`) | `id`, `name`, `role` (`MAKER`, `CHECKER1`, `CHECKER2`, `HO_*`), `segment`, `level`, `inactive` |
| | `Unit` (`UNITS`) | `code` (`1000`, `2000`, `3000`, `HO`), `name`, `region` |
| | `Batch` (`batches`) | `id` (`L-2026-06`…`L-2026-11`), `asOf`, `eff`, `status` |
| | `Version` (`versions[]`) | `no`, `at`, `by`, `approvedBy`, `owner` |
| | `SLAStage` (`sla[]`) | `st` (`S1`–`S4`), `start`, `due`, `end`, `onTime`, `why` |
| | `Attachment` (`ct_dinh_kem` / `chung_tu_dk`) | `id`, `name`, `type`, `size` |

### 2.2. Các Edge (Quan hệ) tự nhiên

- **Quan hệ tín dụng & tài sản:**
  - `(Customer)-[:HAS_LOAN]->(Loan)`
  - `(Collateral)-[:SECURES]->(Loan)` *(trong `sampleN1`, `TS-0701` gắn `cho_khoan: "Khoản vay 1 & 2"`)*
  - `(Customer)-[:OWNS_ASSET]->(OwnedAsset)`
- **Quan hệ nhân thân & doanh nghiệp:**
  - `(Customer)-[:RELATED_TO {quan_he, co_qhtd}]->(RelatedPerson)`
  - `(Customer)-[:RELATED_ENTERPRISE {co_qhtd}]->(RelatedEnterprise)`
  - `(Customer | RelatedPerson)-[:WORKS_AT / OWNS]->(RelatedEnterprise)` *(ví dụ KH `121376360` là Chủ doanh nghiệp và vợ là Giám đốc tại cùng công ty trong `dnlq`)*
  - Khi `RelatedPerson.cif` hoặc `RelatedEnterprise.cif_dn` trùng với một `Customer.cif` trong hệ thống, cạnh nối sẽ liên thông trực tiếp giữa các `Customer`.
- **Quan hệ tổ chức, phân giao & dòng dõi:**
  - `(User)-[:BELONGS_TO]->(Unit)` và `(User)-[:MANAGES]->(User)` (`manager`)
  - `(Customer)-[:ALLOCATED_TO {from, to, visible}]->(Unit)` (`alloc[]`)
  - `(User)-[:ASSIGNED / SUBMITTED / APPROVED / RETURNED]->(Version | SLAStage)`
  - `(Version)-[:PREVIOUS_VERSION]->(Version)` và `(Version)-[:BASED_ON_BATCH]->(Batch)`

### 2.3. Sơ đồ tổng quan

```mermaid
flowchart LR
    Unit["Unit (ĐVKD)"]
    User["User (Maker/Checker)"]
    Cust["Customer (CIF)"]
    Loan["Loan (Khoản vay)"]
    Col["Collateral (TSBĐ)"]
    RP["RelatedPerson (lq)"]
    RE["RelatedEnterprise (dnlq)"]
    Ver["Version / SLAStage"]
    Batch["Batch (Lô import)"]

    User -->|BELONGS_TO| Unit
    User -->|MANAGES| User
    Cust -->|ALLOCATED_TO| Unit
    Cust -->|HAS_LOAN| Loan
    Col -->|SECURES| Loan
    Cust -->|RELATED_TO| RP
    Cust -->|RELATED_ENTERPRISE| RE
    RP -->|WORKS_AT / OWNS| RE
    User -->|SUBMITTED / APPROVED| Ver
    Ver -->|FOR_CUSTOMER| Cust
    Ver -->|BASED_ON_BATCH| Batch
```

---

## 3. Những phần KHÔNG nên đưa vào Graph

- **Trường mô tả tự do (free-text):** `gt_tn`, `ly_do_qh`, `giai_thich`, `dx_tiep_tuc`, `mo_ta_bat_loi`… không có giá trị nối cạnh, lưu trong JSONB/Document sẽ nhẹ và dễ full-text search hơn.
- **Snapshot dữ liệu form theo từng `Version`:** Nên lưu nguyên cục JSON snapshot trong Document/Relational; Graph chỉ giữ node `Version` cùng các cạnh tới `Customer`, `User`, `Batch`, `Attachment` và danh sách trường thay đổi (metadata).

---

## 4. Có thể làm những gì với Graph Data?

### 4.1. Phát hiện rủi ro chéo & nhóm khách hàng liên quan (Connected Risk)
- Trong `index.html`, `lq` và `dnlq` hiện là mảng cô lập trong từng hồ sơ. Khi chuẩn hóa thành Graph:
  - Tự động phát hiện **nhiều hồ sơ nợ khác nhau** có chung `CIF`, `MST`, `SĐT`, `đơn vị công tác` hoặc dùng chung `TSBĐ`.
  - Truy vấn multi-hop (2–3 bước): ví dụ phát hiện KH nhóm 1 đang có người liên quan hoặc doanh nghiệp liên quan ở nhóm nợ 4–5, hoặc mang cờ rủi ro (`khieu_nai`, `Vay hộ`, `Vay giả cách`, `Giải thể`).

### 4.2. Quản lý tập trung TSBĐ & LTV thực tế (Collateral Network)
- Một `Collateral` có thể bảo đảm cho nhiều `Loan` hoặc liên kết với nhiều `Customer` / `RelatedEnterprise`.
- Graph giúp cộng dồn tổng dư nợ thực tế đang gắn trên cùng một tài sản, tính LTV tổng hợp và cảnh báo lan truyền khi TSBĐ phát sinh rủi ro (`TSBĐ bị tranh chấp ranh đất`, `Bán tài sản cho bên thứ 3`).

### 4.3. Phân tích luồng công việc, SLA & nút thắt (Workflow & Audit Lineage)
- Chuỗi `Batch` → `alloc` → `SLAStage` (`S1`→`S2`→`S3`→`S4`) → `Version` → `reopens` tạo thành một đồ thị có hướng (DAG).
- Khai thác trực tiếp:
  - Phân tích cặp `(Maker, Checker1)` có tỷ lệ `RETURNED` (`S3`→`S4`) cao.
  - Đánh giá mức độ trễ SLA theo lịch sử chuyển ĐVKD (`alloc`).
  - Đánh giá phạm vi ảnh hưởng (impact analysis) khi một `User` nghỉ việc (`inactive: true`) cần phân giao lại hàng loạt.

### 4.4. Kiểm tra phân quyền 3 chiều & ràng buộc 4 mắt
- Thay vì duyệt mảng lồng nhau (`inScope`, `team(u)`, `approveBlock`), các quy tắc:
  - Phạm vi đơn vị / quản lý (`OWN`, `TEAM`, `UNIT`, `ALL`)
  - Quyền xem lại hồ sơ đã chuyển đi (`formerVisible` qua `alloc`)
  - Ràng buộc 4 mắt (`người duyệt ≠ người lập / người sửa cuối`)
  có thể kiểm tra tự nhiên bằng truy vấn đường đi (path check) trên Graph.

### 4.5. Trực quan hóa mạng lưới ngay trên giao diện hồ sơ (Network View)
- Bổ sung tab **"Mạng lưới quan hệ"** trên màn hình hồ sơ cho Checker/HO để xem toàn cảnh `KH ↔ Người liên quan ↔ Doanh nghiệp ↔ Khoản vay ↔ TSBĐ`, làm nổi bật các node có nợ xấu hoặc rủi ro thay vì phải đọc từng bảng rời rạc.

---

## 5. Gợi ý bước tiếp theo

1. **Thiết kế Graph Schema chi tiết** (định danh duy nhất cho Node/Edge, quy tắc gộp node trùng `CIF`/`MST`, mô hình Hybrid với JSONB).
2. **Làm PoC trực quan hóa Graph** ngay trên bộ dữ liệu mẫu 200 KH trong `index.html` để kiểm chứng các cụm liên kết thực tế.
