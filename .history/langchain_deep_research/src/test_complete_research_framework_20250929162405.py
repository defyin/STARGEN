#!/usr/bin/env python3
"""
完整研究框架测试
目标：通过YAML实例加载完整深度研究框架，演示多轮澄清与Markdown输出。
"""

from __future__ import annotations

import asyncio
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from langchain_core.runnables import RunnableConfig

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from langchain_deep_research.configuration import Configuration
from langchain_deep_research.instances import load_instance
from langchain_deep_research.session_runner import (
    ClarificationMissingError,
    ResearchRunResult,
    load_environment,
    run_research_session,
)

INSTANCE_ID = "gemini_forward_rag_complete"
DEFAULT_TOPIC = "人工智能在教育领域的应用现状与发展前景"


def _print_configuration(config: Configuration) -> None:
    print("📊 配置概览：")
    print(f"   - RAG启用: {config.rag_enabled}")
    print(f"   - 搜索API: {config.search_api.value}")
    print(f"   - 允许澄清: {config.allow_clarification}")
    print(f"   - RAG集合: {config.rag_active_collections}")
    print(f"   - 嵌入模型: {config.rag_embedding_model}")
    print(f"   - 研究模型: {config.research_model}")
    print(f"   - 写作模型: {config.final_report_model}")


def _prompt_topic() -> str:
    try:
        user_input = input("🎯 请输入研究主题（回车使用默认主题）：").strip()
    except EOFError:
        user_input = ""
    return user_input or DEFAULT_TOPIC


def _interactive_responder(question: str, index: int) -> str:
    print("")
    print(f"🤖 澄清问题#{index + 1}: {question}")
    try:
        answer = input("请输入回答（回车表示无额外信息）：").strip()
    except EOFError:
        answer = ""
    return answer or "（无额外信息）"


def _resolve_output_path(instance_metadata: dict) -> Path:
    extra = instance_metadata.get("extra") if isinstance(instance_metadata, dict) else None
    filename = None
    if isinstance(extra, dict):
        filename = extra.get("output_filename")
    if not filename:
        filename = "complete_research_framework_result.md"
    return Path(filename)


def _print_result(result: ResearchRunResult, output_path: Path) -> None:
    print("")
    print("✅ 完整研究流程执行成功！")
    print(f"📄 报告长度: {len(result.final_report)} 字符")
    print(f"🗂️ 澄清轮次: {len(result.clarifications)}")
    print(f"📝 输出路径: {output_path}")
    print(f"📅 完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


async def main() -> None:
    print("🔬 完整研究框架测试")
    print("目标：验证具备RAG+Forward Semantic+Tavily的完整能力")
    print("=" * 60)

    load_environment(Path(__file__).resolve().parents[1] / ".env")
    instance = load_instance(INSTANCE_ID)
    raw_config = instance.build_config()
    config = Configuration.from_runnable_config(
        RunnableConfig(configurable=raw_config.get("configurable", {}))
    )

    _print_configuration(config)

    topic = _prompt_topic()
    print(f"\n🎯 研究主题: {topic}")

    output_path = _resolve_output_path(instance.metadata if hasattr(instance, "metadata") else {})

    try:
        result = await run_research_session(
            INSTANCE_ID,
            topic,
            clarification_callback=_interactive_responder if config.allow_clarification else None,
            output_path=output_path,
        )
    except ClarificationMissingError as exc:
        print(f"⚠️ 运行中断：{exc}")
        return

    _print_result(result, output_path)


if __name__ == "__main__":
    asyncio.run(main())
