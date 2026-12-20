# Thiết kế Dự án: Web Ôn tập Bài tập Statistics for Business

- **Ngày:** 2026-12-20
- **Trạng thái:** Chờ kiểm tra (Builder Check) & người dùng duyệt

---

## 1. Mục đích & Lý do (Intent & Why)

Người dùng sắp bước vào kỳ thi **Final** môn **Statistics for Business** trong ít ngày tới. Phạm vi thi Final bao gồm **Lecture 3 đến Lecture 6**, tương ứng với **Chapter 5 đến Chapter 9** trong giáo trình chính *Applied Statistics in Business and Economics* (Doane & Seward).

Trang web này được xây dựng như một **kho tổng hợp bài tập & lời giải chất lượng cao** để tự luyện giải đề trên giấy/máy tính cầm tay trước ngày thi:
1. **Không làm trắc nghiệm bấm chọn:** Người học đọc đề, tự nháp/tính toán, sau đó bấm **"Xem đáp án"** để đối chiếu công thức, các bước giải và kết quả cuối cùng.
2. **Học trộn lẫn (Interleaved Practice):** Nếu chỉ giải theo từng chương, người học biết trước bài đó dùng phân phối hay kiểm định nào. Do đó, bên cạnh chế độ xem theo chương, trang web có chế độ **Random (Bốc ngẫu nhiên 10–20 câu)** trộn lẫn tất cả các chương để rèn kỹ năng đọc đề và tự nhận diện phương pháp thống kê — sát với trải nghiệm thi thật.

---

## 2. Mục tiêu, Phi mục tiêu & Điều cần tránh (Goals, Non-Goals, Anti-Goals)

### Mục tiêu (Goals)
- **Chất lượng dữ liệu đặt lên hàng đầu:**
  - Thu thập toàn bộ phần **Chapter Exercises** của **Chapter 5 → Chapter 9** trong sách Doane (~195 câu, đã được tác giả phân nhóm đầy đủ chủ đề và đánh dấu `*` cho các câu khó).
  - Thu thập các bài tập (`Exercises` / `Practices`) và các bài toán ví dụ thực hành (`Examples` có bài toán cụ thể) từ **4 bộ slide của giảng viên (`L3_probability.pdf`, `L4_distribution.pdf`, `L5_inference.pdf`, `L6_htest_one.pdf`)** — bao gồm các bài đặc trưng riêng của giảng viên như *Bài Cào (Chín Nút / Ba Tây)*, *Bầu Cua Tôm Cá*, *cổ phiếu HPG (Bayes)*, *kiểm định phương sai $\sigma^2$*, *lực kiểm định (Power)*, *biến đổi biến ngẫu nhiên*.
  - Mọi câu hỏi đều có **lời giải từng bước + công thức LaTeX chuẩn** + kết quả cuối cùng được kiểm chứng (đối chiếu **Appendix G** của sách đối với câu lẻ, đối chiếu lời giải trong slide đối với bài có giải sẵn trên slide, và dùng **Python `scipy` / `math`** tính kiểm chứng số liệu cho toàn bộ câu tính toán).
  - Các **câu khó** (câu có dấu `*` trong sách Doane, hoặc bài toán nhiều bước / dễ nhầm miền bác bỏ, $p$-value, cây xác suất, giao-hợp) có kèm **biểu đồ SVG trực quan (intuitive diagram)** ngay trong lời giải.
- **Có bản Web nháp (Draft Prototype) sớm:** Dựng nhanh giao diện cơ bản gắn với lô dữ liệu chuẩn đầu tiên để người dùng xem thử, góp ý và chỉnh sửa tính năng dễ dàng trước/trong khi hoàn tất toàn bộ kho câu hỏi.
- **Giao diện tối giản & dễ đọc:** Mặc định **nền đen – chữ trắng** (Dark Mode), có nút chuyển đổi qua lại sang nền sáng – chữ đen (Light Mode).
- **Kiến trúc thư mục chuẩn, không cần Database, sẵn sàng mở rộng:** Lưu dữ liệu dạng JSON tĩnh theo từng môn/chương để dễ dàng thêm môn học khác trong tương lai và publish miễn phí lên **GitHub Pages**.

