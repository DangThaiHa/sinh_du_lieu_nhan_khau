import argparse
import json
import random
import tempfile
import zipfile
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

SO_NHAN_KHAU = 1_000_000
SO_HO_KHAU = 333_788
SO_NGUOI_DA_ROI_HO = 39_189

DIA_BAN = {
    "Hà Nội": ["Ba Đình", "Bồ Đề", "Cửa Nam", "Giảng Võ", "Hoàn Kiếm", "Hồng Hà", "Ngọc Hà", "Phú Thượng", "Tây Hồ", "Việt Hưng"],
    "Hải Phòng": ["Chu Văn An", "Chí Linh", "Hải Dương", "Lê Thanh Nghị", "Nguyễn Trãi", "Thành Đông", "Trần Hưng Đạo", "Trần Nhân Tông", "Tân Hưng", "Việt Hòa"],
    "Đà Nẵng": ["An Hải", "Cẩm Lệ", "Hòa Cường", "Hòa Khánh", "Hải Châu", "Hải Vân", "Liên Chiểu", "Ngũ Hành Sơn", "Sơn Trà", "Thanh Khê"],
    "Huế": ["An Cựu", "Hương An", "Kim Long", "Phong Dinh", "Phong Phú", "Phong Điền", "Phú Xuân", "Thuận Hóa", "Thủy Xuân", "Vỹ Dạ"],
    "TP. Hồ Chí Minh": ["Bình Dương", "Bến Cát", "Chánh Hiệp", "Chánh Phú Hòa", "Long Nguyên", "Phú An", "Phú Lợi", "Thới Hòa", "Thủ Dầu Một", "Tây Nam"],
}

DIA_BAN_NOI_SINH = ["Hà Nội", "Hải Phòng", "Đà Nẵng", "Huế"]
DANH_SACH_DIA_BAN = [(tinh, "Phường " + phuong) for tinh, ds in DIA_BAN.items() for phuong in ds]

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Ngô", "Bùi", "Đỗ", "Phan", "Hồ"]
DEM_NAM = ["Văn", "Quang", "Đức", "Hữu", "Thành", "Minh", "Hoàng"]
DEM_NU = ["Thị", "Khánh", "Ngọc", "Thu", "Thanh", "Phương", "Hải"]
TEN_NAM = ["Minh", "Hùng", "Dũng", "Long", "Nam", "Hải", "Khang", "Đức", "Quân", "Phong", "An"]
TEN_NU = ["Linh", "Anh", "Yến", "Chi", "Hương", "Mai", "Trang", "Thảo", "Ngọc", "Hà", "An"]
NGHE_NGHIEP = ["Kỹ sư", "Nhân viên văn phòng", "Giáo viên", "Kế toán", "Công nhân", "Kinh doanh", "Thợ cơ khí", "Sinh viên"]
LY_DO = ["Học tập", "Công tác", "Làm việc thời vụ", "Thăm người thân", "Chăm sóc người thân", "Điều trị bệnh"]

NGAY_BAT_DAU = date(2013, 1, 1)
NGAY_KET_THUC = date(2025, 12, 31)


def random_date(rng, start, end):
    return start + timedelta(days=rng.randint(0, (end - start).days))


def make_event_counts(people, rng):
    if people % 400 != 0:
        raise ValueError("Số nhân khẩu phải chia hết cho 400 để bốn nhóm có tổng biến động bằng nhau.")

    n1 = people // 4
    n10 = people // 40
    n50 = people // 200
    n100 = people // 400
    n0 = people - n1 - n10 - n50 - n100

    counts = bytearray(n0)
    counts.extend([1] * n1)
    counts.extend([10] * n10)
    counts.extend([50] * n50)
    counts.extend([100] * n100)
    rng.shuffle(counts)

    return counts


def make_house_sizes(people, households, rng):
    if not 2 * households <= people <= 4 * households:
        raise ValueError("Mỗi hộ phải có từ 2 đến 4 nhân khẩu.")

    delta = people - 3 * households
    n3 = abs(delta)
    if (households - n3 - delta) % 2:
        n3 += 1

    n2 = (households - n3 - delta) // 2
    n4 = households - n2 - n3

    if min(n2, n3, n4) < 0:
        raise ValueError("Không thể chia số nhân khẩu vào số hộ đã chọn.")

    sizes = bytearray([2] * n2 + [3] * n3 + [4] * n4)
    rng.shuffle(sizes)
    return sizes


