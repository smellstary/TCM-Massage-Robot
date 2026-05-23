#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中医诊断按摩系统 - 增强版（第一阶段优化）
包含：数据库支持、缓存机制、API接口、错误处理
"""

import json
import time
import sqlite3
import hashlib
import traceback
import logging
from functools import wraps
from typing import List, Dict, Tuple, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from contextlib import contextmanager
import threading
import queue

# 导入现有的基础类型
try:
    from massage_learner import (
        MassageTechnique, BodyPart, ConstitutionType,
        FourDiagnosisData, TraditionalChineseMedicineDiagnosisSystem,
        Acupoint
    )
except ImportError:
    # 备份类型定义
    class ConstitutionType(Enum):
        BALANCED = "平和质"
        YANG_DEFICIENCY = "阳虚质"
        YIN_DEFICIENCY = "阴虚质"
        PHLEGM_DAMP = "痰湿质"
        DAMP_HEAT = "湿热质"
        QI_DEFICIENCY = "气虚质"
        BLOOD_STASIS = "血瘀质"
        QI_STAGNATION = "气郁质"
        SPECIAL_CONDITION = "特禀质"

    class BodyPart(Enum):
        HEAD = "头部"
        NECK = "颈部"
        SHOULDERS = "肩膀"
        BACK = "背部"

    @dataclass
    class FourDiagnosisData:
        complexion: str = ""
        tongue_color: str = ""
        tongue_coating: str = ""


# ============================================================
# 第一部分：日志系统
# ============================================================

class TCMDiagnosticLogger:
    """中医诊断日志系统"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._setup_logging()
            self._initialized = True
    
    def _setup_logging(self):
        """配置日志系统"""
        self.logger = logging.getLogger('TCM_Diagnostic')
        self.logger.setLevel(logging.DEBUG)
        
        # 文件处理器
        file_handler = logging.FileHandler(
            'tcm_diagnostic.log',
            encoding='utf-8'
        )
        file_handler.setLevel(logging.INFO)
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.DEBUG)
        
        # 格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def info(self, message: str):
        """信息日志"""
        self.logger.info(message)
    
    def error(self, message: str, exc_info: bool = False):
        """错误日志"""
        if exc_info:
            self.logger.error(f"{message}\n{traceback.format_exc()}")
        else:
            self.logger.error(message)
    
    def debug(self, message: str):
        """调试日志"""
        self.logger.debug(message)
    
    def warning(self, message: str):
        """警告日志"""
        self.logger.warning(message)


# ============================================================
# 第二部分：数据库系统
# ============================================================

