"""Audit saved Week 3 CloudWatch data; never calls AWS or treats missing points as zeros."""
import argparse
import csv
import html
import json
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path

VN = timezone(timedelta(hours=7))

def stamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)

def local(value):
    return value.astimezone(VN).strftime("%d/%m %H:%M")

def align(metrics):
    series = {name: {stamp(x["Timestamp"]): x for x in points}
              for name, points in metrics.items()}
    times = sorted(set().union(*(set(x) for x in series.values())))
    rows = []
    for t in times:
        inv = series.get("Invocations", {}).get(t, {}).get("Sum")
        err = series.get("Errors", {}).get(t, {}).get("Sum")
        dur = series.get("Duration", {}).get(t, {})
        if err is not None and err > 0 and inv is None:
            status = "ERROR_WITHOUT_INVOCATION_POINT"
        elif err is not None and inv is not None and err > inv:
            status = "ERROR_EXCEEDS_INVOCATION"
        elif inv is None or err is None:
            status = "MISSING_POINT"
        else:
            status = "COMPARABLE"
        rows.append({"utc": t.isoformat(), "vn": local(t), "invocations": inv,
                     "errors": err, "duration_samples": dur.get("SampleCount"),
                     "duration_average_ms": dur.get("Average"), "status": status})
    return rows

def summary(rows):
    inv = sum(r["invocations"] for r in rows if r["invocations"] is not None)
    err = sum(r["errors"] for r in rows if r["errors"] is not None)
    positive = [r for r in rows if (r["errors"] or 0) > 0]
    return {"invocations": inv, "errors": err,
            "invocation_points": sum(r["invocations"] is not None for r in rows),
            "error_points": sum(r["errors"] is not None for r in rows),
            "duration_samples": sum(r["duration_samples"] or 0 for r in rows),
            "positive_error_points": len(positive),
            "positive_errors_without_invocation": sum(r["status"] == "ERROR_WITHOUT_INVOCATION_POINT" for r in rows),
            "errors_exceed_invocations": sum(r["status"] == "ERROR_EXCEEDS_INVOCATION" for r in rows),
            "first_positive_error_vn": positive[0]["vn"] if positive else None,
            "last_positive_error_vn": positive[-1]["vn"] if positive else None}

def chart(all_rows, sums, begin, end):
    lo, hi = stamp(begin), stamp(end)
    def fmt(v): return "—" if v is None else str(int(v) if isinstance(v, float) and v.is_integer() else v)
    sections = []
    for name, rows in all_rows.items():
        s = sums[name]
        maxv = max(1, *(r[k] or 0 for r in rows for k in ("invocations", "errors")))
        dots = []
        for r in rows:
            x = 100 * (stamp(r["utc"]) - lo).total_seconds() / (hi - lo).total_seconds()
            # Adjacent points are deliberately not interpolated. Missing data has no dot.
            for k, color, shift in (("invocations", "inv", -0.10), ("errors", "err", 0.10)):
                v = r[k]
                if v is not None:
                    y = 100 - 100 * v / maxv
                    dots.append(f'<i class="{color}" style="left:{max(0,min(100,x+shift)):.3f}%;top:{y:.3f}%" title="{html.escape(r["vn"])} {k}: {v}"></i>')
        sections.append(f'<section><h2>{name}</h2><p>Invocations: <b>{fmt(s["invocations"])}</b> · Errors: <b>{fmt(s["errors"])}</b> · Error dương thiếu điểm Invocations: <b>{s["positive_errors_without_invocation"]}</b></p><div class="graph"><span class="ymax">{fmt(maxv)}</span><span class="yzero">0</span>{"".join(dots)}</div><div class="axis"><span>{local(lo)}</span><span>{local(lo+(hi-lo)/2)}</span><span>{local(hi)}</span></div></section>')
    note = ""
    if (begin.startswith("2026-12-19T14:22:11") and end.startswith("2026-12-20T14:22:11")
            and sums["Inventory"]["errors"] == 268 and sums["Cost"]["errors"] == 3):
        note = (
            '<p class="note"><strong>Đối chiếu ngày 27/12/2026.</strong> '
            'CloudTrail ghi nhận SCP chặn quyền <code>kms:Decrypt</code> trong các phút có lỗi '
            'của Inventory (268) và Cost (3). Inventory đã phục hồi. Cost tạo snapshot khớp API '
            'qua lịch thử lúc 19:28 ngày 27/12. Chưa xác nhận lượt 08:30 thành công. '
            'Các mốc trên biểu đồ là đầu khoảng 5 phút.</p>'
        )
    return """<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Đối chiếu CloudWatch tuần 3</title><style>
    *{box-sizing:border-box}body{margin:0;background:#F8F7FC;color:#302840;font:16px system-ui,sans-serif}main{max-width:1050px;padding:28px;margin:auto}h1,h2{color:#7954B3}section{background:white;border:1px solid #B9A5DF;border-radius:12px;margin:18px 0;padding:20px 35px}p{line-height:1.5}.graph{position:relative;margin:24px 0 8px 20px;height:115px;border-left:1px solid #B9A5DF;border-bottom:1px solid #B9A5DF;background:repeating-linear-gradient(to top,transparent 0 24%,#E9E4F5 24% 25%)}i{position:absolute;width:5px;height:5px;border-radius:50%;transform:translate(-50%,-50%)}.inv{background:#7954B3}.err{background:#C45868}.legend{display:flex;gap:20px}.legend b{font-size:20px}.axis{display:flex;justify-content:space-between;margin-left:20px;font-size:13px}.ymax,.yzero{position:absolute;right:100%;margin-right:8px;font-size:12px}.ymax{top:0}.yzero{bottom:0}.note{background:#E9E4F5;padding:15px;border-radius:8px}
    </style><main><h1>Đối chiếu chỉ số CloudWatch</h1><p>Biểu đồ dẫn xuất từ JSON AWS đã thu ngày 20/12/2026, không phải ảnh console hay phép đo mới. Mốc giờ UTC+7, chu kỳ 5 phút.</p>""" + note + """<div class="legend"><span><b style="color:#7954B3">●</b> Invocations</span><span><b style="color:#C45868">●</b> Errors</span></div>""" + "".join(sections) + """<p class="note">Chỉ hiện các điểm thực tế có trong JSON; khoảng trống không được hiểu là 0. Mỗi biểu đồ có thang riêng. Không tính tỷ lệ lỗi khi dữ liệu không nhất quán. Xem CSV để đối chiếu từng mốc.</p></main></html>"""

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--output-dir", type=Path, required=True)
    args = p.parse_args()
    monitor = json.loads(args.input.read_text(encoding="utf-8"))["monitoring"]
    all_rows = {name: align(metrics) for name, metrics in monitor["metrics"].items()}
    sums = {name: summary(rows) for name, rows in all_rows.items()}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with (args.output_dir / "cloudwatch-aligned.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["function", *next(iter(all_rows.values()))[0].keys()])
        writer.writeheader()
        for name, rows in all_rows.items():
            writer.writerows({"function": name, **row} for row in rows)
    report = {"source": args.input.name, "fromUtc": monitor["fromUtc"], "toUtc": monitor["toUtc"],
              "periodSeconds": monitor["periodSeconds"], "summary": sums,
              "handledInventoryIssues": monitor.get("handledInventoryIssues"),
              "costErrorCodes": monitor.get("costErrorCodes")}
    (args.output_dir / "cloudwatch-audit.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    (args.output_dir / "cloudwatch-chart.html").write_text(chart(all_rows,sums,monitor["fromUtc"],monitor["toUtc"]),encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