### Phi mục tiêu (Non-Goals)
- **Không thu thập Section Exercises** trong sách Doane (~310 câu áp công thức đơn lẻ lặp lại) để tập trung thời gian hoàn thiện chất lượng cao cho ~195 câu *Chapter Exercises* + bộ câu hỏi *Slide Giảng viên*.
- **Không làm ô nhập đáp án chấm điểm tự động** hay trắc nghiệm A/B/C/D.
- **Không làm "Phòng thi" kiểu khóa đáp án / đồng hồ đếm ngược ép nộp bài** — chế độ thứ hai đơn thuần là rút ngẫu nhiên 10–20 câu để luyện tập tự do.
- **Không dùng Backend hay Database** (không đăng nhập, không đồng bộ tài khoản đa thiết bị).

### Điều cần tránh (Anti-Goals)
- **Tuyệt đối không để lỗi ký tự toán học từ PDF:** Sách Doane dùng font toán học riêng khiến text thô bị biến dạng (ví dụ dấu `=` thành `5`, dấu `/` thành `y`, dấu `-` thành `2`). Dữ liệu lên web bắt buộc phải được giải mã đúng theo font span và chuẩn hóa sang LaTeX (`\alpha = 0.05`, `P(A) = f/n`).
- **Không để AI nhẩm số bằng tay:** Mọi đáp số xác suất, phân phối, $z$, $t$, $\chi^2$, khoảng tin cậy, $p$-value đều phải được tính và xác thực bằng script Python để tránh sai số làm hoang mang người ôn thi.
- **Không viết lời giải dài dòng kiểu giảng đạo lý thuyết:** Web là nguồn tổng hợp luyện đề, không phải sách giáo khoa dạy lại từ đầu — lời giải cần gọn, rõ công thức, rõ bước thay số, rõ kết luận và trực quan bằng hình SVG ở câu khó.

---

## 3. Ràng buộc (Constraints)

1. **Thời gian gấp:** Kỳ thi Final chỉ còn ít ngày, ưu tiên tốc độ ra dữ liệu chuẩn và web chạy ổn định ngay.
2. **Hạ tầng GitHub Pages miễn phí:** Chỉ phục vụ file tĩnh (HTML/CSS/JS/JSON/SVG/PNG). Không đẩy các file PDF gốc nặng (~110 MB tổng cộng, riêng sách chính ~60.5 MB và có bản quyền) lên nhánh public của GitHub Pages (`[Quyết định của Builder]`: đưa `*.pdf` vào `.gitignore`).
3. **Bài tập thiếu dữ liệu ngoài (nếu có):** Hầu hết bài trong Chapter 5–9 của Doane đều in sẵn bảng số liệu ngay trên trang sách (dù có icon Excel nhỏ bên cạnh). `[Quyết định của Builder]`: Nếu gặp câu nào bắt buộc phải mở file `.xlsx` ngoài (không in số liệu trong PDF và không giải định tính được), script sẽ đánh dấu `requiresExternalData: true` và mặc định ẩn khỏi danh sách bốc Random để người học không bốc phải câu thiếu đề.

---

## 4. Các phương án kỹ thuật đã cân nhắc (Approaches)

### Phương án 1 (Đã chọn): Web tĩnh thuần HTML + CSS + JS (ES Modules) + KaTeX CDN — Zero-Build
- **Mô tả:** Dùng HTML5, CSS Variables (chuyển Dark/Light tức thì), JavaScript chia module chuẩn ES6 (`import`/`export`), tải thư viện KaTeX qua CDN để render công thức LaTeX, đọc dữ liệu từ các file JSON tĩnh theo chương.
- **Ưu điểm:** Không cần cài Node.js hay bước `npm run build`; mở và test ngay tức thì; đẩy thẳng lên GitHub là GitHub Pages chạy luôn; dễ sửa/thêm câu hỏi chỉ bằng cách sửa file JSON; dồn tối đa thời gian vào khâu chuẩn hóa dữ liệu và lời giải.
- **Nhược điểm:** Quản lý DOM thủ công qua các module JS nhỏ thay vì framework như React (hoàn toàn phù hợp vì giao diện của dự án cố ý giữ thật tối giản).