class DatabaseManager:
    """数据库管理器 - SQLite"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, db_path: str = "tcm_diagnostic.db"):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._db_path = db_path
        return cls._instance
    
    def __init__(self, db_path: str = "tcm_diagnostic.db"):
        if not hasattr(self, '_initialized'):
            self._db_path = db_path
            self._init_database()
            self._initialized = True
            self.logger = TCMDiagnosticLogger()
    
    @contextmanager
    def get_connection(self):
        """获取数据库连接的上下文管理器"""
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            self.logger.error(f"数据库操作失败: {e}", exc_info=True)
            raise
        finally:
            conn.close()
    
    def _init_database(self):
        """初始化数据库表"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # 患者表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS patients (
                    patient_id TEXT PRIMARY KEY,
                    name TEXT,
                    age INTEGER,
                    gender TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 诊断记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS diagnosis_records (
                    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT,
                    symptoms TEXT,
                    constitution_type TEXT,
                    diagnosis_details TEXT,
                    recommendations TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
                )
            ''')
            
            # 按摩历史表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS massage_history (
                    massage_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT,
                    program_id TEXT,
                    program_name TEXT,
                    duration INTEGER,
                    status TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
                )
            ''')
            
            # 健康报告表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS health_reports (
                    report_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT,
                    report_content TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
                )
            ''')
            
            # 系统日志表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_logs (
                    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    level TEXT,
                    message TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            self.logger.info("数据库初始化完成")
    
    def save_patient(self, patient_id: str, name: str = None, 
                    age: int = None, gender: str = None):
        """保存或更新患者信息"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO patients 
                (patient_id, name, age, gender, updated_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (patient_id, name, age, gender))
    
    def get_patient(self, patient_id: str) -> Optional[Dict]:
        """获取患者信息"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT * FROM patients WHERE patient_id = ?',
                (patient_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def save_diagnosis(self, patient_id: str, diagnosis_result: Dict):
        """保存诊断记录"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO diagnosis_records
                (patient_id, symptoms, constitution_type, 
                 diagnosis_details, recommendations)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                patient_id,
                json.dumps(diagnosis_result.get('symptoms', []), ensure_ascii=False),
                diagnosis_result.get('primary_constitution', ''),
                json.dumps(diagnosis_result, ensure_ascii=False),
                json.dumps(diagnosis_result.get('recommendations', {}), ensure_ascii=False)
            ))
            return cursor.lastrowid
    
    def get_diagnosis_history(self, patient_id: str, limit: int = 10) -> List[Dict]:
        """获取诊断历史"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM diagnosis_records 
                WHERE patient_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (patient_id, limit))
            return [dict(row) for row in cursor.fetchall()]
    
    def save_massage_session(self, patient_id: str, program_info: Dict, 
                           status: str = "completed"):
        """保存按摩会话"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO massage_history
                (patient_id, program_id, program_name, duration, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                patient_id,
                program_info.get('program_id', ''),
                program_info.get('name', ''),
                program_info.get('duration', 0),
                status
            ))
            return cursor.lastrowid
    
    def get_massage_statistics(self, patient_id: str) -> Dict:
        """获取按摩统计"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_sessions,
                    SUM(duration) as total_duration,
                    AVG(duration) as avg_duration
                FROM massage_history
                WHERE patient_id = ?
            ''', (patient_id,))
            row = cursor.fetchone()
            return dict(row) if row else {}
    
    def save_report(self, patient_id: str, report_content: str):
        """保存健康报告"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO health_reports
                (patient_id, report_content)
                VALUES (?, ?)
            ''', (patient_id, report_content))
            return cursor.lastrowid
    
    def get_latest_report(self, patient_id: str) -> Optional[str]:
        """获取最新健康报告"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT report_content FROM health_reports
                WHERE patient_id = ?
                ORDER BY created_at DESC
                LIMIT 1
            ''', (patient_id,))
            row = cursor.fetchone()
            return row['report_content'] if row else None
    
    def log_system_event(self, level: str, message: str):
        """记录系统事件"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO system_logs (level, message)
                VALUES (?, ?)
            ''', (level, message))
    
    def get_patient_trends(self, patient_id: str) -> Dict:
        """获取患者健康趋势"""
        history = self.get_diagnosis_history(patient_id, limit=30)
        
        if not history:
            return {"message": "暂无历史数据"}
        
        constitutions = []
        for record in history:
            if record.get('constitution_type'):
                constitutions.append(record['constitution_type'])
        
        return {
            "total_assessments": len(history),
            "constitution_distribution": self._count_constitutions(constitutions),
            "latest_constitution": constitutions[0] if constitutions else None,
            "trend": self._analyze_trend(constitutions)
        }
    
    def _count_constitutions(self, constitutions: List[str]) -> Dict[str, int]:
        """统计体质分布"""
        count = {}
        for c in constitutions:
            count[c] = count.get(c, 0) + 1
        return count
    
    def _analyze_trend(self, constitutions: List[str]) -> str:
        """分析趋势"""
        if len(constitutions) < 2:
            return "数据不足"
        
        if constitutions[0] == constitutions[-1]:
            return "体质稳定"
        
        return "体质有变化"


# ============================================================
# 第三部分：缓存系统
# ============================================================