def make_home(rng, house_id):
    tinh, phuong = rng.choice(DANH_SACH_DIA_BAN)
    return {
        "so_nha_ten_duong": f"Số {house_id} đường Mẫu {house_id}",
        "phuong_xa": phuong,
        "tinh_thanh": tinh,
    }


def make_events(rng, count, joined, home, event_types, event_pos):
    events = []
    if count == 0:
        return events, event_pos

    start = max(joined, NGAY_BAT_DAU)
    total_days = (NGAY_KET_THUC - start).days + 1
    step = total_days // count
    if step < 8:
        raise ValueError("Khoảng thời gian không đủ để tạo lịch sử biến động.")

    max_offset = min(5, step - 7)
    max_duration = min(30, step - 6)

    for i in range(count):
        begin = start + timedelta(days=i * step + rng.randint(0, max_offset))
        finish = begin + timedelta(days=rng.randint(1, max_duration))

        tinh, phuong = rng.choice(DANH_SACH_DIA_BAN)
        while tinh == home["tinh_thanh"] and phuong == home["phuong_xa"]:
            tinh, phuong = rng.choice(DANH_SACH_DIA_BAN)

        loai = "TAM_TRU" if event_types[event_pos] else "TAM_VANG"
        event_pos += 1

        events.append({
            "loai_bien_dong": loai,
            "dia_chi_den": f"Số {rng.randint(1, 250)} đường Mẫu {rng.randint(1, 30)}",
            "phuong_xa": phuong,
            "tinh_thanh": tinh,
            "tu_ngay": begin.isoformat(),
            "den_ngay": finish.isoformat(),
            "ly_do": rng.choice(LY_DO),
            "trang_thai_duyet": "DA_DUYET",
        })

    return events, event_pos


def make_person(rng, person_id, event_count, home, joined, departed, gender, event_types, event_pos):
    male = gender == 0
    ho_ten = " ".join([
        rng.choice(HO),
        rng.choice(DEM_NAM if male else DEM_NU),
        rng.choice(TEN_NAM if male else TEN_NU),
    ])
    ngay_sinh = random_date(rng, date(1960, 1, 1), date(2005, 12, 31))
    events, event_pos = make_events(rng, event_count, joined, home, event_types, event_pos)

    ngay_roi_ho = None
    trang_thai = "Đang cư trú"
    if departed:
        moc = max(joined, date(2015, 1, 1))
        ngay_roi_ho = random_date(rng, moc, date(2026, 1, 1))
        if events:
            ngay_cuoi = date.fromisoformat(events[-1]["den_ngay"])
            if ngay_roi_ho < ngay_cuoi:
                ngay_roi_ho = ngay_cuoi + timedelta(days=1)
        trang_thai = "Đã chuyển đi"

    person = {
        "_id": f"01{person_id:022x}",
        "ma_nhan_khau": f"NK{person_id:08d}",
        "ho_ten": ho_ten,
        "cccd": f"999{person_id:09d}",
        "ngay_sinh": ngay_sinh.isoformat(),
        "gioi_tinh": "Nam" if male else "Nữ",
        "noi_sinh": rng.choice(DIA_BAN_NOI_SINH),
        "nguyen_quan": rng.choice(DIA_BAN_NOI_SINH),
        "dan_toc": "Kinh",
        "ton_giao": "Không",
        "nghe_nghiep": rng.choices(NGHE_NGHIEP, weights=[135, 135, 135, 135, 135, 135, 135, 55])[0],
        "sdt": f"09{person_id:08d}",
        "trang_thai": trang_thai,
        "lich_su_bien_dong": events,
    }

    return person, ngay_roi_ho, event_pos


def write_doc(file, doc, first):
    if not first:
        file.write(",\n")
    file.write(json.dumps(doc, ensure_ascii=False, separators=(",", ":")))
    return False


