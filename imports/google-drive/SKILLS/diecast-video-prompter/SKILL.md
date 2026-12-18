---
name: diecast-video-prompter
description: >-
  Generates 4-step vertical (9:16) 1-minute playful tactile ASMR product video plans,
  ElevenLabs voice scripts (with emotion tags), and automatically generates all 4 9:16
  video clips via Agnes Video 2.5 Flash API so the user only needs to provide the audio MP3.
  Includes accurate product dimension disclosure in voiceover and TikTok post caption
  (strictly NO text on video).
---

# Diecast Video Prompter Skill

A specialized workflow for creating high-converting, vertical 9:16 tactile hands-on showcase videos for diecast alloy model cars and collectible toys.

## 🎯 Core Concept & Video Style
- **Orientation**: 9:16 Vertical Video (TikTok, Instagram Reels, YouTube Shorts).
- **POV Style**: First-person tactile ASMR / hands-on product inspection.
- **Visuals**: Clean human hands holding, opening, touching, and rolling the model car. No talking heads, no face visible, no actor speaking directly on camera.
- **Tone & Personality (Vui Vẻ, Duyên Dáng, Không Cứng Nhắc)**:
  - Phong cách kể chuyện **vui tươi, gần gũi, dí dỏm như người chơi xe thật đang khoe món đồ chơi mới tậu với bạn bè** — **tuyệt đối tránh giọng đọc quảng cáo cứng nhắc, rập khuôn hay liệt kê thông số khô khan**.
  - **Lời thoại (Voiceover)**: Dùng cách nói đời thường, lém lỉnh, có chút bắt trend nhẹ / cà khịa đáng yêu (ví dụ: *"ví tiền lại lung lay rồi mấy ông ơi"*, *"độ chi tiết làm tui đứng hình mất 5 giây"*, *"không mua được xe thật thì rước bản này về ngắm cho đỡ ghiền"*), lồng ghép tự nhiên các tag cảm xúc tươi vui của ElevenLabs v3 (`[chuckles]`, `[playfully]`, `[laughs]`, `[excited]`, `[gasps]`, `[whispers]`, `[impressed]`, `[confidently]`).
  - **Hành động trong Prompt Video AI**: Thay vì chỉ xoay xe chậm rãi cứng đờ, thêm các cử chỉ tay sinh động, vui mắt và giàu năng lượng hơn (nhấc xe lên lắc nhẹ kiểu khoe chiến lợi phẩm, ngón tay trỏ gõ nhịp vui tai, mở cửa/nhấc capo rồi làm động tác chỉ trỏ trầm trồ, đẩy xe trượt nhẹ qua lại trên bàn một cách hào hứng và mượt mà).
- **Audio & Sound**: Pure Voiceover + Tactile ASMR Sound Effects ONLY. **NO BACKGROUND MUSIC (Tuyệt đối không dùng nhạc nền)**. Retain clean, intimate acoustic space with natural, lively ElevenLabs v3 emotive voiceover (`[chuckles]`, `[playfully]`, `[excited]`, `[impressed]`, `[gasps]`, `[whispers]`) and physical object sounds (metal tapping, door clicks, rubber wheels rolling).
- **Structure**: 4 synchronized steps, 15 seconds per step = **60 seconds (1 minute)** total.
- **🚫 TUYỆT ĐỐI KHÔNG GHI TEXT LÊN VIDEO (Strictly NO On-Screen Text / Overlays / Subtitles)**:
  - Video thành phẩm phải hoàn toàn sạch chữ (100% clean visual).
  - Không chèn text kích thước, không phụ đề (subtitles), không chèn banner hay chữ chạy trên màn hình.
  - Toàn bộ khung hình dành trọn vẹn cho việc phô diễn sản phẩm và hiệu ứng xúc giác ASMR.