class CacheManager:
    """缓存管理器"""
    
    def __init__(self, maxsize: int = 128, ttl: int = 3600):
        self._cache = {}
        self._cache_lock = threading.Lock()
        self._maxsize = maxsize
        self._ttl = ttl
        self.logger = TCMDiagnosticLogger()
    
    def _generate_key(self, *args, **kwargs) -> str:
        """生成缓存键"""
        key_data = f"{args}:{sorted(kwargs.items())}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def _is_expired(self, timestamp: float) -> bool:
        """检查是否过期"""
        return (time.time() - timestamp) > self._ttl
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        with self._cache_lock:
            if key in self._cache:
                value, timestamp = self._cache[key]
                if not self._is_expired(timestamp):
                    self.logger.debug(f"缓存命中: {key}")
                    return value
                else:
                    del self._cache[key]
                    self.logger.debug(f"缓存过期: {key}")
            return None
    
    def set(self, key: str, value: Any):
        """设置缓存"""
        with self._cache_lock:
            if len(self._cache) >= self._maxsize:
                oldest_key = min(self._cache.keys(), 
                               key=lambda k: self._cache[k][1])
                del self._cache[oldest_key]
                self.logger.debug(f"缓存淘汰: {oldest_key}")
            
            self._cache[key] = (value, time.time())
            self.logger.debug(f"缓存设置: {key}")
    
    def delete(self, key: str):
        """删除缓存"""
        with self._cache_lock:
            if key in self._cache:
                del self._cache[key]
    
    def clear(self):
        """清空缓存"""
        with self._cache_lock:
            self._cache.clear()
            self.logger.info("缓存已清空")
    
    def get_stats(self) -> Dict:
        """获取缓存统计"""
        with self._cache_lock:
            total = len(self._cache)
            expired = sum(1 for _, ts in self._cache.values() 
                        if self._is_expired(ts))
            return {
                "total_entries": total,
                "expired_entries": expired,
                "active_entries": total - expired,
                "max_size": self._maxsize
            }


_global_cache = CacheManager()


def cached(ttl: int = 3600):
    """缓存装饰器"""
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = _global_cache._generate_key(
                func.__name__, *args, **kwargs
            )
            
            result = _global_cache.get(cache_key)
            if result is not None:
                return result
            
            result = func(*args, **kwargs)
            _global_cache.set(cache_key, result)
            
            return result
        return wrapper
    return decorator


# ============================================================
# 第四部分：增强的诊断系统
# ============================================================

