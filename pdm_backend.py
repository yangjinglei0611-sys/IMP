import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta
import random
import math

app = FastAPI(title="神州智造 PdM 智能维保引擎 (含可解释AI与RAG)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/pdm/topology")
async def get_topology():
    return {
        "status": "success",
        "data": [
            {
                "id": "line_smt_01", "name": "SMT 贴片主产线", "type": "line",
                "equipments": [
                    {
                        "id": "eqp_mounter_01", "name": "高速贴片机 #1", "type": "equipment",
                        "components": [
                            {"id": "comp_bearing_main", "name": "贴片头主轴承 (核心)"},
                            {"id": "comp_motor_x", "name": "X轴直线悬浮电机"}
                        ]
                    }
                ]
            },
            {
                "id": "line_cnc_01", "name": "精密机加车间", "type": "line",
                "equipments": [
                    {
                        "id": "eqp_cnc_5axis", "name": "五轴加工中心", "type": "equipment",
                        "components": [
                            {"id": "comp_spindle_bearing", "name": "电主轴前轴承"},
                            {"id": "comp_tool_magazine", "name": "刀库伺服马达"}
                        ]
                    }
                ]
            }
        ]
    }

@app.get("/api/pdm/urgent_tasks")
async def get_urgent_tasks():
    return {
        "status": "success",
        "data": [
            {"id": "comp_bearing_main", "name": "贴片头主轴承", "location": "SMT 贴片主产线 > 高速贴片机 #1", "rul_days": 3, "urgency": "CRITICAL"},
            {"id": "comp_spindle_bearing", "name": "电主轴前轴承", "location": "精密机加车间 > 五轴加工中心", "rul_days": 6, "urgency": "WARNING"}
        ]
    }

@app.get("/api/pdm/data/{component_id}")
async def get_component_data(component_id: str):
    today = datetime.now()
    is_urgent = component_id in ["comp_bearing_main", "comp_spindle_bearing"]
    
    # --- 1. 时域与频域 (FFT) 数据生成 ---
    amplitude = random.uniform(3.5, 5.0) if is_urgent else random.uniform(0.5, 1.2)
    # 时域波形
    real_time_wave = [round(math.sin(i * 0.8) * amplitude + random.uniform(-0.2, 0.2), 3) for i in range(30)]
    
    # 频域 FFT (0-500Hz)
    fft_hz = list(range(0, 501, 10))
    fft_wave = []
    for hz in fft_hz:
        # 如果是高危故障，在 160Hz(BPFI) 和 320Hz(二倍频) 制造巨大尖峰
        if is_urgent and (150 <= hz <= 170):
            fft_wave.append(round(random.uniform(8.0, 12.0), 2))
        elif is_urgent and (310 <= hz <= 330):
            fft_wave.append(round(random.uniform(4.0, 7.0), 2))
        else:
            fft_wave.append(round(random.uniform(0.1, 0.8), 2)) # 正常底噪

    # --- 2. 预测衰退数据 ---
    history_dates = [(today - timedelta(days=i)).strftime("%m-%d") for i in range(30, 0, -1)]
    history_scores = []
    h = 100.0
    drop_rate = random.uniform(1.0, 1.8) if is_urgent else random.uniform(0.1, 0.4)
    for _ in range(30):
        h -= drop_rate
        history_scores.append(round(h, 1))
    
    future_dates = [(today + timedelta(days=i)).strftime("%m-%d") for i in range(1, 16)]
    prediction_scores = []
    pred_h = history_scores[-1]
    for _ in range(15):
        pred_h -= (drop_rate * 1.5)
        prediction_scores.append(round(max(0, pred_h), 1))
        
    rul_days = sum(1 for score in prediction_scores if score > 40)
    optimal_date = (today + timedelta(days=max(1, rul_days - 2))).strftime("%Y-%m-%d")

    # --- 3. RAG 智能体生成的维修方案与备件信息 ---
    rag_sop = []
    if is_urgent:
        rag_sop = [
            "【第1步】执行设备 LOTO (锁定/挂牌) 断电程序，切断主轴电机伺服电源。",
            "【第2步】使用专用拉拔器拆卸前端盖，提取受损的主轴承 (警告：注意保护定子线圈)。",
            "【第3步】清理轴承座，使用加热器将新轴承 (NSK 7014C) 加热至 80°C 后进行热装配。",
            "【第4步】重新上电并执行无负载试运行 30 分钟，观察振动基线是否恢复 1.0g 以下。"
        ]
        parts = "NSK 7014C 高速角接触球轴承 (ERP库存: 2件 | 库位: A区-12架)"
    else:
        rag_sop = ["【常规】打开轴承端盖油脂注入孔。", "【常规】使用黄油枪补充 15g 锂基润滑脂 (SKF LGHP 2)。"]
        parts = "SKF LGHP 2 高温润滑脂 (ERP库存: 15桶 | 库位: C区-05架)"

    return {
        "component_id": component_id,
        "current_status": {
            "health_score": round(history_scores[-1], 1),
            "rul_days": rul_days,
            "vibration_rms": round(amplitude * 0.707, 2),
            "temperature": round(random.uniform(65, 75) if is_urgent else random.uniform(40, 50), 1)
        },
        "real_time": {
            "vibration_wave": real_time_wave,
            "fft_hz": fft_hz,
            "fft_wave": fft_wave
        },
        "prediction": {
            "history_dates": history_dates, "history_scores": history_scores,
            "future_dates": future_dates, "prediction_scores": prediction_scores,
            "threshold": 40
        },
        "maintenance": {
            "action": "紧急更换核心轴承组件" if is_urgent else "常规补充润滑脂",
            "optimal_date": optimal_date,
            "cause": "特征频率 (162Hz BPFI) 能量异常跃升，置信度 98%，确诊内圈疲劳剥落。" if is_urgent else "运转平稳，维持现状。"
        },
        "rag_assistant": {
            "sop_steps": rag_sop,
            "required_parts": parts,
            "roi_savings": "¥ 145,000 (避免非计划停机 12 小时)" if is_urgent else "--"
        }
    }

if __name__ == "__main__":
    print("🚀 PdM 引擎 (含 FFT & RAG) 启动！")
    uvicorn.run(app, host="0.0.0.0", port=8001)