- **⚠️ Strict Product Authenticity (Tuyệt Đối Không Tự Chế Tính Năng Sản Phẩm)**:
  - Chỉ dựa trên những chi tiết vật lý nhìn thấy rõ ràng trên ảnh sản phẩm thực tế (khối kim loại đúc, mở nắp capo cơ học, mở cửa, bánh cao su lăn trơn, chi tiết nội thất, nước sơn, tem xe).
  - **TUYỆT ĐỐI KHÔNG TỰ CHẾ HOẶC SUY ĐOÁN TÍNH NĂNG** nếu người dùng chưa cung cấp hoặc yêu cầu:
    - ❌ **Không tự thêm đèn phát sáng** (headlights / taillights lighting up, hiệu ứng LED phát sáng).
    - ❌ **Không tự thêm âm thanh đồ chơi phát ra từ xe** (tiếng còi "bíp bíp", tiếng động cơ điện tử, nhạc đồ chơi, chip loa tích hợp trong xe).
    - ❌ **Không tự thêm chạy cót** (pull-back motor), điều khiển từ xa (RC), phun khói, pin điện tử.
  - **CHỈ KHI NÀO NGƯỜI DÙNG YÊU CẦU** thì mới đưa tính năng đó vào kịch bản, lời thoại và video prompt.

- **⚖️ Tuân Thủ Nghiêm Ngặt Chính Sách AIGC TikTok Shop (Policy ID: 6832782790018833)**:
  > Theo quy định chính thức của TikTok Shop Academy về Nội dung do Trí tuệ Nhân tạo tạo ra (AIGC), người sáng tạo và nhà bán hàng bắt buộc phải tuân thủ 3 nguyên tắc vàng để tránh bị quét vi phạm, gỡ video hoặc trừ điểm sức khỏe tài khoản (Account Health):
  1. **Không làm sai lệch sản phẩm (No False Representation)**: Video AI phải phản ánh chuẩn xác 100% kích thước, tỷ lệ, màu sắc, chất liệu của sản phẩm thực tế trên giỏ hàng (PDP).
  2. **Không tự chế/thổi phồng tính năng (No Hallucinated Features)**: Tuyệt đối không thêm đèn phát sáng, âm thanh còi/nhạc đồ chơi điện tử, hoặc tính năng tự chạy nếu sản phẩm thực tế là mô hình tĩnh.
  3. **Minh bạch kích thước thực tế**: Bắt buộc công bố kích thước thực tế (Dài × Rộng × Cao, đơn vị cm) trong Lời thoại Step 04, trong phần Caption bài đăng, và gắn Badge kính mờ ở góc trên bên trái màn hình (Top-Left Safe Area).
  4. **Bắt buộc bật nhãn AIGC**: Nhắc nhở người bán luôn bật toggle **"Nội dung do AI tạo" (AI-generated content label)** trong phần cài đặt trước khi bấm Đăng trên TikTok Shop.

---

## 📐 4-Step Standard Timeline (15s / Step = 60s Total)

| Step | Timecode | Key Focus | Physical Hand Action | Voice Tone & Emotion Tags |
| :--- | :--- | :--- | :--- | :--- |
| **01** | `00:00 - 00:15` | **The Fun Hook & Weight** | Picking car up with a playful tilt/wiggle like showing off a new treasure, cheeky double-tap on alloy roof, bouncing weight slightly in palm | `[chuckles]`, `[playfully]`, `[impressed]` (Witty relatable hook, heavy alloy surprise, playful metal tap) |
| **02** | `00:15 - 00:30` | **Playful Mechanical Reveal** | Eager fingers popping open hood/doors with crisp clicks, pointing playfully at miniature details, tilting closer like showing a friend | `[curious]`, `[gasps]`, `[excited]` (Delightful surprise at craft & hidden details, lively storytelling) |
| **03** | `00:30 - 00:45` | **Show-Off Details & Flex** | Spinning/angling car with flair to flex iconic rear wing, taillights, exhaust, wheels & cockpit, light playful finger graze | `[playfully]`, `[laughs]`, `[whispers]` (Cheeky admiration, fun comparisons, crisp tactile flex) |
| **04** | `00:45 - 01:00` | **Fun Glide, Size & Witty CTA** | Setting down with a neat bounce, playful push-and-glide across tabletop, framing palm scale clearly + cheerful size disclosure & CTA | `[excited]`, `[chuckles]`, `[confidently]` (Fun rolling moment, clear size disclosure + friendly witty CTA giỏ hàng) |

---

## 🛠️ Step-by-Step Procedure for the Agent

When given a folder containing product photos (e.g. `1/`):

### 1. Inspect Product Folder

