from flask import Flask, render_template, request

app = Flask(__name__)

# Dữ liệu mẫu (có thể thay thế bằng truy vấn từ SQL Server / SQLite)
DANH_SACH_TAI_LIEU = [
    {
        "id": 1,
        "tieu_de": "Đề thi thử THPT Quốc Gia môn Toán - Trường THPT Chuyên Quốc Học Huế",
        "mon_hoc": "Toán",
        "cap_hoc": "THPT",
        "loai": "Đề thi",
        "gia_su": "Nguyễn Văn An (ĐH Sư phạm Huế)",
        "ngay_dang": "2026-11-20",
        "link_tai": "#"
    },
    {
        "id": 2,
        "tieu_de": "Tổng hợp ngữ pháp & bài tập Tiếng Anh lớp 9 ôn thi vào 10",
        "mon_hoc": "Tiếng Anh",
        "cap_hoc": "THCS",
        "loai": "Bài tập",
        "gia_su": "Trần Thị Bình (ĐH Ngoại ngữ Huế)",
        "ngay_dang": "2026-11-22",
        "link_tai": "#"
    },
    {
        "id": 3,
        "tieu_de": "Sổ tay công thức Vật Lý 12 - Chương Dao động cơ",
        "mon_hoc": "Vật Lý",
        "cap_hoc": "THPT",
        "loai": "Tài liệu lý thuyết",
        "gia_su": "Lê Hoàng Nam (ĐH Khoa học Huế)",
        "ngay_dang": "2026-11-25",
        "link_tai": "#"
    },
    {
        "id": 4,
        "tieu_de": "Bài tập rèn luyện tư duy Toán lớp 5 nâng cao",
        "mon_hoc": "Toán",
        "cap_hoc": "Tiểu học",
        "loai": "Bài tập",
        "gia_su": "Phạm Minh Thư (ĐH Sư phạm Huế)",
        "ngay_dang": "2026-11-28",
        "link_tai": "#"
    }
]

@app.route('/tai-lieu', methods=['GET'])
def trang_tai_lieu():
    # Lấy tham số từ bộ lọc trên URL
    tu_khoa = request.args.get('q', '').strip().lower()
    mon_hoc = request.args.get('mon_hoc', '')
    cap_hoc = request.args.get('cap_hoc', '')
    loai = request.args.get('loai', '')

    ket_qua = []
    for tl in DANH_SACH_TAI_LIEU:
        # Kiểm tra điều kiện lọc
        if tu_khoa and (tu_khoa not in tl['tieu_de'].lower() and tu_khoa not in tl['gia_su'].lower()):
            continue
        if mon_hoc and tl['mon_hoc'] != mon_hoc:
            continue
        if cap_hoc and tl['cap_hoc'] != cap_hoc:
            continue
        if loai and tl['loai'] != loai:
            continue
        ket_qua.append(tl)

    return render_template(
        'tai_lieu.html',
        tai_lieu_list=ket_qua,
        tu_khoa=request.args.get('q', ''),
        mon_hoc_chon=mon_hoc,
        cap_hoc_chon=cap_hoc,
        loai_chon=loai
    )

if __name__ == '__main__':
    app.run(debug=True)
#hoàn thành 
