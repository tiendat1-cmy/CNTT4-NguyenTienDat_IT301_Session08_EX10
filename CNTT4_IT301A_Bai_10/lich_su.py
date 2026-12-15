"""Lịch sử nghe gần đây: danh sách liên kết đôi, bài vừa nghe nằm ở đầu. Mỗi node giữ chuỗi "MÃ_BÀI - TÊN_BÀI"."""


class Node:
    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class RecentHistory:
    def __init__(self, limit=4):
        self.head = None      # bài vừa nghe gần nhất
        self.tail = None      # bài nghe lâu nhất
        self.size = 0         # số bài trong lịch sử
        self.limit = limit    # số bài tối đa được giữ

    def _normalize_code(self, code):
        """Xóa khoảng trắng hai đầu và chuyển mã bài thành chữ hoa."""
        return code.strip().upper()

    def _find_node(self, normalized_code):
        """Tìm node có mã bài khớp normalized_code, trả về None nếu không thấy."""
        current = self.head
        while current is not None:
            node_code = current.value.split(" - ", 1)[0]
            if node_code == normalized_code:
                return current
            current = current.next
        return None

    def _insert_head(self, node):
        """Chèn một node (đã tách rời) vào đầu danh sách trong O(1)."""
        node.prev = None          # node ở đầu không có node đứng trước
        node.next = self.head     # nối node mới tới head cũ
        if self.head is None:
            # Danh sách đang rỗng: head và tail cùng trỏ tới node này
            self.head = node
            self.tail = node
        else:
            # Head cũ lùi về sau node mới
            self.head.prev = node
            self.head = node
        self.size += 1

    def _unlink(self, node):
        """Gỡ một node bất kỳ khỏi danh sách trong O(1) (xử lý đủ 4 trường hợp)."""
        if node.prev is None:
            # Node ở đầu (hoặc node duy nhất): dời head sang node kế tiếp
            self.head = node.next
        else:
            # Nối node đứng trước vượt qua node bị gỡ
            node.prev.next = node.next

        if node.next is None:
            # Node ở cuối (hoặc node duy nhất): lùi tail về node đứng trước
            self.tail = node.prev
        else:
            # Nối node đứng sau trỏ ngược về node đứng trước
            node.next.prev = node.prev

        # Xóa sạch liên kết của node đã gỡ
        node.prev = None
        node.next = None
        self.size -= 1

    def record(self, code, title):
        """Ghi nhận một lượt nghe. Trả về thông báo (xem đề, mục 2.1)."""
        clean_code = self._normalize_code(code)
        clean_title = title.strip()
        entry = f"{clean_code} - {clean_title}"

        existing = self._find_node(clean_code)
        if existing is not None:
            if existing is self.head:
                return f"Bài {clean_code} đang ở đầu lịch sử."
            # Gỡ node cũ khỏi vị trí hiện tại rồi đưa chính node đó lên đầu
            self._unlink(existing)
            self._insert_head(existing)
            return f"Đã đưa lên đầu: {existing.value}"

        new_node = Node(entry)
        self._insert_head(new_node)

        if self.size > self.limit:
            oldest = self.tail
            self._unlink(oldest)
            return f"Đã ghi: {entry} (bỏ bài cũ nhất: {oldest.value})"

        return f"Đã ghi: {entry}"

    def remove_song(self, code):
        """Xóa một bài khỏi lịch sử. Trả về thông báo (xem đề, mục 2.2)."""
        clean_code = self._normalize_code(code)
        target = self._find_node(clean_code)
        if target is None:
            return f"Không tìm thấy bài {clean_code} trong lịch sử."

        self._unlink(target)
        return f"Đã xóa khỏi lịch sử: {target.value}"

    def to_lines(self):
        """Trả về list các dòng, bài vừa nghe gần nhất đứng trước (xem đề, mục 2.3)."""
        if self.head is None:
            return ["Chưa có lịch sử nghe."]

        lines = []
        current = self.head
        index = 1
        while current is not None:
            lines.append(f"{index}. {current.value}")
            current = current.next
            index += 1
        return lines

    def to_lines_oldest_first(self):
        """Trả về list các dòng, bài nghe lâu nhất đứng trước, đi từ tail theo prev (xem đề, mục 2.4)."""
        if self.tail is None:
            return ["Chưa có lịch sử nghe."]

        lines = []
        current = self.tail
        index = 1
        while current is not None:
            lines.append(f"{index}. {current.value}")
            current = current.prev
            index += 1
        return lines


if __name__ == "__main__":
    history = RecentHistory(limit=4)
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("  zm002 ", " Mưa đêm "))
    print(history.record("ZM003", "Đường về nhà"))
    print(history.record("zm001", "Bình minh trên phố"))
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("ZM004", "Phố cũ"))
    print(history.record("ZM005", "Gió qua thềm"))
    for line in history.to_lines():
        print(line)
    print("Từ cũ đến mới:")
    for line in history.to_lines_oldest_first():
        print(line)
    print("Số bài trong lịch sử:", history.size)
    print(history.remove_song("ZM999"))
    print(history.remove_song("zm003"))
    print(history.remove_song("ZM005"))
    for line in history.to_lines():
        print(line)
    print("Bài cũ nhất:", history.tail.value)