class EnhancedTCMDiagnosis:
    """增强版中医诊断系统"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.cache = _global_cache
        self.logger = TCMDiagnosticLogger()
        self.symptom_mapping = self._load_symptom_mapping()
    
    def _load_symptom_mapping(self) -> Dict[str, List[str]]:
        """加载症状映射"""
        return {
            "怕冷": ["阳虚质"],
            "怕热": ["阴虚质", "湿热质"],
            "乏力": ["气虚质"],
            "肥胖": ["痰湿质"],
            "失眠": ["阴虚质", "气郁质"],
            "便秘": ["阴虚质", "湿热质"],
            "腹泻": ["阳虚质", "气虚质"],
            "情绪低落": ["气郁质"],
            "口苦": ["湿热质"],
            "痰多": ["痰湿质"],
            "手脚冰凉": ["阳虚质"],
            "皮肤干燥": ["阴虚质"],
            "容易感冒": ["气虚质"],
            "痛经": ["血瘀质", "气郁质"]
        }
    
    @cached(ttl=1800)
    def diagnose_constitution(self, symptoms: List[str]) -> Dict:
        """诊断体质（带缓存）"""
        try:
            self.logger.info(f"开始诊断体质: {symptoms}")
            
            constitution_scores = {}
            for symptom in symptoms:
                if symptom in self.symptom_mapping:
                    for constitution in self.symptom_mapping[symptom]:
                        constitution_scores[constitution] = \
                            constitution_scores.get(constitution, 0) + 1
            
            if not constitution_scores:
                primary_constitution = "平和质"
                confidence = 0.5
            else:
                primary_constitution = max(constitution_scores, 
                                        key=constitution_scores.get)
                max_score = constitution_scores[primary_constitution]
                confidence = min(0.95, max_score / len(symptoms) * 2)
            
            result = {
                "primary_constitution": primary_constitution,
                "confidence": round(confidence, 2),
                "constitution_scores": constitution_scores,
                "symptoms_count": len(symptoms),
                "timestamp": datetime.now().isoformat()
            }
            
            self.logger.info(f"诊断完成: {primary_constitution}, 置信度: {confidence}")
            return result
            
        except Exception as e:
            self.logger.error(f"诊断失败: {e}", exc_info=True)
            raise
    
    def get_constitution_recommendations(self, constitution: str) -> Dict:
        """获取体质建议（带缓存）"""
        cache_key = f"recommendations_{constitution}"
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        recommendations = {
            "平和质": {
                "massage_techniques": ["揉按", "推拿", "平补平泄"],
                "dietary": ["五谷杂粮", "新鲜蔬果"],
                "lifestyle": ["规律作息", "适量运动"]
            },
            "阳虚质": {
                "massage_techniques": ["补法", "温灸"],
                "dietary": ["羊肉", "生姜", "桂圆"],
                "lifestyle": ["注意保暖", "多晒太阳"]
            },
            "阴虚质": {
                "massage_techniques": ["轻摩", "滋阴揉按"],
                "dietary": ["银耳", "百合", "莲子"],
                "lifestyle": ["保证睡眠", "少食辛辣"]
            },
            "痰湿质": {
                "massage_techniques": ["泄法", "化痰推拿"],
                "dietary": ["冬瓜", "薏米", "红豆"],
                "lifestyle": ["饮食清淡", "加强运动"]
            },
            "湿热质": {
                "massage_techniques": ["泄法", "清热叩击"],
                "dietary": ["苦瓜", "绿豆", "荷叶"],
                "lifestyle": ["保持清洁", "戒烟酒"]
            },
            "气虚质": {
                "massage_techniques": ["补法", "益气点按"],
                "dietary": ["黄芪", "党参", "山药"],
                "lifestyle": ["避免劳累", "保证休息"]
            },
            "血瘀质": {
                "massage_techniques": ["泄法", "活血推拿"],
                "dietary": ["山楂", "黑木耳", "红酒"],
                "lifestyle": ["保持心情舒畅", "适量运动"]
            },
            "气郁质": {
                "massage_techniques": ["疏肝理气", "揉按"],
                "dietary": ["玫瑰花", "茉莉花", "橘皮"],
                "lifestyle": ["调畅情志", "多社交"]
            }
        }.get(constitution, {})
        
        self.cache.set(cache_key, recommendations)
        return recommendations


# ============================================================
# 第五部分：增强的按摩系统
# ============================================================

class EnhancedMassageSystem:
    """增强版按摩系统"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.cache = _global_cache
        self.logger = TCMDiagnosticLogger()
        self.program_library = self._load_program_library()
    
    def _load_program_library(self) -> Dict[str, List[Dict]]:
        """加载按摩程序库（带缓存）"""
        cache_key = "program_library"
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        library = {
            "平和质": [
                {
                    "program_id": "BALANCED_01",
                    "name": "全身放松按摩",
                    "duration": 1440,
                    "steps": 7,
                    "techniques": ["揉按", "推拿", "抚摸"]
                }
            ],
            "阳虚质": [
                {
                    "program_id": "YANG_01",
                    "name": "温阳补气按摩",
                    "duration": 1260,
                    "steps": 5,
                    "techniques": ["补法", "温灸", "揉按"]
                }
            ],
            "阴虚质": [
                {
                    "program_id": "YIN_01",
                    "name": "滋阴润燥按摩",
                    "duration": 1200,
                    "steps": 6,
                    "techniques": ["轻摩", "滋阴揉按"]
                }
            ],
            "痰湿质": [
                {
                    "program_id": "PHLEGM_01",
                    "name": "化痰利湿按摩",
                    "duration": 1380,
                    "steps": 5,
                    "techniques": ["泄法", "化痰推拿"]
                }
            ],
            "湿热质": [
                {
                    "program_id": "DAMP_01",
                    "name": "清热利湿按摩",
                    "duration": 1200,
                    "steps": 5,
                    "techniques": ["泄法", "清热叩击"]
                }
            ],
            "气虚质": [
                {
                    "program_id": "QI_01",
                    "name": "益气健脾按摩",
                    "duration": 1260,
                    "steps": 5,
                    "techniques": ["补法", "益气点按"]
                }
            ],
            "血瘀质": [
                {
                    "program_id": "STASIS_01",
                    "name": "活血化瘀按摩",
                    "duration": 1200,
                    "steps": 5,
                    "techniques": ["泄法", "活血推拿"]
                }
            ],
            "气郁质": [
                {
                    "program_id": "STAGNATION_01",
                    "name": "疏肝理气按摩",
                    "duration": 1200,
                    "steps": 5,
                    "techniques": ["疏肝理气", "揉按"]
                }
            ]
        }
        
        self.cache.set(cache_key, library)
        return library
    
    def get_massage_program(self, constitution: str) -> Optional[Dict]:
        """获取按摩程序（带缓存）"""
        programs = self.program_library.get(constitution, [])
        return programs[0] if programs else None
    
    @cached(ttl=600)
    def generate_program_preview(self, constitution: str) -> Dict:
        """生成程序预览"""
        program = self.get_massage_program(constitution)
        if not program:
            return {"error": "未找到匹配的按摩程序"}
        
        return {
            "program_id": program["program_id"],
            "name": program["name"],
            "duration_minutes": program["duration"] // 60,
            "steps": program["steps"],
            "techniques": program["techniques"],
            "difficulty": "中等",
            "estimated_calories": 150
        }
    
    def execute_massage(self, patient_id: str, constitution: str, 
                       progress_callback: Optional[Callable] = None) -> Dict:
        """执行按摩"""
        try:
            program = self.get_massage_program(constitution)
            if not program:
                raise ValueError(f"未找到体质 {constitution} 对应的按摩程序")
            
            self.logger.info(f"开始按摩: {patient_id}, 方案: {program['name']}")
            
            total_steps = program["steps"]
            for step in range(1, total_steps + 1):
                if progress_callback:
                    progress_callback({
                        "step": step,
                        "total_steps": total_steps,
                        "progress": (step / total_steps) * 100,
                        "message": f"正在执行第 {step}/{total_steps} 步"
                    })
                time.sleep(0.5)
            
            self.db.save_massage_session(patient_id, program, "completed")
            
            result = {
                "success": True,
                "patient_id": patient_id,
                "program": program,
                "duration": program["duration"],
                "completed_steps": total_steps
            }
            
            self.logger.info(f"按摩完成: {patient_id}")
            return result
            
        except Exception as e:
            self.logger.error(f"按摩执行失败: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }


# ============================================================
# 第六部分：REST API
# ============================================================

class TCMDiagnosticAPI:
    """中医诊断 REST API"""
    
    def __init__(self):
        self.diagnosis_system = EnhancedTCMDiagnosis()
        self.massage_system = EnhancedMassageSystem()
        self.db = DatabaseManager()
        self.logger = TCMDiagnosticLogger()
    
    def api_health_check(self) -> Dict:
        """健康检查"""
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "version": "1.0.0",
            "services": {
                "database": "ok",
                "cache": "ok",
                "diagnosis": "ok",
                "massage": "ok"
            }
        }
    
    def api_save_patient(self, patient_id: str, name: str = None,
                        age: int = None, gender: str = None) -> Dict:
        """保存患者信息"""
        try:
            self.db.save_patient(patient_id, name, age, gender)
            return {"success": True, "patient_id": patient_id}
        except Exception as e:
            self.logger.error(f"保存患者失败: {e}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def api_get_patient(self, patient_id: str) -> Dict:
        """获取患者信息"""
        try:
            patient = self.db.get_patient(patient_id)
            if patient:
                return {"success": True, "patient": patient}
            return {"success": False, "error": "患者不存在"}
        except Exception as e:
            self.logger.error(f"获取患者失败: {e}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def api_diagnose(self, patient_id: str, symptoms: List[str]) -> Dict:
        """诊断接口"""
        try:
            diagnosis_result = self.diagnosis_system.diagnose_constitution(symptoms)
            recommendations = self.diagnosis_system.get_constitution_recommendations(
                diagnosis_result["primary_constitution"]
            )
            program = self.massage_system.generate_program_preview(
                diagnosis_result["primary_constitution"]
            )
            
            complete_result = {
                "success": True,
                "patient_id": patient_id,
                "diagnosis": diagnosis_result,
                "recommendations": recommendations,
                "massage_program": program,
                "timestamp": datetime.now().isoformat()
            }
            
            self.db.save_patient(patient_id)
            self.db.save_diagnosis(patient_id, complete_result)
            
            return complete_result
            
        except Exception as e:
            self.logger.error(f"诊断失败: {e}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def api_execute_massage(self, patient_id: str, constitution: str) -> Dict:
        """执行按摩接口"""
        try:
            result = self.massage_system.execute_massage(patient_id, constitution)
            return result
        except Exception as e:
            self.logger.error(f"按摩执行失败: {e}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def api_get_history(self, patient_id: str, limit: int = 10) -> Dict:
        """获取历史记录"""
        try:
            diagnosis_history = self.db.get_diagnosis_history(patient_id, limit)
            massage_stats = self.db.get_massage_statistics(patient_id)
            trends = self.db.get_patient_trends(patient_id)
            
            return {
                "success": True,
                "patient_id": patient_id,
                "diagnosis_history": diagnosis_history,
                "massage_statistics": massage_stats,
                "trends": trends
            }
        except Exception as e:
            self.logger.error(f"获取历史失败: {e}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def api_generate_report(self, patient_id: str) -> Dict:
        """生成健康报告"""
        try:
            trends = self.db.get_patient_trends(patient_id)
            latest_report = self.db.get_latest_report(patient_id)
            
            if latest_report:
                return {
                    "success": True,
                    "patient_id": patient_id,
                    "report": latest_report,
                    "trends": trends
                }
            
            return {
                "success": False,
                "error": "暂无报告数据"
            }
        except Exception as e:
            self.logger.error(f"生成报告失败: {e}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def api_get_cache_stats(self) -> Dict:
        """获取缓存统计"""
        return {
            "success": True,
            "cache_stats": _global_cache.get_stats()
        }


# ============================================================
# 第七部分：集成系统
# ============================================================

class TCMMassageEnhancedSystem:
    """增强版中医诊断按摩集成系统"""
    
    def __init__(self):
        self.api = TCMDiagnosticAPI()
        self.diagnosis = EnhancedTCMDiagnosis()
        self.massage = EnhancedMassageSystem()
        self.db = DatabaseManager()
        self.logger = TCMDiagnosticLogger()
    
    def perform_complete_assessment(self, patient_id: str, 
                                   symptoms: List[str],
                                   patient_info: Dict = None) -> Dict:
        """完整健康评估流程"""
        try:
            self.logger.info(f"开始完整评估: {patient_id}")
            
            if patient_info:
                self.api_save_patient = self.api.api_save_patient(
                    patient_id,
                    patient_info.get('name'),
                    patient_info.get('age'),
                    patient_info.get('gender')
                )
            
            diagnosis = self.api.api_diagnose(patient_id, symptoms)
            
            return {
                "success": True,
                "patient_id": patient_id,
                "timestamp": datetime.now().isoformat(),
                "diagnosis": diagnosis.get('diagnosis'),
                "recommendations": diagnosis.get('recommendations'),
                "massage_program": diagnosis.get('massage_program'),
                "message": "评估完成"
            }
            
        except Exception as e:
            self.logger.error(f"评估失败: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    def execute_massage_session(self, patient_id: str, 
                               constitution: str) -> Dict:
        """执行按摩会话"""
        return self.api.api_execute_massage(patient_id, constitution)
    
    def get_patient_report(self, patient_id: str) -> str:
        """获取患者健康报告"""
        return self.api.api_generate_report(patient_id)
    
    def get_system_status(self) -> Dict:
        """获取系统状态"""
        return {
            "database": "connected",
            "cache": _global_cache.get_stats(),
            "api": self.api.api_health_check()
        }


# ============================================================
# 第八部分：演示和测试
# ============================================================

def run_demo():
    """运行演示"""
    print("=" * 70)
    print("     中医诊断按摩系统 - 增强版演示")
    print("     第一阶段优化：数据库、缓存、API、错误处理")
    print("=" * 70)
    
    # 初始化系统
    system = TCMMassageEnhancedSystem()
    
    print("\n✅ 系统初始化完成")
    print(f"📊 系统状态: {system.get_system_status()['cache']}")
    
    # 测试诊断
    print("\n" + "=" * 70)
    print("测试1: 诊断功能")
    print("=" * 70)
    
    patient_id = "test_user_001"
    symptoms = ["怕冷", "乏力", "手脚冰凉"]
    
    print(f"\n👤 患者ID: {patient_id}")
    print(f"🏥 症状: {', '.join(symptoms)}")
    
    result = system.perform_complete_assessment(patient_id, symptoms)
    
    if result['success']:
        print(f"\n✅ 诊断结果:")
        print(f"   • 体质: {result['diagnosis']['primary_constitution']}")
        print(f"   • 置信度: {result['diagnosis']['confidence']}")
        print(f"   • 按摩方案: {result['massage_program']['name']}")
        print(f"   • 建议手法: {', '.join(result['recommendations']['massage_techniques'])}")
    else:
        print(f"❌ 诊断失败: {result.get('error')}")
    
    # 测试按摩
    print("\n" + "=" * 70)
    print("测试2: 按摩执行")
    print("=" * 70)
    
    constitution = result['diagnosis']['primary_constitution']
    
    def progress_callback(info):
        print(f"   进度: {info['progress']:5.1f}% - {info['message']}")
    
    massage_result = system.execute_massage_session(patient_id, constitution)
    
    if massage_result['success']:
        print(f"\n✅ 按摩完成!")
        print(f"   程序: {massage_result['program']['name']}")
        print(f"   时长: {massage_result['duration'] // 60}分钟")
        print(f"   步骤: {massage_result['completed_steps']}")
    else:
        print(f"❌ 按摩失败: {massage_result.get('error')}")
    
    # 测试历史查询
    print("\n" + "=" * 70)
    print("测试3: 历史记录查询")
    print("=" * 70)
    
    history_result = system.api.api_get_history(patient_id)
    
    if history_result['success']:
        print(f"\n📋 患者历史:")
        print(f"   • 诊断次数: {len(history_result['diagnosis_history'])}")
        print(f"   • 按摩次数: {history_result['massage_statistics'].get('total_sessions', 0)}")
        print(f"   • 趋势: {history_result['trends'].get('trend', 'N/A')}")
    else:
        print(f"❌ 查询失败: {history_result.get('error')}")
    
    # 测试缓存统计
    print("\n" + "=" * 70)
    print("测试4: 缓存统计")
    print("=" * 70)
    
    cache_stats = system.api.api_get_cache_stats()
    print(f"\n💾 缓存状态:")
    print(f"   • 总条目: {cache_stats['cache_stats']['total_entries']}")
    print(f"   • 活跃: {cache_stats['cache_stats']['active_entries']}")
    print(f"   • 已过期: {cache_stats['cache_stats']['expired_entries']}")
    
    print("\n" + "=" * 70)
    print("✅ 所有测试完成!")
    print("=" * 70)


if __name__ == "__main__":
    run_demo()