#### 1a. Read `mota.txt` First (BẮT BUỘC)
Trước khi xem ảnh, **luôn đọc file `mota.txt`** trong thư mục sản phẩm (VD: `26/mota.txt`) bằng `view_file`:
- File này chứa tên sản phẩm, tên xe/model, tỉ lệ (VD: 1:24), và các đặc điểm nổi bật đã được người bán mô tả.
- Dùng thông tin này làm **nguồn sự thật chính** về tên model, tỉ lệ, dòng xe (SUV, supercar, truck...) và tính năng được công bố.
- Nếu file `mota.txt` không tồn tại → tiếp tục bước 1b mà không cần hỏi.

#### 1b. Examine Product Images
Sau khi đọc `mota.txt`, dùng `list_dir` để liệt kê thư mục và `view_file` để xem tất cả ảnh sản phẩm. Đối chiếu ảnh với thông tin từ `mota.txt` để xác nhận:
- Car model, manufacturer, and trim (xác nhận từ `mota.txt`).
- Key interactive parts strictly visible in photos (opening hood, opening doors, spoiler, wheels, engine bay).
- Paint finish (glossy, metallic, matte, livery decals).
- **Nguyên tắc cốt lõi**: Không tự chế tính năng (đèn sáng, âm thanh còi/nhạc trong xe, chạy cót...). Chỉ đưa vào khi người dùng chủ động yêu cầu.
- **📏 Thu thập kích thước thực tế**:
  - Đọc thông tin kích thước từ `mota.txt` trước, sau đó từ ảnh sản phẩm (nếu có nhãn/thẻ kích thước).
  - Nếu không tìm thấy ở cả 2 nguồn → **hỏi người dùng ngay**: "Kích thước thực tế của sản phẩm này là bao nhiêu? (Dài × Rộng × Cao, đơn vị cm)".
  - Lưu lại giá trị này để dùng trong voiceover Step 04 và caption mô tả bài đăng TikTok Shop (tuyệt đối KHÔNG ghi text lên video).

### 2. Craft ElevenLabs Voiceover & Sound Design (15s / Step)
- **No Background Music (Không dùng nhạc nền)**: Tuyệt đối không gợi ý hoặc chèn bất kỳ bản nhạc nền (BGM) nào. Giữ video thuần túy âm thanh ASMR tương tác thực tế + giọng đọc để tăng độ tin cậy và tự nhiên.
- **Playful, Conversational Vietnamese Voice (Vui Vui, Tự Nhiên, Không Cứng Nhắc)**:
  - Viết lời thoại như đang trò chuyện vui vẻ với hội anh em mê xe trên TikTok — có mở đầu hài hước/gây tò mò, cảm thán tự nhiên, nhấn nhá duyên dáng, tránh lặp đi lặp lại các mẫu câu quảng cáo khô cứng.
  - Phối hợp linh hoạt các tag cảm xúc tươi vui như `[chuckles]`, `[playfully]`, `[laughs]`, `[excited]`, `[gasps]`, `[curious]`, `[whispers]`, `[impressed]`, `[confidently]`.
