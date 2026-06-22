class Rectangle:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

    def right(self):
        return self.x + self.width

    def bottom(self):
        return self.y + self.height


class PackedPart:
    def __init__(self, name, x, y, width, height, rotated=False):
        self.name = name
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rotated = rotated

    def to_dict(self):
        return {
            "name": self.name,
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "rotated": self.rotated
        }


class GuillotinePacking:
    def __init__(self, sheet_width, sheet_height, dead_zones=None):
        self.sheet_width = sheet_width
        self.sheet_height = sheet_height
        self.free_rectangles = [Rectangle(0, 0, sheet_width, sheet_height)]
        self.packed_parts = []
        self.total_parts_area = 0

        if dead_zones:
            for dz in dead_zones:
                self._subtract_dead_zone(dz)
            self._remove_contained()
            self._merge_free_rectangles()

    def _rects_overlap(self, a, b):
        return (a.x < b.right() and a.right() > b.x and
                a.y < b.bottom() and a.bottom() > b.y)

    def _subtract_dead_zone(self, dz):
        dz_rect = Rectangle(dz['x'], dz['y'], dz['width'], dz['height'])
        new_free = []
        for rect in self.free_rectangles:
            if not self._rects_overlap(rect, dz_rect):
                new_free.append(rect)
                continue
            slices = self._cut_rect(rect, dz_rect)
            new_free.extend(slices)
        self.free_rectangles = new_free

    def _cut_rect(self, rect, dz):
        result = []
        left = Rectangle(rect.x, rect.y, dz.x - rect.x, rect.height)
        if left.width > 0 and left.height > 0:
            result.append(left)

        right = Rectangle(dz.right(), rect.y, rect.right() - dz.right(), rect.height)
        if right.width > 0 and right.height > 0:
            result.append(right)

        top = Rectangle(max(rect.x, dz.x), rect.y,
                        min(rect.right(), dz.right()) - max(rect.x, dz.x),
                        dz.y - rect.y)
        if top.width > 0 and top.height > 0:
            result.append(top)

        bottom = Rectangle(max(rect.x, dz.x), dz.bottom(),
                           min(rect.right(), dz.right()) - max(rect.x, dz.x),
                           rect.bottom() - dz.bottom())
        if bottom.width > 0 and bottom.height > 0:
            result.append(bottom)

        return [r for r in result if r.width > 0 and r.height > 0]

    def _find_best_position(self, part_width, part_height):
        best_score = float('inf')
        best_rect = None
        best_rotated = False

        for rect in self.free_rectangles:
            if rect.width >= part_width and rect.height >= part_height:
                score = min(rect.width - part_width, rect.height - part_height)
                if score < best_score:
                    best_score = score
                    best_rect = rect
                    best_rotated = False

            if rect.width >= part_height and rect.height >= part_width:
                score = min(rect.width - part_height, rect.height - part_width)
                if score < best_score:
                    best_score = score
                    best_rect = rect
                    best_rotated = True

        return best_rect, best_rotated

    def _split_rectangle(self, rect, used_width, used_height):
        remaining_right = rect.width - used_width
        remaining_top = rect.height - used_height

        new_rects = []

        if remaining_right > 0 and used_height > 0:
            new_rects.append(Rectangle(
                rect.x + used_width,
                rect.y,
                remaining_right,
                used_height
            ))

        if remaining_top > 0:
            new_rects.append(Rectangle(
                rect.x,
                rect.y + used_height,
                rect.width,
                remaining_top
            ))

        return new_rects

    def _is_contained(self, inner, outer):
        return (inner.x >= outer.x and
                inner.y >= outer.y and
                inner.right() <= outer.right() and
                inner.bottom() <= outer.bottom())

    def _remove_contained(self):
        i = 0
        while i < len(self.free_rectangles):
            j = i + 1
            while j < len(self.free_rectangles):
                if self._is_contained(self.free_rectangles[i], self.free_rectangles[j]):
                    self.free_rectangles.pop(i)
                    i = max(i - 1, 0)
                    break
                elif self._is_contained(self.free_rectangles[j], self.free_rectangles[i]):
                    self.free_rectangles.pop(j)
                else:
                    j += 1
            else:
                i += 1

    def _merge_free_rectangles(self):
        max_rounds = len(self.free_rectangles) * 2
        rounds = 0
        merged = True
        while merged and rounds < max_rounds:
            merged = False
            rounds += 1
            i = 0
            while i < len(self.free_rectangles):
                j = i + 1
                while j < len(self.free_rectangles):
                    r1 = self.free_rectangles[i]
                    r2 = self.free_rectangles[j]

                    if r1.x == r2.x and r1.width == r2.width:
                        if r1.bottom() == r2.y:
                            r1.height += r2.height
                            self.free_rectangles.pop(j)
                            merged = True
                            continue
                        elif r2.bottom() == r1.y:
                            r1.y = r2.y
                            r1.height += r2.height
                            self.free_rectangles.pop(j)
                            merged = True
                            continue

                    if r1.y == r2.y and r1.height == r2.height:
                        if r1.right() == r2.x:
                            r1.width += r2.width
                            self.free_rectangles.pop(j)
                            merged = True
                            continue
                        elif r2.right() == r1.x:
                            r1.x = r2.x
                            r1.width += r2.width
                            self.free_rectangles.pop(j)
                            merged = True
                            continue

                    j += 1
                i += 1

        self._remove_contained()

    def pack(self, parts):
        part_list = []
        for part in parts:
            for _ in range(part.get('quantity', 1)):
                part_list.append({
                    'name': part['name'],
                    'width': part['width'],
                    'height': part['height'],
                    'area': part['width'] * part['height']
                })

        part_list.sort(key=lambda p: p['area'], reverse=True)

        for part in part_list:
            best_rect, rotated = self._find_best_position(part['width'], part['height'])

            if best_rect is None:
                continue

            if rotated:
                actual_width = part['height']
                actual_height = part['width']
            else:
                actual_width = part['width']
                actual_height = part['height']

            packed = PackedPart(
                name=part['name'],
                x=best_rect.x,
                y=best_rect.y,
                width=actual_width,
                height=actual_height,
                rotated=rotated
            )
            self.packed_parts.append(packed)
            self.total_parts_area += actual_width * actual_height

            self.free_rectangles.remove(best_rect)

            new_rects = self._split_rectangle(best_rect, actual_width, actual_height)
            self.free_rectangles.extend(new_rects)

            self._merge_free_rectangles()

        sheet_area = self.sheet_width * self.sheet_height
        utilization = (self.total_parts_area / sheet_area * 100) if sheet_area > 0 else 0

        return {
            "sheet_width": self.sheet_width,
            "sheet_height": self.sheet_height,
            "utilization": round(utilization, 2),
            "total_parts_area": self.total_parts_area,
            "packed_count": len(self.packed_parts),
            "parts": [p.to_dict() for p in self.packed_parts]
        }


def calculate_packing(sheet_width, sheet_height, parts, dead_zones=None):
    packer = GuillotinePacking(sheet_width, sheet_height, dead_zones)
    return packer.pack(parts)