### Phương án 2 (Đã loại): Vite + React + GitHub Actions
- **Mô tả:** Dựng SPA bằng React, đóng gói qua Vite và deploy tự động bằng GitHub Actions.
- **Lý do không chọn:** Thêm độ phức tạp về `node_modules`, cấu hình build và pipeline deploy không cần thiết cho một ứng dụng đọc đề – xem lời giải tối giản trong bối cảnh sát ngày thi.

---

## 5. Thiết kế chi tiết (Theo các quyết định đã thống nhất)

### 5.1. Luồng triển khai 2 giai đoạn (Execution Flow)
Theo đúng yêu cầu của người dùng:
1. **Ưu tiên số 1 — Chuẩn hóa quy trình dữ liệu & tạo bản Web nháp (Draft Prototype):**
   - Xây dựng pipeline trích xuất chuẩn xác (giải mã đúng font toán học Doane + trích câu hỏi Slide giảng viên + kiểm chứng số bằng Python) và hoàn thiện trước **1 chương mẫu đầy đủ** (ví dụ Chapter 5 + Slide `L3_probability.pdf`).
   - Dựng ngay **bản Web nháp cơ bản** chạy trên dữ liệu thật của chương đầu tiên này để người dùng mở xem trực tiếp bố cục thẻ câu hỏi, nút Xem đáp án, biểu đồ SVG và chế độ Random — dễ dàng yêu cầu chỉnh sửa giao diện sớm.
2. **Ưu tiên số 2 — Phủ toàn bộ dữ liệu chất lượng cao & Hoàn thiện Web + GitHub Pages:**
   - Dùng các subagents chạy song song (kèm script Python kiểm tra toán) để thu thập và viết lời giải + SVG cho toàn bộ các chương còn lại (**Chapter 6 → 9** + **Slide `L4` → `L6`**).
   - Cập nhật các chỉnh sửa giao diện theo phản hồi của người dùng trên bản nháp và cấu hình sẵn sàng đẩy lên GitHub Pages.

### 5.2. Cấu trúc thư mục (Chuẩn hóa & Sẵn sàng mở rộng đa môn)
```text
giai de stat/
├── index.html                          # Trang chính duy nhất (Zero-build)
├── .nojekyll                           # Báo GitHub Pages phục vụ thẳng file tĩnh
├── .gitignore                          # Bỏ qua *.pdf nặng và thư mục tạm
├── css/
│   └── styles.css                      # Giao diện nền đen chữ trắng & biến Light mode
├── js/
│   ├── app.js                          # Điểm vào chính, điều phối chuyển chế độ & môn học
│   ├── state.js                        # Trạng thái bộ lọc, danh sách random, theme (localStorage)
│   ├── dataLoader.js                   # Tải manifest môn học & cache JSON từng chương
│   ├── renderers/
│   │   ├── questionCard.js             # Render thẻ câu hỏi, bảng số liệu, nút Xem đáp án, KaTeX & SVG
│   │   └── filters.js                  # Thanh chọn chế độ (Theo chương / Random), nguồn, độ khó
│   └── utils/
│       └── randomizer.js               # Thuật toán bốc ngẫu nhiên Fisher-Yates không trùng lặp
├── data/
│   ├── subjects.json                   # Danh mục môn học (hiện có Statistics for Business; sau thêm môn mới tại đây)
│   └── statistics-for-business/
│       ├── meta.json                   # Danh sách chương 5–9 & mapping với Lecture 3–6
│       ├── ch05-probability.json       # Doane Ch.5 Chapter Exercises + Slide L3
│       ├── ch06-discrete.json          # Doane Ch.6 Chapter Exercises + Slide L4 (phần rời rạc)
│       ├── ch07-continuous.json        # Doane Ch.7 Chapter Exercises + Slide L4 (phần liên tục)
│       ├── ch08-sampling-est.json      # Doane Ch.8 Chapter Exercises + Slide L5
│       └── ch09-htest-one.json         # Doane Ch.9 Chapter Exercises + Slide L6
├── assets/
│   └── figures/                        # Hình cắt từ PDF nếu đề gốc có hình/biểu đồ không phải bảng chữ
└── scripts/                            # Công cụ Python hỗ trợ thu thập & kiểm tra dữ liệu (không cần khi chạy web)
    ├── extract_doane.py                # Trích xuất Chapter Exercises Ch.5–9 kèm giải mã font toán & Appendix G
    ├── extract_slides.py               # Trích xuất Exercises & Examples từ L3–L6
    └── validate_dataset.py             # Kiểm tra schema JSON, cú pháp LaTeX/SVG & kiểm chứng đáp số
```

