# Phân tích và thiết kế: lịch sử "Nghe gần đây"

## 1. Input / Output

| Chức năng | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `record(code, title)` | `code: str` (mã bài), `title: str` (tên bài) | `str`: `"Đã ghi: MÃ_BÀI - TÊN_BÀI"` | - **Bẫy 1** (thừa khoảng trắng, mã thường): chuẩn hóa rồi ghi bình thường.<br>- **Bẫy 2** (bài đã có, không ở đầu): `"Đã đưa lên đầu: MÃ_BÀI - TÊN_BÀI"`.<br>- **Bẫy 3** (bài đang ở đầu): `"Bài MÃ_BÀI đang ở đầu lịch sử."`.<br>- **Bẫy 4** (vượt `limit`): `"Đã ghi: MÃ_BÀI - TÊN_BÀI (bỏ bài cũ nhất: MÃ_CŨ - TÊN_CŨ)"`. |
| `remove_song(code)` | `code: str` (mã bài cần xóa) | `str`: `"Đã xóa khỏi lịch sử: MÃ_BÀI - TÊN_BÀI"` | - **Bẫy 1** (thừa khoảng trắng, mã thường): chuẩn hóa rồi tìm xóa.<br>- **Bẫy 5** (không tìm thấy): `"Không tìm thấy bài MÃ_BÀI trong lịch sử."`.<br>- **Bẫy 5** (xóa đầu / cuối / duy nhất): vẫn trả `"Đã xóa khỏi lịch sử: ..."`, đồng thời cập nhật đúng `head`, `tail`, `size`. |
| `to_lines()` | Không có | `list[str]`: các dòng `"1. MÃ - TÊN"`, `"2. ..."`, từ `head` đến `tail` | Danh sách rỗng (`head is None`): `["Chưa có lịch sử nghe."]` |
| `to_lines_oldest_first()` | Không có | `list[str]`: các dòng `"1. MÃ - TÊN"`, `"2. ..."`, từ `tail` ngược về `head` | Danh sách rỗng (`tail is None`): `["Chưa có lịch sử nghe."]` |

## 2. Giải pháp

### Cách tổ chức mã để không lặp các đoạn sửa liên kết

Thay vì viết lại logic thao tác con trỏ ở nhiều nơi trong `record` và `remove_song`, tách các thao tác cơ bản thành phương thức phụ dùng chung:

- `_normalize_code(code)`: xóa khoảng trắng hai đầu và đổi thành chữ hoa.
- `_find_node(normalized_code)`: duyệt từ `head` theo `next` để tìm node khớp mã bài.
- `_insert_head(node)`: chèn một node đã tách rời vào đầu danh sách, cập nhật `head`, `tail` (nếu rỗng), `prev`, `next` và `size += 1`. Dùng chung cho cả hai chỗ trong `record` (thêm bài mới và đưa bài nghe lại lên đầu).
- `_unlink(node)`: gỡ một node bất kỳ khỏi danh sách, xử lý trọn vẹn cả 4 trường hợp vị trí và `size -= 1`. Dùng chung cho `remove_song`, nhánh nghe lại bài cũ trong `record`, và nhánh bỏ bài cũ nhất (`tail`) khi vượt `limit`.

### Hình vẽ bốn trường hợp gỡ node và các liên kết phải sửa

```plaintext
1) Node ở đầu (X là head, còn node B phía sau):
   Trước: None <- [X] <-> [B] <-> ...
   Sau:           None <- [B] <-> ...   (head = B, B.prev = None)

2) Node ở giữa (có A trước, B sau):
   Trước: ... <-> [A] <-> [X] <-> [B] <-> ...
   Sau:   ... <-> [A] <---------> [B] <-> ...   (A.next = B, B.prev = A)

3) Node ở cuối (X là tail, có node A phía trước):
   Trước: ... <-> [A] <-> [X] -> None
   Sau:   ... <-> [A] -> None           (tail = A, A.next = None)

4) Node duy nhất (X vừa là head vừa là tail):
   Trước: None <- [X] -> None
   Sau:   head = None, tail = None
```

| Trường hợp | Liên kết phải sửa |
|---|---|
| Node ở đầu | `head = node.next`; `node.next.prev = None`; xóa `node.prev = node.next = None`; `size -= 1` |
| Node ở giữa | `node.prev.next = node.next`; `node.next.prev = node.prev`; xóa `node.prev = node.next = None`; `size -= 1` |
| Node ở cuối | `tail = node.prev`; `node.prev.next = None`; xóa `node.prev = node.next = None`; `size -= 1` |
| Node duy nhất | `head = None`; `tail = None`; xóa `node.prev = node.next = None`; `size -= 1` |

## 3. Mã giả của record (đủ bốn nhánh)

```plaintext
Hàm record(code, title):
    clean_code  <- xóa khoảng trắng hai đầu và viết hoa(code)
    clean_title <- xóa khoảng trắng hai đầu(title)
    entry       <- clean_code + " - " + clean_title

    existing <- _find_node(clean_code)

    Nếu existing khác None:
        // Nhánh 1: Bài đang ở đầu lịch sử
        Nếu existing là head:
            Trả về "Bài " + clean_code + " đang ở đầu lịch sử."

        // Nhánh 2: Nghe lại bài đã có (ở giữa hoặc ở cuối)
        _unlink(existing)
        _insert_head(existing)
        Trả về "Đã đưa lên đầu: " + existing.value

    // Bài chưa có trong lịch sử: tạo node mới và đưa lên đầu
    new_node <- Node(entry)
    _insert_head(new_node)

    // Nhánh 3: Vượt quá giới hạn limit
    Nếu size > limit:
        oldest <- tail
        _unlink(oldest)
        Trả về "Đã ghi: " + entry + " (bỏ bài cũ nhất: " + oldest.value + ")"

    // Nhánh 4: Bài mới, chưa vượt giới hạn
    Trả về "Đã ghi: " + entry
```

## 4. Big-O thời gian (n là số bài trong lịch sử)

| Chức năng | Big-O | Lý do |
|---|---|---|
| `record` | $O(n)$ | Phải duyệt từ `head` để kiểm tra bài đã có trong lịch sử chưa (tối đa $n$ node); các bước gỡ/chèn/xóa `tail` đều là $O(1)$. |
| `remove_song` | $O(n)$ | Phải duyệt tuần tự từ `head` để tìm node có mã tương ứng (xấu nhất $n$ node); bước `_unlink` là $O(1)$. |
| `to_lines` | $O(n)$ | Duyệt đúng một lượt qua toàn bộ $n$ node từ `head` theo `next`. |
| `to_lines_oldest_first` | $O(n)$ | Duyệt đúng một lượt qua toàn bộ $n$ node từ `tail` theo `prev`. |

Trong `record`: bước $O(n)$ là tìm kiếm xem bài đã tồn tại trong lịch sử hay chưa (`_find_node`), bước $O(1)$ là gỡ node cũ (`_unlink`), chèn node lên đầu (`_insert_head`), và bỏ bài cũ nhất ở `tail` khi vượt `limit`.
