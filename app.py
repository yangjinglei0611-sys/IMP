from fastapi import FastAPI, File, UploadFile
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import random
import uvicorn

app = FastAPI(title="Factory AI Demo API")

# 挂载前端静态文件
app.mount("/portal", StaticFiles(directory="static", html=True), name="static")

# 1. 生产安全行为识别 (模拟图片检测)
@app.post("/api/safety/detect")
async def detect_safety(file: UploadFile = File(...)):
    # 模拟 YOLOv8 推理结果
    has_helmet = random.choice([True, False])
    return JSONResponse(content={
        "status": "success",
        "scenario": "安全行为识别",
        "result": {
            "safe": has_helmet,
            "message": "检测到佩戴安全帽" if has_helmet else "警告：未佩戴安全帽！",
            "confidence": round(random.uniform(0.85, 0.99), 2)
        }
    })

# 2. 视觉外观缺陷检测 (模拟零件质检)
@app.post("/api/defect/inspect")
async def inspect_defect(file: UploadFile = File(...)):
    # 模拟缺陷检测结果
    is_defective = random.choice([True, False])
    defect_types = ["划痕", "凹坑", "脏污", "缺角"]
    return JSONResponse(content={
        "status": "success",
        "scenario": "外观缺陷检测",
        "result": {
            "pass": not is_defective,
            "defect_type": random.choice(defect_types) if is_defective else "无",
            "location": [120, 150, 200, 250] if is_defective else [], # 模拟边界框坐标
            "processing_time_ms": random.randint(15, 45)
        }
    })

# 3. 设备预测性维护 (模拟时序数据分析)
@app.get("/api/predictive/status")
async def get_equipment_status(eqp_id: str = "Motor-01"):
    # 模拟 LSTM/Transformer 预测结果
    health_score = random.randint(60, 100)
    return JSONResponse(content={
        "status": "success",
        "scenario": "设备预测性维护",
        "result": {
            "equipment_id": eqp_id,
            "health_score": health_score,
            "status": "正常" if health_score > 80 else "需要关注",
            "estimated_remaining_life_days": int(health_score * 1.5),
            "anomaly_probability": round((100 - health_score) / 100, 2)
        }
    })

if __name__ == "__main__":
    print("🚀 Factory AI Demo 启动中...")
    print("👉 请在浏览器访问统一门户: http://localhost:8000/portal")
    uvicorn.run(app, host="0.0.0.0", port=8000)