### 5.3. Quy tắc phân loại & Ánh xạ nguồn dữ liệu
| Chương trên Web | Giáo trình Doane (Chapter Exercises) | Slide Giảng viên |
|---|---|---|
| **Chapter 5:** Probability | Ch.5 Chapter Exercises (`5.57`–`5.96`) | `L3_probability.pdf` (Exercises & Examples bài toán xác suất, Bài Cào, HPG Bayes...) |
| **Chapter 6:** Discrete Probability Distributions | Ch.6 Chapter Exercises (`6.62`–`6.91`) | `L4_distribution.pdf` — Phần biến ngẫu nhiên & phân phối rời rạc (slides 1–97: Bầu Cua, Binomial, Poisson, Hypergeometric, Geometric, Negative Binomial...) |
| **Chapter 7:** Continuous Probability Distributions | Ch.7 Chapter Exercises (`7.65`–`7.112`) | `L4_distribution.pdf` — Phần phân phối liên tục & biến đổi biến (slides 98–177: Uniform, Normal, Exponential, Triangular, Transformation...) |
| **Chapter 8:** Sampling Distributions & Estimation | Ch.8 Chapter Exercises (`8.60`–`8.97`) | `L5_inference.pdf` (Estimator, Sampling distribution, CLT, Confidence Intervals, Sample size...) |
| **Chapter 9:** One-Sample Hypothesis Tests | Ch.9 Chapter Exercises (`9.66`–`9.109`) | `L6_htest_one.pdf` (Hypothesis formalization, kiểm định $\mu$, $\pi$, $\sigma^2$, lỗi loại I/II & Power...) |

**Tiêu chí lọc câu hỏi từ Slide Giảng viên (`[Quyết định của Builder]`):**
- Lấy toàn bộ các slide mục `Exercises` / `Practices` và các slide `Examples` có đặt bài toán/tình huống cụ thể có thể tự giải được.
- Bỏ qua các ví dụ định nghĩa sơ đẳng 1 dòng (ví dụ: *"Tung 1 đồng xu thì không gian mẫu là gì?"*) và gộp các slide liên tiếp cùng giải 1 bài toán thành 1 câu hỏi hoàn chỉnh (phần đề vào câu hỏi, phần giải của giảng viên trên slide kế tiếp được chuẩn hóa vào mục Đáp án).