def generate(people, households, seed, output, overwrite):
    if output.exists() and not overwrite:
        raise FileExistsError(f"File đã tồn tại: {output}. Dùng --overwrite để ghi đè.")

    rng = random.Random(seed)
    event_counts = make_event_counts(people, rng)
    house_sizes = make_house_sizes(people, households, rng)

    genders = bytearray([0] * (people // 2) + [1] * (people - people // 2))
    rng.shuffle(genders)

    so_tam_tru = round(people * 0.500677)
    event_types = bytearray([0] * (people - so_tam_tru) + [1] * so_tam_tru)
    rng.shuffle(event_types)

    non_heads = []
    person_id = 0
    for size in house_sizes:
        non_heads.extend(range(person_id + 2, person_id + size + 1))
        person_id += size

    departed_count = round(people * SO_NGUOI_DA_ROI_HO / SO_NHAN_KHAU)
    if departed_count > len(non_heads):
        raise ValueError("Số người rời hộ vượt quá số thành viên không phải chủ hộ.")
    departed_ids = set(rng.sample(non_heads, departed_count))

    output.parent.mkdir(parents=True, exist_ok=True)
    dist = Counter()
    event_pos = 0
    person_id = 0
    event_total = 0
    left_total = 0

    with tempfile.TemporaryDirectory() as temp_dir:
        temp_dir = Path(temp_dir)
        people_path = temp_dir / "nhan_khau.json"
        houses_path = temp_dir / "ho_khau.json"

        with people_path.open("w", encoding="utf-8", newline="\n") as people_file, houses_path.open("w", encoding="utf-8", newline="\n") as houses_file:
            people_file.write("[\n")
            houses_file.write("[\n")
            first_person = True
            first_house = True

            for house_id, size in enumerate(house_sizes, 1):
                home = make_home(rng, house_id)
                ngay_cap = random_date(rng, date(2013, 1, 1), date(2015, 12, 31))
                members = []
                chu_ho = None

                for position in range(size):
                    person_id += 1
                    joined = ngay_cap + timedelta(days=rng.randint(0, 30))
                    departed = person_id in departed_ids

                    person, ngay_roi_ho, event_pos = make_person(
                        rng,
                        person_id,
                        event_counts[person_id - 1],
                        home,
                        joined,
                        departed,
                        genders[person_id - 1],
                        event_types,
                        event_pos,
                    )

                    first_person = write_doc(people_file, person, first_person)
                    dist[len(person["lich_su_bien_dong"])] += 1
                    event_total += len(person["lich_su_bien_dong"])
                    left_total += departed

                    member = {
                        "nhan_khau_id": person["_id"],
                        "ho_ten": person["ho_ten"],
                        "ngay_sinh": person["ngay_sinh"],
                        "quan_he_voi_chu_ho": "Chủ hộ" if position == 0 else "Người thân",
                        "ngay_nhap_ho": joined.isoformat(),
                        "ngay_roi_ho": ngay_roi_ho.isoformat() if ngay_roi_ho else None,
                        "trang_thai_cu_tru": "Đã rời hộ" if departed else "Đang cư trú",
                    }
                    members.append(member)

                    if position == 0:
                        chu_ho = {
                            "nhan_khau_id": person["_id"],
                            "ho_ten": person["ho_ten"],
                            "cccd": person["cccd"],
                        }

                household = {
                    "_id": f"02{house_id:022x}",
                    "ma_ho_khau": f"HK_{house_id:06d}",
                    "dia_chi": home,
                    "ngay_cap": ngay_cap.isoformat(),
                    "chu_ho": chu_ho,
                    "thanh_vien": members,
                }
                first_house = write_doc(houses_file, household, first_house)

                if house_id % 50_000 == 0:
                    print(f"Đã tạo {person_id:,} nhân khẩu / {house_id:,} hộ")

            people_file.write("\n]\n")
            houses_file.write("\n]\n")

        if person_id != people or event_total != people:
            raise ValueError("Tổng số nhân khẩu hoặc biến động không đúng.")

        for group in (1, 10, 50, 100):
            if dist[group] * group != people // 4:
                raise ValueError(f"Nhóm {group} biến động chưa cân bằng.")

        temp_output = output.with_name(output.name + ".tmp")
        try:
            with zipfile.ZipFile(temp_output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=3, allowZip64=True) as z:
                z.write(people_path, "nhan_khau.json")
                z.write(houses_path, "ho_khau.json")

            with zipfile.ZipFile(temp_output) as z:
                if z.testzip() is not None:
                    raise IOError("File ZIP tạo ra bị lỗi.")

            temp_output.replace(output)
        finally:
            if temp_output.exists():
                temp_output.unlink()

    print(f"Hoàn thành: {output.resolve()}")
    print(f"Nhân khẩu: {people:,} | Hộ khẩu: {households:,} | Biến động: {event_total:,}")
    print("Phân bố:", dict(sorted(dist.items())))
    print(f"Tạm trú: {so_tam_tru:,} | Tạm vắng: {people - so_tam_tru:,} | Đã rời hộ: {left_total:,}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--people", type=int, default=SO_NHAN_KHAU)
    parser.add_argument("--households", type=int, default=SO_HO_KHAU)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("dulieu_1m_1trieu_bien_dong.zip"))
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    generate(args.people, args.households, args.seed, args.output, args.overwrite)


if __name__ == "__main__":
    main()
