import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta
import random

app = FastAPI(title="神州智造 AOI 视觉质检与良率追溯引擎 (防盗链修复版)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# 核心修复：使用绝对无防盗链限制的高清图库
# ==========================================
REAL_AOI_IMAGES = {
    # 模拟“OK”状态的图库 (高密电路板与芯片特写)
    "ok": [
        "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&q=80&w=800",
        "https://images.unsplash.com/photo-1555664424-778a1e5e1b48?auto=format&fit=crop&q=80&w=800",
        "https://images.unsplash.com/photo-1592503254549-ce1227181f56?auto=format&fit=crop&q=80&w=800"
    ],
    # 模拟包含不同类型“NG”缺陷的图库
    "ng": [
        { "url": "https://images.unsplash.com/photo-1605810230434-7631ac76ec81?auto=format&fit=crop&q=80&w=800", "defect": "元件偏移 (Misalignment)", "box": [25, 35, 15, 15] },
        { "url": "https://images.unsplash.com/photo-1551232864-3f0890e580d9?auto=format&fit=crop&q=80&w=800", "defect": "连锡短路 (Bridge)", "box": [45, 20, 10, 20] },
        { "url": "https://images.unsplash.com/photo-1611365892501-f124b80bf433?auto=format&fit=crop&q=80&w=800", "defect": "元件立碑 (Tombstone)", "box": [60, 55, 12, 12] },
        { "url": "https://images.unsplash.com/photo-1563202766-3d23bb5df6fa?auto=format&fit=crop&q=80&w=800", "defect": "异物污染 (FM)", "box": [30, 60, 18, 18] }
    ]
}

@app.get("/api/aoi/topology")
async def get_topology():
    return {
        "status": "success",
        "data": [
            {
                "id": "line_smt_01", "name": "SMT 贴片产线 (PCBA)", "type": "line",
                "stations": [
                    {"id": "aoi_pre_reflow", "name": "炉前 AOI (贴片检查)"},
                    {"id": "aoi_post_reflow", "name": "炉后 AOI (焊点检查)"}
                ]
            },
            {
                "id": "line_semi_pkg", "name": "半导体封测产线", "type": "line",
                "stations": [
                    {"id": "aoi_wafer_map", "name": "晶圆宏观缺陷检测 (Wafer AOI)"},
                    {"id": "aoi_wire_bond", "name": "打线质量 3D 检测 (Wire Bond)"}
                ]
            }
        ]
    }

@app.get("/api/aoi/dashboard/{station_id}")
async def get_aoi_dashboard(station_id: str):
    now = datetime.now()
    batch_id = f"LOT-{now.strftime('%Y%m%d')}-A03" 
    
    # 设定 15% 的概率触发 NG
    is_ng = random.random() > 0.85 
    
    current_img_url = ""
    defects = []
    
    if is_ng:
        ng_case = random.choice(REAL_AOI_IMAGES["ng"])
        current_img_url = ng_case["url"]
        defects.append({
            "type": ng_case["defect"],
            "confidence": round(random.uniform(0.92, 0.99), 2),
            "box": ng_case["box"]
        })
    else:
        current_img_url = random.choice(REAL_AOI_IMAGES["ok"])

    # 动态生成带有真实波动的良率曲线
    hours = [(now - timedelta(hours=i)).strftime("%H:00") for i in range(8, 0, -1)]
    yield_trend = []
    base_yield = random.uniform(99.5, 99.9)
    for _ in range(8):
        yield_trend.append(round(base_yield, 1))
        base_yield -= random.uniform(-0.1, 0.6) 
    yield_trend.reverse() 
    current_yield = yield_trend[-1]

    # 柏拉图数据
    pareto_data = [
        {"name": "元件偏移", "value": random.randint(100, 150)},
        {"name": "连锡短路", "value": random.randint(70, 90)},
        {"name": "元件立碑", "value": random.randint(30, 60)},
        {"name": "漏件", "value": random.randint(15, 25)},
        {"name": "极性反", "value": random.randint(5, 15)}
    ]
    pareto_data.sort(key=lambda x: x["value"], reverse=True)

    # 生成带有真实图片链接的 NG 历史追溯日志
    recent_ng_logs = []
    for i in range(5):
        ng_time = (now - timedelta(minutes=random.randint(1, 120))).strftime("%H:%M:%S")
        hist_ng_case = random.choice(REAL_AOI_IMAGES["ng"])
        recent_ng_logs.append({
            "time": ng_time,
            "batch_id": batch_id,
            "image_id": f"IMG_NG_{random.randint(10000,99999)}.jpg",
            "image_url": hist_ng_case["url"], 
            "defect_type": hist_ng_case["defect"],
            "confidence": round(random.uniform(0.85, 0.99), 2),
            "box": hist_ng_case["box"]
        })
    recent_ng_logs.sort(key=lambda x: x["time"], reverse=True)

    return {
        "station_id": station_id,
        "batch_id": batch_id,
        "timestamp": now.strftime("%H:%M:%S.%f")[:-3],
        "kpi": {
            "total_inspected": random.randint(15000, 16000),
            "current_yield": current_yield,
            "dppm": int((100 - current_yield) * 10000),
            "avg_inference_ms": round(random.uniform(25.0, 35.0), 1)
        },
        "live_inspection": {
            "result": "NG" if is_ng else "OK",
            "image_id": f"IMG_{now.strftime('%Y%m%d_%H%M%S')}_{random.randint(100,999)}.jpg",
            "image_url": current_img_url, 
            "defects": defects
        },
        "analytics": {
            "timeline": hours,
            "yield_trend": yield_trend,
            "pareto": pareto_data
        },
        "ng_history": recent_ng_logs,
        "ai_root_cause": {
            "alert_level": "CRITICAL" if current_yield < 96 else "WARNING",
            "finding": f"批次 {batch_id} 中【{pareto_data[0]['name']}】缺陷出现非典型聚集。",
            "rag_analysis": "关联 SCADA 时序库发现：SMT #2 贴片机吸嘴真空度波（< -60kPa）与元件偏移缺陷呈显著强正相关。",
            "action": "初步判定为贴片机吸嘴磨损导致。已派发调机工单至现场主管。"
        }
    }

if __name__ == "__main__":
    print("🚀 AOI 融合追溯引擎启动！端口: 8002")
    uvicorn.run(app, host="0.0.0.0", port=8002)