- Length: **~50 to 60 words** per step (**~210 to 235 words** total for 4 steps, excluding `[emotion]` tags) to comfortably fill **~52 to 58 seconds** with lively cadence, playful pauses, and breathing room for tactile ASMR foley sounds.
- Embed ElevenLabs v3 tags from [`resources/tag_cheatsheet.md`](./resources/tag_cheatsheet.md) or [`tag.txt`](file:///Users/kimlong/Documents/VIDEO_DO_CHOI_XIN/tag.txt).
- Specify accompanying physical ASMR sound effects for each step (metal tapping, hood click, door hinges, tire roll).

### 3. Generate Image-to-Video (I2V) Prompts (15s Pace)
Write high-fidelity, lively yet cinematic English prompts tailored for tools like **Kling AI**, **Runway Gen-3 Alpha**, **Luma Dream Machine**, or **Hailuo Minimax**:
- Always include: `Vertical 9:16 aspect ratio`, dynamic engaging POV camera movement (`lively close-up POV shot`, `playful macro tracking shot`), crisp lighting (`sleek studio rim lighting`, `clean stylish studio tabletop`), expressive yet natural hand motion (`expressive human hands playfully tilting, tapping, inspecting, and rolling the model with cheerful collector energy — natural and lively, never stiff or robotic`), and rendering tokens (`8k resolution, photorealistic, 24fps, cinematic product showcase`).
- **KEEP MOTION SIMPLE & NATURAL (Cử Chỉ Đơn Giản, Không Cố Mở Nhiều Chi Tiết Cùng Lúc)**: Để AI video (đặc biệt là Agnes Video 2.5 Flash) giữ hình dáng xe chuẩn 100% không bị méo hay biến dạng, mỗi clip chỉ nên có **1 chuyển động tay đơn giản, rõ ràng** (VD: Bước 1 nhấc lên xoay nhẹ & gõ nóc; Bước 2 **chỉ mở nhẹ 1 cánh cửa hông đơn giản**, không cố cạy/mở đồng thời nhiều chi tiết phức tạp; Bước 3 xoay ngắm góc xe đóng kín; Bước 4 đặt xuống bàn đẩy lăn êm).
- **MANDATORY Anti-Text Clause in Prompt (Cấm Tuyệt Đối Text Trên Video Do AI Sinh)**:
  - **Trong Positive Prompt**: Luôn bắt buộc chèn `clean footage without text or subtitles, no on-screen text, no words, no watermark` trực tiếp vào prompt để AI video generator không tự sinh chữ hay phụ đề rác.
  - **Trong Negative Prompt**: Luôn bắt buộc có `text, words, subtitles, watermark, typography, letters, signage, captions, logo, signature, title, credits, labels, interface, UI`.
- **MANDATORY Audio Clause in Prompt**: Always explicitly insert `tactile ASMR sound effects, pure foley, no background music, no BGM` trực tiếp vào Positive Prompt để các công cụ AI sinh video kèm âm thanh (Kling, Runway, Hailuo) không tự ý ghép nhạc nền.
- **MANDATORY Anti-Hallucination Clause in Prompt (Chống Tự Chế Tính Năng)**:
  - **Trong Positive Prompt**: Luôn chèn rõ ràng `static collectible diecast model with headlights off, taillights off, no electronic lights, no toy sounds` để AI không tự ý bật đèn pha/đèn hậu hay tự tạo âm thanh đồ chơi điện tử.
  - **Trong Negative Prompt**: Luôn bổ sung đầy đủ `headlights on, glowing lights, flashing lights, working lights, electronic toy sounds, toy speaker audio, horn sound, engine rev sound, pullback motor, self-moving, battery powered` cùng với `background music, BGM, music, songs` và các token chống biến dạng cơ thể (`blurry hands, mutated fingers, extra fingers, distorted car body, jitter`).

### 4. Package into Interactive `index.html`
Create a standalone `index.html` file inside the product directory (e.g., `26/index.html`):
- **Gộp chung Positive Prompt & Negative Prompt vào 1 khối duy nhất (Combo Block)**: Hiển thị liền mạch để người dùng dễ quan sát. Cung cấp nút **"📋 Sao chép chung"** (copy cả 2 cùng lúc theo định dạng `Prompt:\n...\n\nNegative Prompt:\n...`) cùng với các nút chép riêng lẻ (`Chép Prompt`, `Chép Negative`).
- **Nút chép cả ảnh và prompt cho từng bước**: Mỗi step phải hiển thị đúng ảnh tham chiếu đang dùng cho step đó và có nút **"📋 Sao chép ảnh + Prompt + Negative"**. Một lần bấm phải ghi cả ảnh tham chiếu dưới MIME `image/png` và cặp Positive/Negative Prompt dưới MIME `text/plain` vào cùng clipboard item, ví dụ `navigator.clipboard.write([new ClipboardItem({'image/png': pngBlob, 'text/plain': new Blob([comboText], {type: 'text/plain'})})])`. Dùng đường dẫn ảnh tương đối của trang sản phẩm. Chạy trên HTTPS (GitHub Pages hỗ trợ); nếu trình duyệt/permission không hỗ trợ ghi cả hai định dạng, hiện thông báo lỗi rõ ràng — **không im lặng chỉ chép mỗi ảnh hoặc mỗi prompt**.
- Vẫn giữ các nút chép prompt-only, negative-only và prompt+negative dạng text-only để tương thích nơi nhận không hỗ trợ clipboard đa định dạng. Hiển thị trạng thái sau khi chép thành công/thất bại.
- Embed reference images using relative paths with click-to-zoom (lightbox).
- Cung cấp nút sao chép trọn bộ 60s lời thoại ElevenLabs ở đầu trang để tiện tạo 1 file audio duy nhất.
- Apply high-contrast dark theme styling with responsive layout.
- **📏 Hiển thị ô "Kích thước sản phẩm"**:
  - **Vị trí**: Đặt dimension box **BÊN TRONG** khối "Toàn Bộ Lời Thoại ElevenLabs", ngay giữa header của block và đoạn lời thoại `vo-full` — **không** đặt ngoài thành section riêng biệt.
  - Layout thứ tự bên trong `.voiceover-full-block`: `block-group-header` → `dimension-box` → `code-text#vo-full`.
  - Hiển thị kích thước thực tế (D × R × C) trong dimension box màu cam/vàng nổi bật.
  - Ghi chú rõ: Dùng để dán vào **mô tả bài đăng TikTok Shop** và đọc trong voiceover Step 04 — **TUYỆT ĐỐI KHÔNG ghi text lên video**.
  - Cung cấp nút **"📋 Sao chép Caption TikTok Shop"** với nội dung: `📐 Kích thước thực tế: [D] × [R] × [C] cm`.

### 5. Tự Động Sinh Ngay 4 Video 9:16 Bằng Agnes Video 2.5 Flash (Mặc Định — Người Dùng Chỉ Cần Làm Audio!)
Ngay sau khi hoàn tất Bước 4 (đã có đủ 4 ảnh sạch `1.png`–`4.png`, `mota.txt`, và `index.html`), **Agent PHẢI tự động chạy luôn script tạo 4 clip video miễn phí qua Agnes Video 2.5 Flash** (`agnes-video-2.5-flash`, chạy tuần tự `--concurrency 1` để tương thích gói Free không bị rate limit, mỗi clip **12 giây**, dọc **9:16**, `720P` → `720×1280`):

```bash
# Chạy tự động cả 4 clip tuần tự (lưu thẳng vào <folder>/videos/1_agnes.mp4 .. 4_agnes.mp4)
# Tự bỏ qua bước đã có file MP4; nếu đã có file voice .mp3 thì tự ghép luôn final_video.mp4!
python3 .agents/skills/diecast-video-prompter/scripts/generate_videos_agnes.py <folder> --auto-edit

# Chạy lại riêng 1 bước chưa ưng ý (VD: bước 2):
python3 .agents/skills/diecast-video-prompter/scripts/generate_videos_agnes.py <folder> --steps 2 --force

# Đổi thời lượng (4–12s) hoặc chế độ keyframe nếu cần:
python3 .agents/skills/diecast-video-prompter/scripts/generate_videos_agnes.py <folder> --seconds 10 --mode keyframe
```

- **Cấu hình API Key**: Lưu tại `.agents/skills/diecast-video-prompter/.env` (`AGNES_API_KEY=...`, `AGNES_MODEL=agnes-video-2.5-flash`, `AGNES_SECONDS=12`).
- **Trải nghiệm rảnh tay cho người dùng**:
  1. Người dùng chỉ cần đưa ảnh sản phẩm (và link TikTok Shop nếu có) → gọi `/diecast-video-prompter`.
  2. Agent tự cắt 4 ảnh sạch → viết kịch bản vui vẻ + `index.html` → **chạy song song sinh luôn cả 4 clip `1_agnes.mp4`–`4_agnes.mp4`** trong `<folder>/videos/` (~4–5 phút cho cả 4 clip cùng lúc!).
  3. Người dùng chỉ cần copy lời thoại tạo 1 file audio `.mp3` (ElevenLabs), thả vào `<folder>/` rồi gọi `/diecast-video-editor` (hoặc thả sẵn `.mp3` từ đầu để `--auto-edit` xuất thẳng `final_video.mp4`).

---

## 📚 References & Resources
- [Agnes Video 2.5 Flash Auto Generator](./scripts/generate_videos_agnes.py)
- [Agnes API Config (`.env`)](./.env)
- [ElevenLabs Audio Tag Cheatsheet](./resources/tag_cheatsheet.md)
- [HTML Interactive Plan Template](./resources/html_template.html)
- [Reference Example: Nissan Skyline GT-R R34](./examples/nissan_r34_plan.md)