### 5.4. Cấu trúc dữ liệu mỗi câu hỏi (JSON Schema)
```json
{
  "id": "ch05-doane-5.83",
  "chapter": 5,
  "source": "doane",
  "sourceLabel": "Doane 5.83",
  "sectionTopic": "Bayes' Theorem",
  "isHard": true,
  "requiresExternalData": false,
  "questionHtml": "Nội dung đề bài tiếng Anh nguyên bản từ sách/slide (hỗ trợ bảng HTML và công thức KaTeX $P(A|B)$)...",
  "figure": null,
  "solution": {
    "verificationSource": "appendix_g_and_python",
    "formulasLatex": [
      "P(A_i \\mid B) = \\frac{P(B \\mid A_i) P(A_i)}{\\sum_j P(B \\mid A_j) P(A_j)}"
    ],
    "stepsHtml": "Lời giải ngắn gọn, rõ từng bước thay số và kết luận (tiếng Việt kết hợp thuật ngữ chuẩn tiếng Anh để dễ hiểu và khớp bài thi)...",
    "finalAnswerLatex": "P(A_1 \\mid B) = 0.4286",
    "diagramSvg": "<svg viewBox='0 0 420 180' ...>...</svg>"
  }
}
```
- **`[Quyết định của Builder]` về ngôn ngữ đề & lời giải:** Đề bài giữ **nguyên bản tiếng Anh** giống 100% trong sách và slide (vì đề thi Final bằng tiếng Anh); phần lời giải trình bày các bước giải thích ngắn gọn bằng **tiếng Việt kèm thuật ngữ tiếng Anh chuẩn** (ví dụ *Null hypothesis $H_0$, $p$-value, reject $H_0$*) để đọc hiểu trực quan nhanh nhất.
- **Biểu đồ SVG (`diagramSvg`):** Có mặt ở tất cả các câu khó (`isHard: true` — bao gồm mọi câu có dấu `*` trong Doane và các câu khó/nhiều bước trong Slide hoặc kiểm định dễ nhầm đuôi). SVG dùng `currentColor` và các biến CSS để hiển thị rõ nét trên cả nền đen lẫn nền trắng.

### 5.5. Giao diện & Hai chế độ học
- **Phong cách thị giác:**
  - Mặc định **Dark Mode**: nền đen tuyền/đen dịu (`#0a0a0a` / `#121212`), chữ trắng sáng (`#f5f5f5`), viền xám mảnh (`#262626`), font chữ không chân sạch sẽ, dễ đọc công thức toán lâu không mỏi mắt.
  - Góc trên bên phải có nút chuyển nhanh **Dark / Light Mode** (lưu lựa chọn vào `localStorage`).
- **Thanh điều hướng đơn giản gồm 2 tab chính:**
  1. **Bài tập theo chương (By Chapter):**
     - Chọn một chương từ Chapter 5 → Chapter 9.
     - Có bộ lọc gọn: **Nguồn** (*Tất cả / Sách Doane / Slide Giảng viên*) và **Độ khó** (*Tất cả / Chỉ câu khó `*`*).
     - Hiển thị danh sách thẻ câu hỏi theo đúng nhóm chủ đề. Dưới mỗi thẻ có nút **"Xem đáp án"** (bấm vào mở/đóng mượt mà phần Công thức + Lời giải + Biểu đồ SVG nếu có).
  2. **Luyện ngẫu nhiên (Random Mix):**
     - Chọn số câu muốn bốc (**10, 15 hoặc 20 câu** — mặc định 15 câu), tùy chọn lọc nguồn (*Tất cả / Sách + Slide / Chỉ Slide / Chỉ câu khó*) và nút **"Bốc bộ câu hỏi mới"**.
     - Hệ thống rút ngẫu nhiên các câu trộn đều từ Chapter 5 → Chapter 9.
     - **`[Quyết định của Builder]`:** Ở chế độ Random, nhãn Chương và Chủ đề trên đầu câu hỏi sẽ **tạm ẩn** (chỉ hiện mã thứ tự `Câu 1 / 15`) để không làm lộ gợi ý công thức; ngay khi bấm **"Xem đáp án"**, nhãn Chương + Nguồn (`Chapter 7 • Doane 7.89`) sẽ hiện ra cùng lời giải.

---

## 6. Những phần để Builder chủ động quyết định (Left to the Builder)

- Chi tiết bảng mã giải mã font toán học nội bộ của PDF Doane sang LaTeX trong `scripts/extract_doane.py`.
- Thư viện hàm Python tạo SVG chuẩn hóa (hàm vẽ đường cong Normal/$t$/$\chi^2$ tô miền bác bỏ 1 đuôi / 2 đuôi theo tọa độ chính xác, hàm vẽ cây xác suất Bayes 2 nhánh/3 nhánh, hàm vẽ sơ đồ Venn 2 tập hợp) để các biểu đồ SVG luôn đúng tỷ lệ toán học và đồng bộ giao diện.
- Bố cục responsive chi tiết trên màn hình laptop và điện thoại, phím tắt tiện lợi nếu cần, và tối ưu tốc độ render KaTeX khi mở danh sách ~40–60 câu một chương.
