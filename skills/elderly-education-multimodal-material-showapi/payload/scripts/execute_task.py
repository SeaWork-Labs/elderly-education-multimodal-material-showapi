#!/usr/bin/env python3
"""
老年大学多模态教材生成 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --course "智能手机使用" --knowledge-point "微信自动续费项目解绑" --steps-count 3 --async

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


# 工作流 flow_id
FLOW_ID = "6a4db67d3c51f28b7e010bdc"

# 12门可选课程（course 必须从中选择）
VALID_COURSES = [
    "智能手机使用", "书法", "中医养生", "国画", "太极", "电子琴",
    "摄影", "声乐", "舞蹈", "家常烹饪", "象棋", "实用英语",
]


def _get_app_key() -> str:
    """
    获取 ShowAPI AppKey。
    优先读取环境变量 SHOWAPI_APP_KEY；未设置时交互式输入。
    appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备。
    """
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    return app_key.strip()


def execute_task(
    course: str,
    knowledge_point: str = "",
    steps_count: int = 0,
    learner_profile_hint: str = "",
    mode: str = "sync"
) -> dict:
    """
    执行老年大学多模态教材生成任务（异步提交，返回 task_id）

    Args:
        course: 课程名称（必填），12门可选：智能手机使用、书法、中医养生、国画、
                太极、电子琴、摄影、声乐、舞蹈、家常烹饪、象棋、实用英语
        knowledge_point: 课程内具体知识点（选填），为空则由系统推荐
        steps_count: 教学步骤数（选填，1-3），为空或0则由系统自动推断，最多3步
        learner_profile_hint: 学员特征补充描述（选填）
        mode: 调用模式 async 或 sync（结果统一通过 query_task.py 轮询获取）

    Returns:
        dict: 包含 showapi_res_body（含 task_id）、showapi_res_code 等字段的响应

    Raises:
        ValueError: 入参不合法或 AppKey 为空
        Exception: 网络请求失败或 API 业务错误
    """
    # 1. 入参校验与数据清洗
    if not course or not str(course).strip():
        raise ValueError("course 为必填项，请提供课程名称。")
    course = str(course).strip()
    if course not in VALID_COURSES:
        raise ValueError(
            f"课程名称无效：{course}。必须为以下12门课程之一：{'、'.join(VALID_COURSES)}"
        )

    if steps_count:
        if not isinstance(steps_count, int) or not (1 <= steps_count <= 3):
            raise ValueError("steps_count 必须为 1-3 之间的整数（为空或0则由系统自动推断）。")

    # 2. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = _get_app_key()

    # 3. 构建请求
    url = f"https://route.showapi.com/flow/execute/{FLOW_ID}"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体（必填项 + 非空选填项）
    payload = {
        "course": course
    }
    if knowledge_point and knowledge_point.strip():
        payload["knowledge_point"] = knowledge_point.strip()
    if steps_count and 1 <= steps_count <= 3:
        payload["steps_count"] = steps_count
    if learner_profile_hint and learner_profile_hint.strip():
        payload["learner_profile_hint"] = learner_profile_hint.strip()

    # 4. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 5. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 6. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="老年大学多模态教材生成 - 执行任务")
    parser.add_argument("--course", "-c", required=True,
                        help="课程名称（必填，12门课程之一：智能手机使用、书法、中医养生、国画、太极、电子琴、摄影、声乐、舞蹈、家常烹饪、象棋、实用英语）")
    parser.add_argument("--knowledge-point", "-k", default="",
                        help="课程内具体知识点（选填，为空则由系统推荐）")
    parser.add_argument("--steps-count", "-n", type=int, default=0,
                        help="教学步骤数（选填，1-3，为空则自动推断，最多3步）")
    parser.add_argument("--learner-profile-hint", "-p", default="",
                        help="学员特征补充描述（选填）")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync",
                        help="使用异步模式（推荐，提交后通过 query_task.py 轮询结果）")

    args = parser.parse_args()

    result = execute_task(
        course=args.course,
        knowledge_point=args.knowledge_point,
        steps_count=args.steps_count,
        learner_profile_hint=args.learner_profile_hint,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()