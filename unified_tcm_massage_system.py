#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一中医按摩系统（诊断 + 经络三维规划 + 机器人仿真执行）

将以下能力合并为单一 HTTP 服务：
- 「上医」智能中医按摩控制器：问诊 / 体质评估、仿真或机械臂执行流程
- 「human_meridian_3d_ai」：三维经络建模与按摩程序生成

默认监听 8002。经络子系统单独运行时仍可使用 meridian_api（8003），并通过环境变量
TCM_ROBOT_API_URL 指向本统一服务以完成集成探测。
"""

from __future__ import annotations

import asyncio
import importlib
import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from typing import Any, Dict, List, Optional, Tuple

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from human_meridian_3d_ai.api.meridian_service import (
    massage_programmer,
    register_meridian_routes,
    system_integrator,
)

# user_id -> {"constitution_type": str, "confidence_score": float}
_USER_PROFILES: Dict[str, Dict[str, Any]] = {}

_EXECUTOR = ThreadPoolExecutor(max_workers=2)
_ROBOT_MODULE = None
_ROBOT_CONTROLLER = None


def _robot_mod():
    global _ROBOT_MODULE
    if _ROBOT_MODULE is None:
        _ROBOT_MODULE = importlib.import_module("机械按摩控制器")
    return _ROBOT_MODULE


def get_robot_controller():
    """延迟初始化机器人主控制器（仿真、无 Unity / 无摄像头，便于服务端部署）。"""
    global _ROBOT_CONTROLLER
    if _ROBOT_CONTROLLER is None:
        m = _robot_mod()
        _ROBOT_CONTROLLER = m.RoboticMassageController(
            mode=m.MassageMode.SIMULATION,
            vision_enabled=False,
            use_unity=False,
            detection_method=m.DetectionMethod.SIMULATION,
        )
    return _ROBOT_CONTROLLER


def target_points_from_program(program: Dict[str, Any]) -> List[str]:
    """从 MassageProgrammer 输出中提取穴位名称列表。"""
    steps = program.get("steps") or []
    names: List[str] = []
    for step in steps:
        n = step.get("acupoint") or step.get("acupoint_name")
        if n:
            names.append(n)
    if names:
        return names
    for item in program.get("acupoints") or []:
        if isinstance(item, dict) and item.get("name"):
            names.append(item["name"])
        elif isinstance(item, str):
            names.append(item)
    return names


def actions_to_plan_dict(actions) -> List[Dict[str, Any]]:
    """MassageAction -> JSON 可序列化摘要。"""
    out: List[Dict[str, Any]] = []
    for a in actions:
        out.append(
            {
                "acupoint_name": a.acupoint_name,
                "start_mm": {
                    "x": a.start_position.x,
                    "y": a.start_position.y,
                    "z": a.start_position.z,
                },
                "end_mm": {
                    "x": a.end_position.x,
                    "y": a.end_position.y,
                    "z": a.end_position.z,
                },
                "pressure_N": a.pressure_force,
                "duration_s": a.duration,
                "technique": str(a.technique),
            }
        )
    return out


class ProfileUpsert(BaseModel):
    constitution_type: str = Field(..., description="九种体质中文名称，如 气虚质")
    confidence_score: float = Field(0.85, ge=0.0, le=1.0)


class AssessAnswer(BaseModel):
    question_id: str
    selected_option: str


class AssessBody(BaseModel):
    user_id: str
    responses: List[AssessAnswer]
    height_cm: float = 170.0
    weight_kg: float = 65.0


class MassageStartBody(BaseModel):
    user_id: str
    constitution_type: str = "平和质"
    duration: int = 20
    steps: List[Dict[str, Any]] = Field(default_factory=list)
    pressure_level: str = "medium"
    fast_simulation: bool = False
    max_action_duration_s: float = 5.0


class PlanBody(BaseModel):
    constitution_type: str
    user_id: Optional[str] = None
    confidence_score: float = 0.85


@asynccontextmanager
async def _lifespan(app: FastAPI):
    system_integrator.mark_in_process_backend()
    system_integrator.set_profile_provider(lambda uid: _USER_PROFILES.get(uid))
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="统一中医按摩系统",
        version="1.0.0",
        lifespan=_lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_meridian_routes(app, include_root=False)

    @app.get("/")
    async def root():
        return {
            "message": "统一中医按摩系统（诊断 · 经络三维 · 机器人仿真）",
            "version": "1.0.0",
            "health": "/api/system/health",
            "meridian": "/api/meridian/*",
            "robot_core": "机械按摩控制器.RoboticMassageController",
        }

    @app.get("/api/system/health")
    async def health():
        return {
            "status": "ok",
            "service": "unified_tcm_massage",
            "robot_controller_ready": _ROBOT_CONTROLLER is not None,
        }

    @app.put("/api/profile/{user_id}")
    async def put_profile(user_id: str, body: ProfileUpsert):
        _USER_PROFILES[user_id] = {
            "constitution_type": body.constitution_type,
            "confidence_score": body.confidence_score,
        }
        return {"success": True, "user_id": user_id}

    @app.get("/api/profile/{user_id}")
    async def get_profile(user_id: str):
        data = _USER_PROFILES.get(user_id)
        if not data:
            data = {"constitution_type": "平和质", "confidence_score": 0.5}
        return {"constitution_info": data}

    @app.post("/api/tcms/assess")
    async def tcms_assess(body: AssessBody):
        m = _robot_mod()
        measurements = m.BodyMeasurements(height=body.height_cm, weight=body.weight_kg)
        assessor = m.ConstitutionAssessmentSystem(measurements)
        responses: List[Tuple[str, str]] = [(r.question_id, r.selected_option) for r in body.responses]
        try:
            assessment = assessor.assess_constitution(responses, customer_id=body.user_id)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"体质评估失败: {e}") from e

        _USER_PROFILES[body.user_id] = {
            "constitution_type": assessment.constitution_type.value,
            "confidence_score": assessment.confidence_score / 100.0,
        }

        return {
            "success": True,
            "user_id": body.user_id,
            "constitution_type": assessment.constitution_type.value,
            "confidence_score": assessment.confidence_score,
            "recommendations": assessment.recommendations,
        }

    @app.post("/api/tcms/plan")
    async def tcms_plan(body: PlanBody):
        """体质 -> 按摩程序 -> 机器人轨迹规划（不执行）。"""
        prog_res = massage_programmer.generate_program(
            {
                "constitution_type": body.constitution_type,
                "confidence_score": body.confidence_score,
            }
        )
        if not prog_res["success"]:
            raise HTTPException(status_code=500, detail=prog_res.get("message", "程序生成失败"))

        program = prog_res["program"]
        points = target_points_from_program(program)
        ctrl = get_robot_controller()
        seq_gen = ctrl.sequence_generator
        user_profile = {"constitution_type": body.constitution_type}
        actions = seq_gen.generate_basic_massage_sequence(
            points,
            pose=_robot_mod().MassagePose.SITTING_RELAXED,
            user_profile=user_profile,
        )

        return {
            "success": True,
            "user_id": body.user_id,
            "program": program,
            "robot_plan": actions_to_plan_dict(actions),
            "total_actions": len(actions),
        }

    @app.post("/api/massage/start")
    async def massage_start(body: MassageStartBody):
        """启动仿真按摩（阻塞执行放入线程池，避免卡住事件循环）。"""
        program: Dict[str, Any]

        if body.steps:
            program = {
                "constitution_type": body.constitution_type,
                "duration": body.duration,
                "steps": body.steps,
                "pressure_level": body.pressure_level,
            }
        else:
            gen = massage_programmer.generate_program(
                {
                    "constitution_type": body.constitution_type,
                    "confidence_score": 0.85,
                }
            )
            if not gen["success"]:
                raise HTTPException(status_code=500, detail=gen.get("message", "生成程序失败"))
            program = gen["program"]

        points = target_points_from_program(program)
        if not points:
            raise HTTPException(status_code=400, detail="按摩程序中未解析到穴位")

        ctrl = get_robot_controller()
        m = _robot_mod()
        seq_gen = ctrl.sequence_generator
        actions = seq_gen.generate_basic_massage_sequence(
            points,
            pose=m.MassagePose.SITTING_RELAXED,
            user_profile={"constitution_type": body.constitution_type},
        )

        if body.fast_simulation:
            cap = max(0.5, body.max_action_duration_s)
            for action in actions:
                action.duration = min(action.duration, cap)

        loop = asyncio.get_event_loop()

        def _run():
            return ctrl.execute_massage_sequence(
                actions,
                interactive_acupoint_verification=False,
            )

        ok = await loop.run_in_executor(_EXECUTOR, _run)
        return {
            "success": bool(ok),
            "user_id": body.user_id,
            "mode": "simulation",
            "fast_simulation": body.fast_simulation,
            "points": points,
            "actions": len(actions),
        }

    @app.post("/api/blockchain/record")
    async def blockchain_record(payload: Dict[str, Any]):
        """兼容集成层的存证回调占位（可替换为实际上链逻辑）。"""
        return {"success": True, "received": True, "detail": payload}

    @app.get("/api/health-care")
    async def health_care(category: str = "四季养生"):
        return {"data": [], "category": category}

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("TCM_UNIFIED_PORT", "8002"))
    uvicorn.run(app, host="0.0.0.0", port=port)
